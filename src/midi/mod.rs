//! Milestone 4 (Stage `4B-2`): USB MIDI Input Engine, CC Coalescing, and Soft Takeover (Pickup).
//!
//! Architectural invariants (`AGENTS.md`):
//! - **Zero OpenGL calls** on the MIDI callback or monitor thread. Raw MIDI messages are decoded
//!   on the callback thread and pushed into a lock-free/bounded-latency `mpsc::channel` drained
//!   once per frame on the main thread.
//! - **Per-frame CC coalescing:** Rapid fader/knob sweeps collapse to the latest value per
//!   `(channel, kind, number)` in the frame while preserving button press/release order.
//! - **Soft Takeover (Pickup):** Every continuous MIDI binding requires the physical control to
//!   either enter the deadband (`<= 0.03`) or cross the current Control Bus value before moving
//!   it, preventing sudden jumps when switching templates, replugging, or moving sliders by mouse.
//! - **Hot-plug & unplug safety:** A lightweight background worker watches Windows WinMM MIDI
//!   ports, releases dead connections cleanly on unplug, detects exclusive-port busy errors
//!   (for example when Novation Components is open), and reconnects automatically on replug.

use std::collections::HashMap;
use std::sync::mpsc::{self, Receiver, Sender};
use std::thread::{self, JoinHandle};
use std::time::{Duration, Instant};

use midir::{Ignore, MidiInput, MidiInputConnection};

/// Deadband (`0.0..=1.0`) within which a physical MIDI fader/knob catches the current bus value.
pub const PICKUP_DEADBAND: f32 = 0.03;

/// Re-arm pickup if the Control Bus value moved away from the last MIDI-applied value by more than this.
const EXTERNAL_CHANGE_EPSILON: f32 = 0.015;

/// How often the background MIDI worker polls WinMM ports for plug/unplug events.
const PORT_POLL_INTERVAL: Duration = Duration::from_millis(1200);

/// Supported normalized MIDI message kinds (keyed alongside 1-based channel and control number).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub enum MidiMsgKind {
    Cc,
    Note,
    PitchBend,
}

impl MidiMsgKind {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Cc => "cc",
            Self::Note => "note",
            Self::PitchBend => "pitch_bend",
        }
    }

    pub fn parse(s: &str) -> Option<Self> {
        match s.to_ascii_lowercase().as_str() {
            "cc" | "control_change" => Some(Self::Cc),
            "note" | "note_on" | "note_off" => Some(Self::Note),
            "pitch_bend" | "pitchbend" => Some(Self::PitchBend),
            _ => None,
        }
    }
}

/// Canonical `(channel, kind, number)` key for every MIDI binding (`channel` is 1-based `1..=16`).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct MidiControlKey {
    pub channel: u8,
    pub kind: MidiMsgKind,
    pub number: u8,
}

impl MidiControlKey {
    pub fn short_badge(self) -> String {
        match self.kind {
            MidiMsgKind::Cc => format!("Ch{} CC {}", self.channel, self.number),
            MidiMsgKind::Note => format!("Ch{} Note {}", self.channel, self.number),
            MidiMsgKind::PitchBend => format!("Ch{} PitchBend", self.channel),
        }
    }
}

/// One decoded incoming MIDI event sent from the `midir` callback to the main thread.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct MidiInputEvent {
    /// 1-based MIDI channel (`1..=16`).
    pub channel: u8,
    pub kind: MidiMsgKind,
    /// CC number (`0..=127`), Note number (`0..=127`), or `0` for Pitch Bend.
    pub number: u8,
    /// Raw value (`0..=127` for CC/Note, `0..=16383` for Pitch Bend).
    pub raw_value: u16,
    /// Normalized value (`0.0..=1.0`).
    pub norm: f32,
    /// Button edge state (`Some(true)` = pressed, `Some(false)` = released, `None` = non-button).
    /// Note: CC buttons (such as Launch Control XL Arrows `CC 104-107`) send `127` on press and `0` on release.
    pub pressed: Option<bool>,
}

impl MidiInputEvent {
    pub fn key(&self) -> MidiControlKey {
        MidiControlKey {
            channel: self.channel,
            kind: self.kind,
            number: self.number,
        }
    }

    pub fn short_badge(&self) -> String {
        self.key().short_badge()
    }
}

/// Decodes a raw MIDI wire message into a `MidiInputEvent`.
/// System Common / SysEx / Real-Time messages (`>= 0xF0`) are ignored here.
pub fn decode_raw_midi(msg: &[u8]) -> Option<MidiInputEvent> {
    let status = *msg.first()?;
    if status >= 0xF0 {
        return None;
    }
    let msg_type = status & 0xF0;
    let channel = (status & 0x0F) + 1;

    match msg_type {
        // Note Off
        0x80 if msg.len() >= 3 => {
            let note = msg[1] & 0x7F;
            Some(MidiInputEvent {
                channel,
                kind: MidiMsgKind::Note,
                number: note,
                raw_value: 0,
                norm: 0.0,
                pressed: Some(false),
            })
        }
        // Note On (velocity 0 is treated as Note Off per MIDI 1.0 spec)
        0x90 if msg.len() >= 3 => {
            let note = msg[1] & 0x7F;
            let vel = msg[2] & 0x7F;
            let pressed = vel > 0;
            Some(MidiInputEvent {
                channel,
                kind: MidiMsgKind::Note,
                number: note,
                raw_value: vel as u16,
                norm: if pressed { vel as f32 / 127.0 } else { 0.0 },
                pressed: Some(pressed),
            })
        }
        // Control Change (continuous knobs/faders OR CC buttons like LCXL Arrows `127`/`0`)
        0xB0 if msg.len() >= 3 => {
            let cc = msg[1] & 0x7F;
            let val = msg[2] & 0x7F;
            Some(MidiInputEvent {
                channel,
                kind: MidiMsgKind::Cc,
                number: cc,
                raw_value: val as u16,
                norm: val as f32 / 127.0,
                pressed: Some(val >= 64),
            })
        }
        // 14-bit Pitch Bend
        0xE0 if msg.len() >= 3 => {
            let lsb = (msg[1] & 0x7F) as u16;
            let msb = (msg[2] & 0x7F) as u16;
            let raw = (msb << 7) | lsb;
            Some(MidiInputEvent {
                channel,
                kind: MidiMsgKind::PitchBend,
                number: 0,
                raw_value: raw,
                norm: raw as f32 / 16383.0,
                pressed: None,
            })
        }
        _ => None,
    }
}

/// Collapses duplicate continuous events (fader/knob/pitch-bend floods) within one render frame
/// to their latest value while preserving exact press/release order for buttons and pads.
pub fn coalesce_midi_events(
    events: Vec<MidiInputEvent>,
    is_continuous: impl Fn(&MidiInputEvent) -> bool,
) -> Vec<MidiInputEvent> {
    if events.len() <= 1 {
        return events;
    }

    let mut out: Vec<MidiInputEvent> = Vec::with_capacity(events.len());
    let mut continuous_slot: HashMap<MidiControlKey, usize> = HashMap::new();

    for ev in events {
        if is_continuous(&ev) {
            let key = ev.key();
            if let Some(&idx) = continuous_slot.get(&key) {
                out[idx] = ev;
            } else {
                let idx = out.len();
                out.push(ev);
                continuous_slot.insert(key, idx);
            }
        } else {
            out.push(ev);
        }
    }
    out
}

/// Active pickup hint shown in the Status Strip and on sliders while Soft Takeover is waiting.
#[derive(Debug, Clone, PartialEq)]
pub struct PickupHint {
    pub target: String,
    pub control_badge: String,
    pub physical_norm: f32,
    pub bus_norm: f32,
}

impl PickupHint {
    /// Returns `"UP"` if the physical fader/knob is below the app value, or `"DOWN"` if above.
    pub fn direction_label(&self) -> &'static str {
        if self.physical_norm < self.bus_norm {
            "UP"
        } else {
            "DOWN"
        }
    }
}

/// Result of feeding one continuous MIDI value through `SoftTakeoverState`.
#[derive(Debug, Clone, PartialEq)]
pub enum TakeoverOutcome {
    /// Control has caught up — apply this normalized value to the Control Bus.
    Apply(f32),
    /// Control has not crossed or entered the deadband yet — keep bus value unchanged and show hint.
    WaitingForPickup(PickupHint),
}

#[derive(Debug, Clone)]
struct TakeoverEntry {
    target: String,
    control_badge: String,
    last_physical: f32,
    last_applied_bus: Option<f32>,
    caught: bool,
    last_touched: Instant,
}

/// Per-control Soft Takeover (Pickup) tracker for all `Continuous` MIDI bindings.
#[derive(Debug, Default)]
pub struct SoftTakeoverState {
    entries: HashMap<MidiControlKey, TakeoverEntry>,
}

impl SoftTakeoverState {
    pub fn new() -> Self {
        Self::default()
    }

    /// Resets all pickup latches (called on MIDI disconnect, reconnect, or mapping reload).
    pub fn reset_all(&mut self) {
        self.entries.clear();
    }

    /// Processes a continuous MIDI control move at the current wall-clock time.
    pub fn process(
        &mut self,
        key: MidiControlKey,
        target: &str,
        mapped_physical: f32,
        current_bus_val: f32,
        control_badge: &str,
    ) -> TakeoverOutcome {
        self.process_at(
            key,
            target,
            mapped_physical,
            current_bus_val,
            control_badge,
            Instant::now(),
        )
    }

    /// Deterministic timestamped variant (also used by unit tests).
    pub fn process_at(
        &mut self,
        key: MidiControlKey,
        target: &str,
        mapped_physical: f32,
        current_bus_val: f32,
        control_badge: &str,
        now: Instant,
    ) -> TakeoverOutcome {
        let physical = mapped_physical.clamp(0.0, 1.0);
        let bus_val = current_bus_val.clamp(0.0, 1.0);

        let entry = self.entries.entry(key).or_insert_with(|| TakeoverEntry {
            target: target.to_string(),
            control_badge: control_badge.to_string(),
            last_physical: physical,
            last_applied_bus: None,
            caught: false,
            last_touched: now,
        });

        // If this physical control was remapped to a different target, re-arm pickup safely.
        let prev_physical = if entry.target != target {
            entry.target = target.to_string();
            entry.control_badge = control_badge.to_string();
            entry.last_applied_bus = None;
            entry.caught = false;
            None
        } else {
            entry.control_badge = control_badge.to_string();
            // Only treat `last_physical` as a prior sweep sample if we have already seen this control before.
            if entry.last_applied_bus.is_some() || entry.last_touched != now {
                Some(entry.last_physical)
            } else {
                None
            }
        };

        // Re-arm pickup if mouse/keyboard/reset changed the Control Bus value since our last MIDI write.
        if entry.caught {
            let moved_externally = entry
                .last_applied_bus
                .map(|prev_b| (prev_b - bus_val).abs() > EXTERNAL_CHANGE_EPSILON)
                .unwrap_or(true);
            if moved_externally {
                entry.caught = false;
            }
        }

        if !entry.caught {
            let within_deadband = (physical - bus_val).abs() <= PICKUP_DEADBAND;
            let crossed_target = prev_physical
                .map(|prev_p| (prev_p - bus_val) * (physical - bus_val) <= 0.0)
                .unwrap_or(false);
            if within_deadband || crossed_target {
                entry.caught = true;
            }
        }

        entry.last_physical = physical;
        entry.last_touched = now;

        if entry.caught {
            entry.last_applied_bus = Some(physical);
            TakeoverOutcome::Apply(physical)
        } else {
            TakeoverOutcome::WaitingForPickup(PickupHint {
                target: entry.target.clone(),
                control_badge: entry.control_badge.clone(),
                physical_norm: physical,
                bus_norm: bus_val,
            })
        }
    }

    /// Returns the most recently touched active pickup hint (within `max_age`), if any.
    pub fn latest_active_hint(
        &self,
        bus_lookup: impl Fn(&str) -> f32,
        max_age: Duration,
    ) -> Option<PickupHint> {
        let now = Instant::now();
        self.entries
            .values()
            .filter(|e| !e.caught && now.duration_since(e.last_touched) <= max_age)
            .filter_map(|e| {
                let bus_val = bus_lookup(&e.target).clamp(0.0, 1.0);
                if (e.last_physical - bus_val).abs() <= PICKUP_DEADBAND {
                    None
                } else {
                    Some((
                        e.last_touched,
                        PickupHint {
                            target: e.target.clone(),
                            control_badge: e.control_badge.clone(),
                            physical_norm: e.last_physical,
                            bus_norm: bus_val,
                        },
                    ))
                }
            })
            .max_by_key(|(ts, _)| *ts)
            .map(|(_, hint)| hint)
    }

    /// Returns an active pickup hint for a specific Control Bus `target`, used to draw the
    /// physical-fader ghost tick on individual UI sliders.
    pub fn hint_for_target(
        &self,
        target: &str,
        current_bus_val: f32,
        max_age: Duration,
    ) -> Option<PickupHint> {
        let now = Instant::now();
        let bus_val = current_bus_val.clamp(0.0, 1.0);
        self.entries
            .values()
            .filter(|e| {
                e.target == target
                    && !e.caught
                    && now.duration_since(e.last_touched) <= max_age
                    && (e.last_physical - bus_val).abs() > PICKUP_DEADBAND
            })
            .max_by_key(|e| e.last_touched)
            .map(|e| PickupHint {
                target: e.target.clone(),
                control_badge: e.control_badge.clone(),
                physical_norm: e.last_physical,
                bus_norm: bus_val,
            })
    }
}

/// High-level MIDI connection state displayed in the Top Bar and Keys/MIDI modal.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum MidiConnectionState {
    Disconnected,
    Connected { port_name: String },
    PortBusy { port_name: String, message: String },
    Error { message: String },
}

impl MidiConnectionState {
    pub fn connected_port_name(&self) -> Option<&str> {
        match self {
            Self::Connected { port_name } => Some(port_name.as_str()),
            _ => None,
        }
    }
}

/// Status update emitted by the background MIDI worker thread to the main thread.
#[derive(Debug, Clone)]
pub struct MidiStatusUpdate {
    pub state: MidiConnectionState,
    pub ports: Vec<String>,
    pub selected_port: Option<String>,
    pub notice: Option<String>,
    /// True whenever a previously live MIDI connection dropped (caller must release held buttons!).
    pub connection_lost: bool,
}

#[derive(Debug, Clone)]
enum MidiCommand {
    SelectAuto,
    SelectPort(String),
    Disconnect,
    RefreshPorts,
    Shutdown,
}

/// Non-blocking background USB MIDI input engine (`midir 0.11.1`).
///
/// Owns a single worker thread (`midi-input-worker`) that handles WinMM port enumeration,
/// auto-connection to Launch Control XL, unplug recovery, and port-busy reporting without
/// ever touching OpenGL or blocking the 60 FPS render loop.
pub struct MidiInputEngine {
    event_rx: Receiver<MidiInputEvent>,
    status_rx: Receiver<MidiStatusUpdate>,
    cmd_tx: Sender<MidiCommand>,
    worker: Option<JoinHandle<()>>,
}

impl MidiInputEngine {
    pub fn start() -> Self {
        let (event_tx, event_rx) = mpsc::channel();
        let (status_tx, status_rx) = mpsc::channel();
        let (cmd_tx, cmd_rx) = mpsc::channel();

        let worker = thread::Builder::new()
            .name("midi-input-worker".to_string())
            .spawn(move || midi_worker_loop(event_tx, status_tx, cmd_rx))
            .ok();

        Self {
            event_rx,
            status_rx,
            cmd_tx,
            worker,
        }
    }

    /// Drains all decoded MIDI events that arrived since the last frame (non-blocking).
    pub fn drain_events(&self) -> Vec<MidiInputEvent> {
        let mut out = Vec::new();
        while let Ok(ev) = self.event_rx.try_recv() {
            out.push(ev);
        }
        out
    }

    /// Drains any port-list or connection-state updates emitted by the worker thread.
    pub fn drain_status_updates(&self) -> Vec<MidiStatusUpdate> {
        let mut out = Vec::new();
        while let Ok(upd) = self.status_rx.try_recv() {
            out.push(upd);
        }
        out
    }

    pub fn select_auto(&self) {
        let _ = self.cmd_tx.send(MidiCommand::SelectAuto);
    }

    pub fn select_port(&self, port_name: String) {
        let _ = self.cmd_tx.send(MidiCommand::SelectPort(port_name));
    }

    pub fn disconnect(&self) {
        let _ = self.cmd_tx.send(MidiCommand::Disconnect);
    }

    pub fn refresh_ports(&self) {
        let _ = self.cmd_tx.send(MidiCommand::RefreshPorts);
    }
}

impl Drop for MidiInputEngine {
    fn drop(&mut self) {
        let _ = self.cmd_tx.send(MidiCommand::Shutdown);
        if let Some(handle) = self.worker.take() {
            let _ = handle.join();
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
enum DesiredPort {
    Auto,
    Named(String),
    Disconnected,
}

fn enumerate_midi_input_ports() -> Result<Vec<String>, String> {
    let mut midi_in = MidiInput::new("milkdrop-vj-scan")
        .map_err(|e| format!("Failed to initialize MIDI subsystem: {e}"))?;
    midi_in.ignore(Ignore::None);
    let mut names = Vec::new();
    for port in midi_in.ports() {
        if let Ok(name) = midi_in.port_name(&port) {
            names.push(name);
        }
    }
    Ok(names)
}

/// Picks the preferred port name when `DesiredPort::Auto` is active:
/// prefers `"Launch Control XL"` (excluding the Windows `"MIDIIN2"` HUI secondary port).
fn choose_auto_port(ports: &[String]) -> Option<String> {
    ports
        .iter()
        .find(|name| {
            let low = name.to_ascii_lowercase();
            low.contains("launch control xl") && !low.contains("midiin2")
        })
        .cloned()
}

fn is_port_busy_error(err: &str) -> bool {
    let low = err.to_ascii_lowercase();
    low.contains("in use")
        || low.contains("allocated")
        || low.contains("busy")
        || low.contains("already")
        || low.contains("mmsyserr_allocated")
        || low.contains("error 4")
}

fn open_midi_port(
    target_port_name: &str,
    event_tx: Sender<MidiInputEvent>,
) -> Result<MidiInputConnection<()>, (bool, String)> {
    let mut midi_in = MidiInput::new("milkdrop-vj-in")
        .map_err(|e| (false, format!("MIDI init failed: {e}")))?;
    // Ignore SysEx/Time/ActiveSense on the performance input stream so clock floods never wake us.
    midi_in.ignore(Ignore::All);

    let matching_port = midi_in
        .ports()
        .into_iter()
        .find(|p| midi_in.port_name(p).ok().as_deref() == Some(target_port_name));

    let Some(port) = matching_port else {
        return Err((false, format!("MIDI port `{target_port_name}` is no longer available")));
    };

    midi_in
        .connect(
            &port,
            "milkdrop-vj-live",
            move |_stamp_us, msg, _| {
                if let Some(ev) = decode_raw_midi(msg) {
                    let _ = event_tx.send(ev);
                }
            },
            (),
        )
        .map_err(|e| {
            let detail = e.to_string();
            if is_port_busy_error(&detail) {
                (
                    true,
                    format!(
                        "MIDI port busy — close Novation Components or other MIDI apps ({detail})"
                    ),
                )
            } else {
                (false, format!("Failed to open `{target_port_name}`: {detail}"))
            }
        })
}

fn midi_worker_loop(
    event_tx: Sender<MidiInputEvent>,
    status_tx: Sender<MidiStatusUpdate>,
    cmd_rx: Receiver<MidiCommand>,
) {
    let mut desired = DesiredPort::Auto;
    let mut active_conn: Option<(String, MidiInputConnection<()>)> = None;
    let mut last_ports: Vec<String> = Vec::new();
    let mut last_state = MidiConnectionState::Disconnected;
    let mut last_retry_at = Instant::now() - Duration::from_secs(10);

    let emit_status = |status_tx: &Sender<MidiStatusUpdate>,
                       state: &MidiConnectionState,
                       ports: &[String],
                       desired: &DesiredPort,
                       notice: Option<String>,
                       connection_lost: bool| {
        let selected_port = match desired {
            DesiredPort::Named(name) => Some(name.clone()),
            DesiredPort::Auto | DesiredPort::Disconnected => None,
        };
        let _ = status_tx.send(MidiStatusUpdate {
            state: state.clone(),
            ports: ports.to_vec(),
            selected_port,
            notice,
            connection_lost,
        });
    };

    // Perform an immediate first scan/connect on startup.
    let mut first_scan = true;

    loop {
        // Wait for either a user command or the periodic port-watch timer.
        if first_scan {
            first_scan = false;
        } else {
            match cmd_rx.recv_timeout(PORT_POLL_INTERVAL) {
                Ok(cmd) => match cmd {
                    MidiCommand::Shutdown => {
                        drop(active_conn);
                        return;
                    }
                    MidiCommand::SelectAuto => {
                        desired = DesiredPort::Auto;
                        last_retry_at = Instant::now() - Duration::from_secs(10);
                    }
                    MidiCommand::SelectPort(name) => {
                        let same = active_conn
                            .as_ref()
                            .map(|(cur, _)| cur == &name)
                            .unwrap_or(false);
                        desired = DesiredPort::Named(name);
                        if !same && active_conn.take().is_some() {
                            last_state = MidiConnectionState::Disconnected;
                        }
                        last_retry_at = Instant::now() - Duration::from_secs(10);
                    }
                    MidiCommand::Disconnect => {
                        desired = DesiredPort::Disconnected;
                        let was_connected = active_conn.take().is_some();
                        last_state = MidiConnectionState::Disconnected;
                        emit_status(
                            &status_tx,
                            &last_state,
                            &last_ports,
                            &desired,
                            Some("MIDI disconnected".to_string()),
                            was_connected,
                        );
                        continue;
                    }
                    MidiCommand::RefreshPorts => {
                        last_retry_at = Instant::now() - Duration::from_secs(10);
                    }
                },
                Err(mpsc::RecvTimeoutError::Timeout) => {}
                Err(mpsc::RecvTimeoutError::Disconnected) => {
                    drop(active_conn);
                    return;
                }
            }
        }

        // 1. Enumerate current WinMM MIDI input ports.
        let ports = match enumerate_midi_input_ports() {
            Ok(p) => p,
            Err(err) => {
                let next_state = MidiConnectionState::Error { message: err };
                if next_state != last_state {
                    last_state = next_state.clone();
                    emit_status(&status_tx, &last_state, &last_ports, &desired, None, false);
                }
                continue;
            }
        };

        let ports_changed = ports != last_ports;
        last_ports = ports.clone();

        // 2. If connected, verify the port still exists (hot-unplug detection!).
        let mut lost_connection = false;
        if let Some((ref cur_name, _)) = active_conn {
            if !ports.iter().any(|p| p == cur_name) {
                let gone_name = cur_name.clone();
                active_conn = None;
                lost_connection = true;
                last_state = MidiConnectionState::Disconnected;
                emit_status(
                    &status_tx,
                    &last_state,
                    &last_ports,
                    &desired,
                    Some(format!("MIDI controller unplugged: {gone_name}")),
                    true,
                );
            }
        }

        // 3. Determine which port we want to connect to now.
        let target_port: Option<String> = match &desired {
            DesiredPort::Disconnected => None,
            DesiredPort::Named(name) => {
                if ports.iter().any(|p| p == name) {
                    Some(name.clone())
                } else {
                    None
                }
            }
            DesiredPort::Auto => choose_auto_port(&ports),
        };

        // Drop current connection if desired port changed to a different port.
        if let Some((ref cur_name, _)) = active_conn {
            if target_port.as_deref() != Some(cur_name.as_str()) {
                active_conn = None;
                lost_connection = true;
                last_state = MidiConnectionState::Disconnected;
            }
        }

        // 4. Attempt to connect if we want a port and aren't connected yet.
        if active_conn.is_none() {
            if let Some(port_name) = target_port {
                let retry_due = ports_changed || last_retry_at.elapsed() >= Duration::from_millis(2400);
                if retry_due {
                    last_retry_at = Instant::now();
                    match open_midi_port(&port_name, event_tx.clone()) {
                        Ok(conn) => {
                            active_conn = Some((port_name.clone(), conn));
                            last_state = MidiConnectionState::Connected {
                                port_name: port_name.clone(),
                            };
                            emit_status(
                                &status_tx,
                                &last_state,
                                &last_ports,
                                &desired,
                                Some(format!("MIDI connected: {port_name}")),
                                lost_connection,
                            );
                        }
                        Err((is_busy, message)) => {
                            let next_state = if is_busy {
                                MidiConnectionState::PortBusy {
                                    port_name: port_name.clone(),
                                    message: message.clone(),
                                }
                            } else {
                                MidiConnectionState::Error {
                                    message: message.clone(),
                                }
                            };
                            if next_state != last_state || ports_changed {
                                last_state = next_state;
                                emit_status(
                                    &status_tx,
                                    &last_state,
                                    &last_ports,
                                    &desired,
                                    Some(message),
                                    lost_connection,
                                );
                            }
                        }
                    }
                } else if ports_changed {
                    emit_status(&status_tx, &last_state, &last_ports, &desired, None, lost_connection);
                }
            } else if ports_changed || last_state != MidiConnectionState::Disconnected {
                last_state = MidiConnectionState::Disconnected;
                emit_status(&status_tx, &last_state, &last_ports, &desired, None, lost_connection);
            }
        } else if ports_changed {
            // Still connected, just notify UI of updated available port list.
            emit_status(&status_tx, &last_state, &last_ports, &desired, None, false);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn decodes_cc_note_on_off_and_pitch_bend_cleanly() {
        // CC 80 (Crossfader) on Ch 1, value 127 -> norm 1.0, pressed = Some(true).
        let cc = decode_raw_midi(&[0xB0, 80, 127]).expect("decode CC");
        assert_eq!(cc.channel, 1);
        assert_eq!(cc.kind, MidiMsgKind::Cc);
        assert_eq!(cc.number, 80);
        assert!((cc.norm - 1.0).abs() < 1e-6);
        assert_eq!(cc.pressed, Some(true));

        // Arrow CC 104 release (value 0) on Ch 1 -> pressed = Some(false).
        let cc_rel = decode_raw_midi(&[0xB0, 104, 0]).expect("decode CC release");
        assert_eq!(cc_rel.pressed, Some(false));
        assert_eq!(cc_rel.norm, 0.0);

        // Note On ch 9 (status 0x98), Note 41, velocity 127.
        let note_on = decode_raw_midi(&[0x98, 41, 127]).expect("decode NoteOn");
        assert_eq!(note_on.channel, 9);
        assert_eq!(note_on.kind, MidiMsgKind::Note);
        assert_eq!(note_on.number, 41);
        assert_eq!(note_on.pressed, Some(true));

        // Note On with velocity 0 -> Note Off per MIDI 1.0 spec.
        let note_vel0 = decode_raw_midi(&[0x90, 41, 0]).expect("decode NoteOn vel=0");
        assert_eq!(note_vel0.pressed, Some(false));
        assert_eq!(note_vel0.norm, 0.0);

        // Explicit Note Off (0x80).
        let note_off = decode_raw_midi(&[0x80, 106, 64]).expect("decode NoteOff");
        assert_eq!(note_off.channel, 1);
        assert_eq!(note_off.number, 106);
        assert_eq!(note_off.pressed, Some(false));

        // Pitch Bend center (LSB=0, MSB=64 -> 8192).
        let pb = decode_raw_midi(&[0xE0, 0x00, 0x40]).expect("decode PitchBend");
        assert_eq!(pb.kind, MidiMsgKind::PitchBend);
        assert_eq!(pb.raw_value, 8192);
        assert!((pb.norm - 0.5).abs() < 0.001);

        // SysEx ignored cleanly.
        assert!(decode_raw_midi(&[0xF0, 0x00, 0x20, 0x29, 0xF7]).is_none());
    }

    #[test]
    fn coalesces_continuous_cc_floods_while_preserving_button_order() {
        let events = vec![
            decode_raw_midi(&[0xB0, 80, 10]).unwrap(), // fader flood
            decode_raw_midi(&[0xB0, 80, 25]).unwrap(), // fader flood
            decode_raw_midi(&[0x90, 106, 127]).unwrap(), // Mute button press
            decode_raw_midi(&[0xB0, 80, 64]).unwrap(), // fader flood
            decode_raw_midi(&[0xB0, 104, 127]).unwrap(), // Arrow Up CC press
            decode_raw_midi(&[0xB0, 104, 0]).unwrap(), // Arrow Up CC release
            decode_raw_midi(&[0xB0, 80, 120]).unwrap(), // latest fader value
            decode_raw_midi(&[0x80, 106, 0]).unwrap(), // Mute button release
        ];

        // Treat CC 80 as continuous, Notes & Arrow CC 104 as discrete buttons.
        let coalesced = coalesce_midi_events(events, |ev| {
            ev.kind == MidiMsgKind::Cc && ev.number == 80
        });

        assert_eq!(coalesced.len(), 5);
        // Slot 0 holds the latest coalesced CC 80 value (120).
        assert_eq!(coalesced[0].kind, MidiMsgKind::Cc);
        assert_eq!(coalesced[0].number, 80);
        assert_eq!(coalesced[0].raw_value, 120);
        // All 4 button edges are preserved in exact order!
        assert_eq!(coalesced[1].number, 106);
        assert_eq!(coalesced[1].pressed, Some(true));
        assert_eq!(coalesced[2].number, 104);
        assert_eq!(coalesced[2].pressed, Some(true));
        assert_eq!(coalesced[3].number, 104);
        assert_eq!(coalesced[3].pressed, Some(false));
        assert_eq!(coalesced[4].number, 106);
        assert_eq!(coalesced[4].pressed, Some(false));
    }

    #[test]
    fn soft_takeover_waits_then_catches_on_deadband_or_fast_crossing_and_rearms_on_external_move() {
        let mut st = SoftTakeoverState::new();
        let fader = MidiControlKey {
            channel: 1,
            kind: MidiMsgKind::Cc,
            number: 80,
        };
        let t0 = Instant::now();

        // App crossfader is at 0.0 (Deck A); physical fader starts at 0.85 -> must NOT jump!
        let r1 = st.process_at(fader, "mixer.crossfader", 0.85, 0.0, "Ch1 CC 80", t0);
        match r1 {
            TakeoverOutcome::WaitingForPickup(hint) => {
                assert_eq!(hint.direction_label(), "DOWN");
            }
            other => panic!("Expected WaitingForPickup, got {other:?}"),
        }

        // Moving down to 0.50 is still far from 0.0 -> still waiting.
        let r2 = st.process_at(
            fader,
            "mixer.crossfader",
            0.50,
            0.0,
            "Ch1 CC 80",
            t0 + Duration::from_millis(20),
        );
        assert!(matches!(r2, TakeoverOutcome::WaitingForPickup(_)));

        // Entering deadband (0.02 <= 0.03) catches immediately!
        let r3 = st.process_at(
            fader,
            "mixer.crossfader",
            0.02,
            0.0,
            "Ch1 CC 80",
            t0 + Duration::from_millis(40),
        );
        assert_eq!(r3, TakeoverOutcome::Apply(0.02));

        // Subsequent sweeps apply immediately.
        let r4 = st.process_at(
            fader,
            "mixer.crossfader",
            0.35,
            0.02,
            "Ch1 CC 80",
            t0 + Duration::from_millis(60),
        );
        assert_eq!(r4, TakeoverOutcome::Apply(0.35));

        // Now mouse/keyboard cuts crossfader to 1.0! Physical fader is still near 0.35 -> must re-arm!
        let r5 = st.process_at(
            fader,
            "mixer.crossfader",
            0.40,
            1.0,
            "Ch1 CC 80",
            t0 + Duration::from_millis(80),
        );
        match r5 {
            TakeoverOutcome::WaitingForPickup(hint) => {
                assert_eq!(hint.direction_label(), "UP");
            }
            other => panic!("Expected re-armed WaitingForPickup, got {other:?}"),
        }

        // Fast sweep crossing from 0.20 directly over target 0.50 to 0.70 must catch via crossing
        // even though neither sample landed inside the 0.03 deadband!
        let knob = MidiControlKey {
            channel: 1,
            kind: MidiMsgKind::Cc,
            number: 13,
        };
        let k1 = st.process_at(knob, "master.fx.hue", 0.20, 0.50, "Ch1 CC 13", t0);
        assert!(matches!(k1, TakeoverOutcome::WaitingForPickup(_)));
        let k2 = st.process_at(
            knob,
            "master.fx.hue",
            0.70,
            0.50,
            "Ch1 CC 13",
            t0 + Duration::from_millis(16),
        );
        assert_eq!(k2, TakeoverOutcome::Apply(0.70));
    }

    #[test]
    fn auto_port_prefers_launch_control_xl_and_skips_midiin2() {
        let ports = vec![
            "MIDIIN2 (Launch Control XL)".to_string(),
            "Launch Control XL".to_string(),
            "Some Other Synth".to_string(),
        ];
        assert_eq!(
            choose_auto_port(&ports).as_deref(),
            Some("Launch Control XL")
        );
    }
}
