//! Milestone 4 — Stage `4B-1`: Listen-Only Console MIDI Probe (`midir 0.11.1`).
//!
//! Purpose:
//! - Lists every connected MIDI Input and Output port name verbatim so we learn the
//!   exact port names and hardware revision (e.g., Launch Control XL MK1 vs MK2 vs XL 3)
//!   before designing any `mappings.json` bindings.
//! - Opens the chosen MIDI Input port strictly **listen-only** (never sends MIDI or SysEx).
//! - Prints every incoming message live (timestamp, raw hex bytes, message type, 1-based
//!   channel, control/note number, raw value, and normalized `0.0..=1.0`) and writes a full
//!   transcript + summary to `logs/midi_probe.log` on `Ctrl+C`.

use std::collections::{BTreeMap, BTreeSet};
use std::fs::{self, File, OpenOptions};
use std::io::{self, Write};
use std::path::Path;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::mpsc;
use std::time::{Duration, Instant};

use midir::{Ignore, MidiInput, MidiOutput};

static STOP_REQUESTED: AtomicBool = AtomicBool::new(false);

#[cfg(target_os = "windows")]
extern "system" fn console_ctrl_handler(_ctrl_type: u32) -> i32 {
    STOP_REQUESTED.store(true, Ordering::SeqCst);
    1
}

#[cfg(target_os = "windows")]
fn install_ctrl_c_handler() {
    extern "system" {
        fn SetConsoleCtrlHandler(
            handler: Option<extern "system" fn(u32) -> i32>,
            add: i32,
        ) -> i32;
    }
    unsafe {
        SetConsoleCtrlHandler(Some(console_ctrl_handler), 1);
    }
}

#[cfg(not(target_os = "windows"))]
fn install_ctrl_c_handler() {}

/// Decoded MIDI 1.0 message produced by `decode_midi_message()`.
#[derive(Debug, Clone, PartialEq)]
enum DecodedMidi {
    ControlChange {
        channel: u8, // 1..=16
        cc: u8,
        value: u8,
        norm: f32,
    },
    NoteOn {
        channel: u8, // 1..=16
        note: u8,
        velocity: u8,
        norm: f32,
    },
    NoteOff {
        channel: u8, // 1..=16
        note: u8,
        velocity: u8,
    },
    PitchBend {
        channel: u8, // 1..=16
        raw_14bit: u16,
        norm: f32,
    },
    SysEx {
        len: usize,
    },
    Other {
        status: u8,
        len: usize,
    },
}

fn decode_midi_message(msg: &[u8]) -> DecodedMidi {
    if msg.is_empty() {
        return DecodedMidi::Other { status: 0, len: 0 };
    }
    let status = msg[0];
    if status == 0xF0 {
        return DecodedMidi::SysEx { len: msg.len() };
    }
    let kind = status & 0xF0;
    let channel = (status & 0x0F) + 1;
    match (kind, msg.len()) {
        (0xB0, 3..) => {
            let cc = msg[1] & 0x7F;
            let value = msg[2] & 0x7F;
            DecodedMidi::ControlChange {
                channel,
                cc,
                value,
                norm: value as f32 / 127.0,
            }
        }
        (0x90, 3..) => {
            let note = msg[1] & 0x7F;
            let velocity = msg[2] & 0x7F;
            if velocity == 0 {
                // MIDI 1.0 convention: NoteOn with velocity 0 acts as NoteOff.
                DecodedMidi::NoteOff {
                    channel,
                    note,
                    velocity: 0,
                }
            } else {
                DecodedMidi::NoteOn {
                    channel,
                    note,
                    velocity,
                    norm: velocity as f32 / 127.0,
                }
            }
        }
        (0x80, 3..) => {
            let note = msg[1] & 0x7F;
            let velocity = msg[2] & 0x7F;
            DecodedMidi::NoteOff {
                channel,
                note,
                velocity,
            }
        }
        (0xE0, 3..) => {
            let lsb = (msg[1] & 0x7F) as u16;
            let msb = (msg[2] & 0x7F) as u16;
            let raw_14bit = (msb << 7) | lsb;
            DecodedMidi::PitchBend {
                channel,
                raw_14bit,
                norm: raw_14bit as f32 / 16383.0,
            }
        }
        _ => DecodedMidi::Other {
            status,
            len: msg.len(),
        },
    }
}

fn format_hex_bytes(bytes: &[u8]) -> String {
    bytes
        .iter()
        .map(|b| format!("{b:02X}"))
        .collect::<Vec<_>>()
        .join(" ")
}

fn format_decoded_line(elapsed_s: f64, raw: &[u8], decoded: &DecodedMidi) -> String {
    let hex = format_hex_bytes(raw);
    match decoded {
        DecodedMidi::ControlChange {
            channel,
            cc,
            value,
            norm,
        } => format!(
            "[t={elapsed_s:6.2}s] RAW=[{hex:<8}] | CC        | Ch {channel:<2} | CC #{cc:<3} | val={value:<3} ({norm:.3})"
        ),
        DecodedMidi::NoteOn {
            channel,
            note,
            velocity,
            norm,
        } => format!(
            "[t={elapsed_s:6.2}s] RAW=[{hex:<8}] | NoteOn    | Ch {channel:<2} | Note #{note:<3} | vel={velocity:<3} ({norm:.3})"
        ),
        DecodedMidi::NoteOff {
            channel,
            note,
            velocity,
        } => format!(
            "[t={elapsed_s:6.2}s] RAW=[{hex:<8}] | NoteOff   | Ch {channel:<2} | Note #{note:<3} | vel={velocity:<3}"
        ),
        DecodedMidi::PitchBend {
            channel,
            raw_14bit,
            norm,
        } => format!(
            "[t={elapsed_s:6.2}s] RAW=[{hex:<8}] | PitchBend | Ch {channel:<2} | val={raw_14bit:<5} ({norm:.3})"
        ),
        DecodedMidi::SysEx { len } => format!(
            "[t={elapsed_s:6.2}s] RAW=[{hex}] | SysEx     | len={len}"
        ),
        DecodedMidi::Other { status, len } => format!(
            "[t={elapsed_s:6.2}s] RAW=[{hex:<8}] | Other     | status=0x{status:02X} len={len}"
        ),
    }
}

fn open_log(path: &Path) -> File {
    if let Some(parent) = path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    OpenOptions::new()
        .create(true)
        .write(true)
        .truncate(true)
        .open(path)
        .expect("Failed to open logs/midi_probe.log")
}

fn log_line(file: &mut File, line: &str) {
    let _ = writeln!(file, "{line}");
    let _ = file.flush();
}

fn main() {
    install_ctrl_c_handler();

    let log_path = Path::new("logs/midi_probe.log");
    let mut log = open_log(log_path);

    #[cfg(target_os = "windows")]
    let backend_label = "midir 0.11.1 (Windows WinMM backend — single-client exclusive per port)";
    #[cfg(not(target_os = "windows"))]
    let backend_label = "midir 0.11.1";

    println!("=== Milestone 4 Stage 4B-1: Listen-Only MIDI Probe ===");
    println!("Backend: {backend_label}");
    println!("Mode:    LISTEN ONLY (never transmits MIDI or SysEx to hardware)\n");
    log_line(&mut log, "=== Milestone 4 Stage 4B-1: Listen-Only MIDI Probe ===");
    log_line(&mut log, &format!("Backend: {backend_label}"));

    // Enumerate MIDI Output ports too (read-only) so we can record exact output port names for later 4B-3.
    match MidiOutput::new("milkdrop-vj-midi-probe-out-enum") {
        Ok(midi_out) => {
            let out_ports = midi_out.ports();
            println!("Detected MIDI Output ports ({}):", out_ports.len());
            log_line(&mut log, &format!("MIDI Output ports ({}):", out_ports.len()));
            if out_ports.is_empty() {
                println!("  (none)");
                log_line(&mut log, "  (none)");
            } else {
                for (i, p) in out_ports.iter().enumerate() {
                    let name = midi_out
                        .port_name(p)
                        .unwrap_or_else(|_| "<unknown output port>".to_string());
                    let line = format!("  [OUT {}] {name}", i + 1);
                    println!("{line}");
                    log_line(&mut log, &line);
                }
            }
        }
        Err(e) => {
            let msg = format!("[WARN] Could not enumerate MIDI Output ports: {e}");
            println!("{msg}");
            log_line(&mut log, &msg);
        }
    }

    let mut midi_in = match MidiInput::new("milkdrop-vj-midi-probe") {
        Ok(m) => m,
        Err(e) => {
            let msg = format!("[ERROR] Failed to initialize MIDI input: {e}");
            eprintln!("{msg}");
            log_line(&mut log, &msg);
            std::process::exit(1);
        }
    };
    // Do NOT ignore SysEx so we also see template-change SysEx notifications if the controller sends them!
    midi_in.ignore(Ignore::ActiveSense);

    let in_ports = midi_in.ports();
    println!("\nDetected MIDI Input ports ({}):", in_ports.len());
    log_line(&mut log, &format!("MIDI Input ports ({}):", in_ports.len()));
    if in_ports.is_empty() {
        let msg = "  (No MIDI input ports found. Plug in your USB MIDI controller and rerun.)";
        println!("{msg}");
        log_line(&mut log, msg);
        return;
    }

    let mut default_idx = 0usize;
    let mut port_names = Vec::with_capacity(in_ports.len());
    for (i, p) in in_ports.iter().enumerate() {
        let name = midi_in
            .port_name(p)
            .unwrap_or_else(|_| "<unknown input port>".to_string());
        if name.to_lowercase().contains("launch control") && !name.to_lowercase().contains("hui") {
            default_idx = i;
        }
        let line = format!("  [{}] {name}", i + 1);
        println!("{line}");
        log_line(&mut log, &line);
        port_names.push(name);
    }

    print!(
        "\nSelect MIDI Input port [1-{}] (press Enter for [{}] `{}`): ",
        in_ports.len(),
        default_idx + 1,
        port_names[default_idx]
    );
    let _ = io::stdout().flush();

    let mut choice_str = String::new();
    let _ = io::stdin().read_line(&mut choice_str);
    let chosen_idx = choice_str
        .trim()
        .parse::<usize>()
        .ok()
        .and_then(|n| n.checked_sub(1))
        .filter(|&i| i < in_ports.len())
        .unwrap_or(default_idx);

    let chosen_port = &in_ports[chosen_idx];
    let chosen_name = port_names[chosen_idx].clone();
    let start_time = Instant::now();

    let (tx, rx) = mpsc::channel::<(f64, Vec<u8>)>();
    let _conn = match midi_in.connect(
        chosen_port,
        "milkdrop-vj-probe-in",
        move |_stamp_us, message, _| {
            let _ = tx.send((start_time.elapsed().as_secs_f64(), message.to_vec()));
        },
        (),
    ) {
        Ok(c) => c,
        Err(e) => {
            let err_text = format!("{e}");
            let msg = format!(
                "[ERROR] Could not open MIDI input port `{chosen_name}`: {err_text}\n\
                 Hint: On Windows WinMM, only one program can open a MIDI port at a time. \
                 Close Novation Components (browser tab), DAWs, or Resolume and try again."
            );
            eprintln!("{msg}");
            log_line(&mut log, &msg);
            std::process::exit(1);
        }
    };

    let open_msg = format!(
        "\nListening on MIDI Input: `{chosen_name}` (press Ctrl+C to stop and save logs/midi_probe.log)\n\
         Move faders, twist knobs, tap pads/side buttons/arrows — raw + decoded messages appear below:\n"
    );
    println!("{open_msg}");
    log_line(&mut log, &open_msg);

    let mut total_msgs = 0u64;
    let mut channels_seen: BTreeSet<u8> = BTreeSet::new();
    let mut ccs_seen: BTreeMap<(u8, u8), (u8, u8)> = BTreeMap::new(); // (ch, cc) -> (min, max)
    let mut notes_seen: BTreeSet<(u8, u8)> = BTreeSet::new();
    let mut sysex_count = 0u64;

    while !STOP_REQUESTED.load(Ordering::Relaxed) {
        match rx.recv_timeout(Duration::from_millis(50)) {
            Ok((elapsed_s, raw)) => {
                total_msgs += 1;
                let decoded = decode_midi_message(&raw);
                match decoded {
                    DecodedMidi::ControlChange {
                        channel, cc, value, ..
                    } => {
                        channels_seen.insert(channel);
                        ccs_seen
                            .entry((channel, cc))
                            .and_modify(|(lo, hi)| {
                                *lo = (*lo).min(value);
                                *hi = (*hi).max(value);
                            })
                            .or_insert((value, value));
                    }
                    DecodedMidi::NoteOn { channel, note, .. }
                    | DecodedMidi::NoteOff { channel, note, .. } => {
                        channels_seen.insert(channel);
                        notes_seen.insert((channel, note));
                    }
                    DecodedMidi::PitchBend { channel, .. } => {
                        channels_seen.insert(channel);
                    }
                    DecodedMidi::SysEx { .. } => {
                        sysex_count += 1;
                    }
                    DecodedMidi::Other { .. } => {}
                }
                let line = format_decoded_line(elapsed_s, &raw, &decoded);
                println!("{line}");
                log_line(&mut log, &line);
            }
            Err(mpsc::RecvTimeoutError::Timeout) => {}
            Err(mpsc::RecvTimeoutError::Disconnected) => break,
        }
    }

    let cc_list: Vec<String> = ccs_seen
        .iter()
        .map(|((ch, cc), (lo, hi))| format!("Ch{ch}:CC{cc}({lo}..{hi})"))
        .collect();
    let note_list: Vec<String> = notes_seen
        .iter()
        .map(|(ch, n)| format!("Ch{ch}:N{n}"))
        .collect();

    let summary = format!(
        "\n=== MIDI Probe Summary ===\n\
         Port opened:     {chosen_name}\n\
         Duration:        {:.2}s\n\
         Total messages:  {total_msgs} (SysEx: {sysex_count})\n\
         Channels seen:   {channels_seen:?}\n\
         Unique CCs ({}):  {}\n\
         Unique Notes ({}): {}\n\
         Log saved to:    {}",
        start_time.elapsed().as_secs_f64(),
        cc_list.len(),
        if cc_list.is_empty() {
            "(none)".to_string()
        } else {
            cc_list.join(", ")
        },
        note_list.len(),
        if note_list.is_empty() {
            "(none)".to_string()
        } else {
            note_list.join(", ")
        },
        log_path.display()
    );
    println!("{summary}");
    log_line(&mut log, &summary);
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn decodes_cc_note_pitch_bend_and_sysex_cleanly() {
        assert_eq!(
            decode_midi_message(&[0xB8, 77, 127]),
            DecodedMidi::ControlChange {
                channel: 9,
                cc: 77,
                value: 127,
                norm: 1.0,
            }
        );
        assert_eq!(
            decode_midi_message(&[0x98, 41, 127]),
            DecodedMidi::NoteOn {
                channel: 9,
                note: 41,
                velocity: 127,
                norm: 1.0,
            }
        );
        // NoteOn with velocity 0 is treated as NoteOff.
        assert_eq!(
            decode_midi_message(&[0x98, 41, 0]),
            DecodedMidi::NoteOff {
                channel: 9,
                note: 41,
                velocity: 0,
            }
        );
        assert_eq!(
            decode_midi_message(&[0x88, 41, 0]),
            DecodedMidi::NoteOff {
                channel: 9,
                note: 41,
                velocity: 0,
            }
        );
        assert_eq!(
            decode_midi_message(&[0xE0, 0x00, 0x40]),
            DecodedMidi::PitchBend {
                channel: 1,
                raw_14bit: 8192,
                norm: 8192.0 / 16383.0,
            }
        );
        assert_eq!(
            decode_midi_message(&[0xF0, 0x00, 0x20, 0x29, 0x02, 0x11, 0x77, 0x08, 0xF7]),
            DecodedMidi::SysEx { len: 9 }
        );
    }
}
