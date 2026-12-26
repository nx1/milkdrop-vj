//! Unified Control Bus (`0.0..=1.0`) and `mappings.json` configuration.
//!
//! Why we build this BEFORE any UI widgets or keyboard shortcuts:
//! Every live control in the app — whether moved by an `egui` widget, a remappable
//! keyboard shortcut (`2A-3`), or a future USB MIDI controller (Milestone 4) —
//! reads and writes through this single `ControlBus`. That means we never have to
//! rewrite the UI when adding keyboard remapping or MIDI Learn.
//!
//! Rust concepts explained for Python developers:
//! - **`BTreeMap<String, f32>`:** Like a Python `dict[str, float]`, except keys stay
//!   sorted alphabetically so logs and debug dumps are deterministic.
//! - **`#[derive(Serialize, Deserialize)]`:** Tells `serde` to generate JSON reader
//!   and writer code automatically at compile time (like Python `dataclasses` + `json`).

use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};

use serde::{Deserialize, Serialize};

/// Current `mappings.json` schema version:
/// `1` = legacy crossfader, `2` = per-deck level faders, `3` = Stage 6B FX1/FX2 redesign.
pub const CURRENT_SCHEMA_VERSION: u32 = 3;

/// Canonical Control Bus parameter names shared by UI widgets, keyboard, and MIDI.
pub mod param {
    // Stage 4B-2b: Independent per-deck visibility level faders (`0.0` = black, `1.0` = 100% visible).
    pub const DECK_A_LEVEL: &str = "deck_a.level";
    pub const DECK_B_LEVEL: &str = "deck_b.level";
    pub const MIXER_SOLO_A: &str = "mixer.solo_a";
    pub const MIXER_BOTH_FULL: &str = "mixer.both_full";
    pub const MIXER_SOLO_B: &str = "mixer.solo_b";

    pub const MIXER_BLEND_MODE: &str = "mixer.blend_mode";
    pub const MASTER_BLACKOUT: &str = "master.blackout";
    pub const DECK_A_TRANSITION_SMOOTH: &str = "deck_a.transition_smooth";
    pub const DECK_B_TRANSITION_SMOOTH: &str = "deck_b.transition_smooth";

    // Milestone 3 (3A): Per-deck 3-band Visual EQ (`0.5` = unity 1.0x) and Kill toggles.
    pub const DECK_A_EQ_BASS: &str = "deck_a.eq.bass";
    pub const DECK_A_EQ_MID: &str = "deck_a.eq.mid";
    pub const DECK_A_EQ_TREBLE: &str = "deck_a.eq.treble";
    pub const DECK_A_EQ_BASS_KILL: &str = "deck_a.eq.bass_kill";
    pub const DECK_A_EQ_MID_KILL: &str = "deck_a.eq.mid_kill";
    pub const DECK_A_EQ_TREBLE_KILL: &str = "deck_a.eq.treble_kill";
    pub const DECK_B_EQ_BASS: &str = "deck_b.eq.bass";
    pub const DECK_B_EQ_MID: &str = "deck_b.eq.mid";
    pub const DECK_B_EQ_TREBLE: &str = "deck_b.eq.treble";
    pub const DECK_B_EQ_BASS_KILL: &str = "deck_b.eq.bass_kill";
    pub const DECK_B_EQ_MID_KILL: &str = "deck_b.eq.mid_kill";
    pub const DECK_B_EQ_TREBLE_KILL: &str = "deck_b.eq.treble_kill";

    // Milestone 3 (3B): Manual Beat Pulse (`Space`), Tap Tempo (`T`), Auto-Pulse toggle & strength.
    pub const MASTER_BEAT_PULSE: &str = "master.beat_pulse";
    pub const MASTER_TAP_TEMPO: &str = "master.tap_tempo";
    pub const MASTER_BEAT_AUTO: &str = "master.beat_auto";
    pub const MASTER_BEAT_STRENGTH: &str = "master.beat_strength";

    // Stage 6B: Two Symmetric GPU Effect Racks (FX1 Color & Light + FX2 Optics & Trails)
    // plus independent simultaneous per-unit routing (Deck A, Deck B, and/or Master).
    pub const MASTER_FX_HUE: &str = "master.fx.hue";
    pub const MASTER_FX_COLORIZE: &str = "master.fx.colorize";
    pub const MASTER_FX_VIBRANCE: &str = "master.fx.vibrance";
    pub const MASTER_FX_INVERT: &str = "master.fx.invert";
    pub const MASTER_FX_INVERT_DARK: &str = "master.fx.invert_dark";
    pub const MASTER_FX_TRAILS: &str = "master.fx.trails";
    pub const MASTER_FX_RGB_PRISM: &str = "master.fx.rgb_prism";
    pub const MASTER_FX_EDGE: &str = "master.fx.edge";
    pub const MASTER_FX_HIT: &str = "master.fx.hit";
    pub const MASTER_FX_HIT_LATCH: &str = "master.fx.hit_latch";
    pub const MASTER_FX1_ROUTE_A: &str = "master.fx1.route_a";
    pub const MASTER_FX1_ROUTE_B: &str = "master.fx1.route_b";
    pub const MASTER_FX1_ROUTE_MASTER: &str = "master.fx1.route_master";
    pub const MASTER_FX2_ROUTE_A: &str = "master.fx2.route_a";
    pub const MASTER_FX2_ROUTE_B: &str = "master.fx2.route_b";
    pub const MASTER_FX2_ROUTE_MASTER: &str = "master.fx2.route_master";

    // Milestone 4 (4A): Software Input Trim Gain (`0.0..=1.0` -> `-24 dB .. +24 dB`, `0.5` = `0 dB`).
    pub const AUDIO_INPUT_GAIN: &str = "audio.input_gain";

    // One-shot trigger targets (queued as actions rather than stored as continuous values).
    pub const DECK_A_PREV_PRESET: &str = "deck_a.prev_preset";
    pub const DECK_A_NEXT_PRESET: &str = "deck_a.next_preset";
    pub const DECK_B_PREV_PRESET: &str = "deck_b.prev_preset";
    pub const DECK_B_NEXT_PRESET: &str = "deck_b.next_preset";
    pub const DECK_A_TEST_BLANK: &str = "deck_a.test_blank";
    pub const BROWSER_LOAD_OFF_AIR: &str = "browser.load_off_air";
    pub const BROWSER_SELECT_PREV: &str = "browser.select_prev";
    pub const BROWSER_SELECT_NEXT: &str = "browser.select_next";
    pub const DECK_A_LOAD_SELECTED: &str = "deck_a.load_selected";
    pub const DECK_B_LOAD_SELECTED: &str = "deck_b.load_selected";

    // Milestone 4 (4B-2): MIDI Load Safety modifier (hold Device + Hot Bank pad to Force Load On-Air).
    pub const MIDI_MODIFIER_FORCE: &str = "midi.modifier_force";

    // Milestone 3 (3D): Hot-Preset Banks (`1`–`4` Deck A, `5`–`8` Deck B).
    pub const DECK_A_HOT_BANK_1: &str = "deck_a.hot_bank_1";
    pub const DECK_A_HOT_BANK_2: &str = "deck_a.hot_bank_2";
    pub const DECK_A_HOT_BANK_3: &str = "deck_a.hot_bank_3";
    pub const DECK_A_HOT_BANK_4: &str = "deck_a.hot_bank_4";
    pub const DECK_B_HOT_BANK_1: &str = "deck_b.hot_bank_1";
    pub const DECK_B_HOT_BANK_2: &str = "deck_b.hot_bank_2";
    pub const DECK_B_HOT_BANK_3: &str = "deck_b.hot_bank_3";
    pub const DECK_B_HOT_BANK_4: &str = "deck_b.hot_bank_4";

    /// Returns the canonical Control Bus target string for a Hot-Preset Bank pad (`slot` in `0..4`).
    pub fn hot_bank_target(is_deck_a: bool, slot: usize) -> Option<&'static str> {
        match (is_deck_a, slot) {
            (true, 0) => Some(DECK_A_HOT_BANK_1),
            (true, 1) => Some(DECK_A_HOT_BANK_2),
            (true, 2) => Some(DECK_A_HOT_BANK_3),
            (true, 3) => Some(DECK_A_HOT_BANK_4),
            (false, 0) => Some(DECK_B_HOT_BANK_1),
            (false, 1) => Some(DECK_B_HOT_BANK_2),
            (false, 2) => Some(DECK_B_HOT_BANK_3),
            (false, 3) => Some(DECK_B_HOT_BANK_4),
            _ => None,
        }
    }

    /// Parses a Hot-Preset Bank target string back into `(is_deck_a, slot_idx)`.
    pub fn parse_hot_bank_target(target: &str) -> Option<(bool, usize)> {
        match target {
            DECK_A_HOT_BANK_1 => Some((true, 0)),
            DECK_A_HOT_BANK_2 => Some((true, 1)),
            DECK_A_HOT_BANK_3 => Some((true, 2)),
            DECK_A_HOT_BANK_4 => Some((true, 3)),
            DECK_B_HOT_BANK_1 => Some((false, 0)),
            DECK_B_HOT_BANK_2 => Some((false, 1)),
            DECK_B_HOT_BANK_3 => Some((false, 2)),
            DECK_B_HOT_BANK_4 => Some((false, 3)),
            _ => None,
        }
    }
}

/// Number of GPU blend modes supported by Milestone 2 (`2A-2`).
pub const BLEND_MODE_COUNT: usize = 5;

/// How a keyboard key or MIDI input modifies a Control Bus target.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum MappingMode {
    /// Fires a one-shot action on press.
    Trigger,
    /// Flips a parameter between `0.0` and `1.0` on each press.
    Toggle,
    /// Sets `value` while held, returns to `0.0` on release.
    Momentary,
    /// Jumps a parameter directly to `value`.
    Set,
    /// Adds `step` (positive or negative), clamped to `0.0..=1.0`.
    Nudge,
    /// Advances a discrete parameter across `steps` evenly spaced states in `0.0..=1.0`, wrapping around.
    Cycle,
    /// Maps a continuous MIDI CC (`0..=127`) linearly onto `min..=max`.
    Continuous,
}

/// One keyboard binding stored in `mappings.json`.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct KeyboardMapping {
    /// Key name (for example `"BracketLeft"`, `"ArrowRight"`, `"M"`, `"Backspace"`, `"A"`).
    pub key: String,
    /// Required modifiers (for example `[]`, `["Shift"]`, `["Ctrl"]`).
    #[serde(default)]
    pub modifiers: Vec<String>,
    /// Target Control Bus parameter or trigger name (for example `"deck_a.level"`).
    pub target: String,
    /// How pressing/releasing this key updates `target`.
    pub mode: MappingMode,
    /// Target value for `set`, `momentary`, or `trigger` modes (normalized `0.0..=1.0`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub value: Option<f32>,
    /// Signed step for `nudge` mode (for example `-0.05` or `+0.05`).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub step: Option<f32>,
    /// Number of discrete states for `cycle` mode (for example `5` blend modes).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub steps: Option<usize>,
    /// For preset load triggers: `true` forces a hard cut (`smooth_transition = false`).
    #[serde(default, skip_serializing_if = "is_false")]
    pub hard_cut: bool,
    /// For preset load triggers: `true` bypasses on-air load protection.
    #[serde(default, skip_serializing_if = "is_false")]
    pub force_on_air: bool,
}

/// One MIDI binding stored in `mappings.json` (keyed by `(channel, kind, number)`).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct MidiMapping {
    pub device: String,
    pub channel: u8,
    pub kind: String,
    pub number: u8,
    pub target: String,
    pub mode: MappingMode,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub min: Option<f32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub max: Option<f32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub value: Option<f32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub steps: Option<usize>,
}

fn is_false(v: &bool) -> bool {
    !*v
}

/// Top-level `mappings.json` schema (Section 5.2 of the design document).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct MappingsConfig {
    pub schema_version: u32,
    pub keyboard: Vec<KeyboardMapping>,
    #[serde(default)]
    pub midi: Vec<MidiMapping>,
}

impl Default for MappingsConfig {
    fn default() -> Self {
        Self {
            schema_version: CURRENT_SCHEMA_VERSION,
            keyboard: vec![
                KeyboardMapping {
                    key: "BracketLeft".to_string(),
                    modifiers: vec![],
                    target: param::MIXER_SOLO_A.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "Backslash".to_string(),
                    modifiers: vec![],
                    target: param::MIXER_BOTH_FULL.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "BracketRight".to_string(),
                    modifiers: vec![],
                    target: param::MIXER_SOLO_B.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "R".to_string(),
                    modifiers: vec![],
                    target: param::DECK_A_LEVEL.to_string(),
                    mode: MappingMode::Nudge,
                    value: None,
                    step: Some(0.05),
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "F".to_string(),
                    modifiers: vec![],
                    target: param::DECK_A_LEVEL.to_string(),
                    mode: MappingMode::Nudge,
                    value: None,
                    step: Some(-0.05),
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "U".to_string(),
                    modifiers: vec![],
                    target: param::DECK_B_LEVEL.to_string(),
                    mode: MappingMode::Nudge,
                    value: None,
                    step: Some(0.05),
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "J".to_string(),
                    modifiers: vec![],
                    target: param::DECK_B_LEVEL.to_string(),
                    mode: MappingMode::Nudge,
                    value: None,
                    step: Some(-0.05),
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "M".to_string(),
                    modifiers: vec![],
                    target: param::MIXER_BLEND_MODE.to_string(),
                    mode: MappingMode::Cycle,
                    value: None,
                    step: None,
                    steps: Some(BLEND_MODE_COUNT),
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "Backspace".to_string(),
                    modifiers: vec![],
                    target: param::MASTER_BLACKOUT.to_string(),
                    mode: MappingMode::Toggle,
                    value: None,
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "Enter".to_string(),
                    modifiers: vec![],
                    target: param::BROWSER_LOAD_OFF_AIR.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "Enter".to_string(),
                    modifiers: vec!["Shift".to_string()],
                    target: param::BROWSER_LOAD_OFF_AIR.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: true,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "A".to_string(),
                    modifiers: vec![],
                    target: param::DECK_A_LOAD_SELECTED.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "A".to_string(),
                    modifiers: vec!["Shift".to_string()],
                    target: param::DECK_A_LOAD_SELECTED.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: true,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "A".to_string(),
                    modifiers: vec!["Ctrl".to_string()],
                    target: param::DECK_A_LOAD_SELECTED.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: true,
                },
                KeyboardMapping {
                    key: "B".to_string(),
                    modifiers: vec![],
                    target: param::DECK_B_LOAD_SELECTED.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "B".to_string(),
                    modifiers: vec!["Shift".to_string()],
                    target: param::DECK_B_LOAD_SELECTED.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: true,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "B".to_string(),
                    modifiers: vec!["Ctrl".to_string()],
                    target: param::DECK_B_LOAD_SELECTED.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: true,
                },
                // Milestone 3 (3A): Per-deck Visual EQ Kill switches (Q/W/E = Deck A, I/O/P = Deck B).
                KeyboardMapping {
                    key: "Q".to_string(),
                    modifiers: vec![],
                    target: param::DECK_A_EQ_BASS_KILL.to_string(),
                    mode: MappingMode::Toggle,
                    value: None,
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "W".to_string(),
                    modifiers: vec![],
                    target: param::DECK_A_EQ_MID_KILL.to_string(),
                    mode: MappingMode::Toggle,
                    value: None,
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "E".to_string(),
                    modifiers: vec![],
                    target: param::DECK_A_EQ_TREBLE_KILL.to_string(),
                    mode: MappingMode::Toggle,
                    value: None,
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "I".to_string(),
                    modifiers: vec![],
                    target: param::DECK_B_EQ_BASS_KILL.to_string(),
                    mode: MappingMode::Toggle,
                    value: None,
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "O".to_string(),
                    modifiers: vec![],
                    target: param::DECK_B_EQ_MID_KILL.to_string(),
                    mode: MappingMode::Toggle,
                    value: None,
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "P".to_string(),
                    modifiers: vec![],
                    target: param::DECK_B_EQ_TREBLE_KILL.to_string(),
                    mode: MappingMode::Toggle,
                    value: None,
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                // Milestone 3 (3B): Manual Beat Pulse (`Space`) & Tap Tempo (`T`).
                KeyboardMapping {
                    key: "Space".to_string(),
                    modifiers: vec![],
                    target: param::MASTER_BEAT_PULSE.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "T".to_string(),
                    modifiers: vec![],
                    target: param::MASTER_TAP_TEMPO.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                // Stage 6B: Momentary GPU FX performance hits (Z = Glitch Slice Hit, X = Invert).
                KeyboardMapping {
                    key: "Z".to_string(),
                    modifiers: vec![],
                    target: param::MASTER_FX_HIT.to_string(),
                    mode: MappingMode::Momentary,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "X".to_string(),
                    modifiers: vec![],
                    target: param::MASTER_FX_INVERT.to_string(),
                    mode: MappingMode::Momentary,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                // Milestone 3 (3D): Hot-Preset Banks (`1`-`4` Deck A, `5`-`8` Deck B).
                KeyboardMapping {
                    key: "1".to_string(),
                    modifiers: vec![],
                    target: param::DECK_A_HOT_BANK_1.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "2".to_string(),
                    modifiers: vec![],
                    target: param::DECK_A_HOT_BANK_2.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "3".to_string(),
                    modifiers: vec![],
                    target: param::DECK_A_HOT_BANK_3.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "4".to_string(),
                    modifiers: vec![],
                    target: param::DECK_A_HOT_BANK_4.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "5".to_string(),
                    modifiers: vec![],
                    target: param::DECK_B_HOT_BANK_1.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "6".to_string(),
                    modifiers: vec![],
                    target: param::DECK_B_HOT_BANK_2.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "7".to_string(),
                    modifiers: vec![],
                    target: param::DECK_B_HOT_BANK_3.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
                KeyboardMapping {
                    key: "8".to_string(),
                    modifiers: vec![],
                    target: param::DECK_B_HOT_BANK_4.to_string(),
                    mode: MappingMode::Trigger,
                    value: Some(1.0),
                    step: None,
                    steps: None,
                    hard_cut: false,
                    force_on_air: false,
                },
            ],
            midi: Self::launch_control_xl_mk2_defaults(),
        }
    }
}

/// Human-readable short label for any canonical Control Bus target (used in MIDI Learn & Pickup hints).
pub fn target_display_name(target: &str) -> String {
    match target {
        param::DECK_A_LEVEL => "Deck A: Level".to_string(),
        param::DECK_B_LEVEL => "Deck B: Level".to_string(),
        param::MIXER_SOLO_A => "Mixer: Solo Deck A (A 100% / B 0%)".to_string(),
        param::MIXER_BOTH_FULL => "Mixer: Both Full (A 100% / B 100%)".to_string(),
        param::MIXER_SOLO_B => "Mixer: Solo Deck B (A 0% / B 100%)".to_string(),
        param::MIXER_BLEND_MODE => "Blend Mode".to_string(),
        param::MASTER_BLACKOUT => "Emergency Blackout".to_string(),
        param::AUDIO_INPUT_GAIN => "Input Trim Gain".to_string(),
        param::DECK_A_EQ_BASS => "Deck A EQ: Bass".to_string(),
        param::DECK_A_EQ_MID => "Deck A EQ: Mid".to_string(),
        param::DECK_A_EQ_TREBLE => "Deck A EQ: Treble".to_string(),
        param::DECK_B_EQ_BASS => "Deck B EQ: Bass".to_string(),
        param::DECK_B_EQ_MID => "Deck B EQ: Mid".to_string(),
        param::DECK_B_EQ_TREBLE => "Deck B EQ: Treble".to_string(),
        param::DECK_A_EQ_BASS_KILL => "Deck A EQ: Bass Kill".to_string(),
        param::DECK_A_EQ_MID_KILL => "Deck A EQ: Mid Kill".to_string(),
        param::DECK_A_EQ_TREBLE_KILL => "Deck A EQ: Treble Kill".to_string(),
        param::DECK_B_EQ_BASS_KILL => "Deck B EQ: Bass Kill".to_string(),
        param::DECK_B_EQ_MID_KILL => "Deck B EQ: Mid Kill".to_string(),
        param::DECK_B_EQ_TREBLE_KILL => "Deck B EQ: Treble Kill".to_string(),
        param::MASTER_FX_HUE => "FX1: Hue Shift".to_string(),
        param::MASTER_FX_COLORIZE => "FX1: Colorize".to_string(),
        param::MASTER_FX_VIBRANCE => "FX1: Vibrance / Black Crush".to_string(),
        param::MASTER_FX_INVERT => "FX1: Color Invert".to_string(),
        param::MASTER_FX_INVERT_DARK => "FX1: Invert Black-Safe (BLK)".to_string(),
        param::MASTER_FX_TRAILS => "FX2: Feedback Trails".to_string(),
        param::MASTER_FX_RGB_PRISM => "FX2: RGB Prism".to_string(),
        param::MASTER_FX_EDGE => "FX2: Blacklight Edge".to_string(),
        param::MASTER_FX_HIT => "FX2: Glitch Slice Hit".to_string(),
        param::MASTER_FX_HIT_LATCH => "FX2: Hit Mode (HLD/LAT)".to_string(),
        param::MASTER_FX1_ROUTE_A => "FX1 Route: Deck A".to_string(),
        param::MASTER_FX1_ROUTE_B => "FX1 Route: Deck B".to_string(),
        param::MASTER_FX1_ROUTE_MASTER => "FX1 Route: Master".to_string(),
        param::MASTER_FX2_ROUTE_A => "FX2 Route: Deck A".to_string(),
        param::MASTER_FX2_ROUTE_B => "FX2 Route: Deck B".to_string(),
        param::MASTER_FX2_ROUTE_MASTER => "FX2 Route: Master".to_string(),
        param::MASTER_BEAT_PULSE => "Master: Manual Beat Pulse".to_string(),
        param::MASTER_TAP_TEMPO => "Master: Tap Tempo".to_string(),
        param::MASTER_BEAT_AUTO => "Master: Auto-Pulse Toggle".to_string(),
        param::MASTER_BEAT_STRENGTH => "Master: Beat Pulse Strength".to_string(),
        param::BROWSER_SELECT_PREV => "Browser: Previous Row".to_string(),
        param::BROWSER_SELECT_NEXT => "Browser: Next Row".to_string(),
        param::BROWSER_LOAD_OFF_AIR => "Browser: Load Off-Air Deck".to_string(),
        param::DECK_A_LOAD_SELECTED => "Deck A: Load Selected Preset".to_string(),
        param::DECK_B_LOAD_SELECTED => "Deck B: Load Selected Preset".to_string(),
        param::DECK_A_HOT_BANK_1 => "Deck A: Hot-Preset Bank 1".to_string(),
        param::DECK_A_HOT_BANK_2 => "Deck A: Hot-Preset Bank 2".to_string(),
        param::DECK_A_HOT_BANK_3 => "Deck A: Hot-Preset Bank 3".to_string(),
        param::DECK_A_HOT_BANK_4 => "Deck A: Hot-Preset Bank 4".to_string(),
        param::DECK_B_HOT_BANK_1 => "Deck B: Hot-Preset Bank 1".to_string(),
        param::DECK_B_HOT_BANK_2 => "Deck B: Hot-Preset Bank 2".to_string(),
        param::DECK_B_HOT_BANK_3 => "Deck B: Hot-Preset Bank 3".to_string(),
        param::DECK_B_HOT_BANK_4 => "Deck B: Hot-Preset Bank 4".to_string(),
        param::MIDI_MODIFIER_FORCE => "Modifier: Force Load On-Air (Hold)".to_string(),
        other => other.to_string(),
    }
}

impl MidiMapping {
    /// Returns a compact `(channel, kind, number)` badge (for example `"Ch1 CC 80"`, `"Ch1 Note 41"`).
    pub fn short_badge(&self) -> String {
        match self.kind.to_ascii_lowercase().as_str() {
            "cc" | "control_change" => format!("Ch{} CC {}", self.channel, self.number),
            "note" | "note_on" | "note_off" => format!("Ch{} Note {}", self.channel, self.number),
            "pitch_bend" | "pitchbend" => format!("Ch{} PitchBend", self.channel),
            other => format!("Ch{} {} {}", self.channel, other, self.number),
        }
    }

    pub fn mode_badge(&self) -> &'static str {
        match self.mode {
            MappingMode::Continuous => "Cont",
            MappingMode::Trigger => "Trig",
            MappingMode::Toggle => "Toggle",
            MappingMode::Momentary => "Hold",
            MappingMode::Cycle => "Cycle",
            MappingMode::Set => "Set",
            MappingMode::Nudge => "Nudge",
        }
    }

    pub fn action_description(&self) -> String {
        target_display_name(&self.target)
    }
}

impl KeyboardMapping {
    /// Returns a compact human-readable key badge (for example `"["`, `"Shift+Enter"`, `"Ctrl+A"`).
    pub fn short_key_badge(&self) -> String {
        let base = short_key_name(&self.key);
        if self.modifiers.is_empty() {
            base.to_string()
        } else {
            format!("{}+{base}", self.modifiers.join("+"))
        }
    }

    /// Returns a clear plain-language description of what this binding does for the Keys modal.
    pub fn action_description(&self) -> String {
        match (self.target.as_str(), self.mode, self.value, self.step, self.hard_cut, self.force_on_air) {
            (param::MIXER_SOLO_A, MappingMode::Trigger, _, _, _, _) => {
                "Mixer: Solo Deck A (A 100% / B 0%)".to_string()
            }
            (param::MIXER_BOTH_FULL, MappingMode::Trigger, _, _, _, _) => {
                "Mixer: Both Full (A 100% / B 100%)".to_string()
            }
            (param::MIXER_SOLO_B, MappingMode::Trigger, _, _, _, _) => {
                "Mixer: Solo Deck B (A 0% / B 100%)".to_string()
            }
            (param::DECK_A_LEVEL, MappingMode::Nudge, _, Some(s), _, _) if s > 0.0 => {
                format!("Deck A Level: Fade Up ({s:+.2})")
            }
            (param::DECK_A_LEVEL, MappingMode::Nudge, _, Some(s), _, _) => {
                format!("Deck A Level: Fade Down ({s:+.2})")
            }
            (param::DECK_B_LEVEL, MappingMode::Nudge, _, Some(s), _, _) if s > 0.0 => {
                format!("Deck B Level: Fade Up ({s:+.2})")
            }
            (param::DECK_B_LEVEL, MappingMode::Nudge, _, Some(s), _, _) => {
                format!("Deck B Level: Fade Down ({s:+.2})")
            }
            (param::MIXER_BLEND_MODE, MappingMode::Cycle, _, _, _, _) => {
                "Blend Mode: Cycle Next".to_string()
            }
            (param::MASTER_BLACKOUT, MappingMode::Toggle, _, _, _, _) => {
                "Emergency Blackout: Toggle".to_string()
            }
            (param::BROWSER_LOAD_OFF_AIR, _, _, _, true, _) => {
                "Browser: Load Off-Air Deck (Hard Cut)".to_string()
            }
            (param::BROWSER_LOAD_OFF_AIR, _, _, _, false, _) => {
                "Browser: Load Off-Air Deck (Smooth)".to_string()
            }
            (param::DECK_A_LOAD_SELECTED, _, _, _, true, true) => {
                "Deck A: Force Load + Hard Cut".to_string()
            }
            (param::DECK_A_LOAD_SELECTED, _, _, _, false, true) => {
                "Deck A: Force Load (Override On-Air)".to_string()
            }
            (param::DECK_A_LOAD_SELECTED, _, _, _, true, false) => {
                "Deck A: Load Selected (Hard Cut)".to_string()
            }
            (param::DECK_A_LOAD_SELECTED, _, _, _, false, false) => {
                "Deck A: Load Selected".to_string()
            }
            (param::DECK_B_LOAD_SELECTED, _, _, _, true, true) => {
                "Deck B: Force Load + Hard Cut".to_string()
            }
            (param::DECK_B_LOAD_SELECTED, _, _, _, false, true) => {
                "Deck B: Force Load (Override On-Air)".to_string()
            }
            (param::DECK_B_LOAD_SELECTED, _, _, _, true, false) => {
                "Deck B: Load Selected (Hard Cut)".to_string()
            }
            (param::DECK_B_LOAD_SELECTED, _, _, _, false, false) => {
                "Deck B: Load Selected".to_string()
            }
            (param::DECK_A_EQ_BASS_KILL, MappingMode::Toggle, _, _, _, _) => {
                "Deck A EQ: Bass Kill Toggle".to_string()
            }
            (param::DECK_A_EQ_MID_KILL, MappingMode::Toggle, _, _, _, _) => {
                "Deck A EQ: Mid Kill Toggle".to_string()
            }
            (param::DECK_A_EQ_TREBLE_KILL, MappingMode::Toggle, _, _, _, _) => {
                "Deck A EQ: Treble Kill Toggle".to_string()
            }
            (param::DECK_B_EQ_BASS_KILL, MappingMode::Toggle, _, _, _, _) => {
                "Deck B EQ: Bass Kill Toggle".to_string()
            }
            (param::DECK_B_EQ_MID_KILL, MappingMode::Toggle, _, _, _, _) => {
                "Deck B EQ: Mid Kill Toggle".to_string()
            }
            (param::DECK_B_EQ_TREBLE_KILL, MappingMode::Toggle, _, _, _, _) => {
                "Deck B EQ: Treble Kill Toggle".to_string()
            }
            (param::MASTER_BEAT_PULSE, MappingMode::Trigger, _, _, _, _) => {
                "Master: Manual Beat Pulse".to_string()
            }
            (param::MASTER_TAP_TEMPO, MappingMode::Trigger, _, _, _, _) => {
                "Master: Tap Tempo".to_string()
            }
            (param::MASTER_FX_HIT, MappingMode::Momentary, _, _, _, _) => {
                "FX2: Glitch Slice Hit (Hold)".to_string()
            }
            (param::MASTER_FX_INVERT, MappingMode::Momentary, _, _, _, _) => {
                "FX1: Color Invert (Hold)".to_string()
            }
            (param::MASTER_FX_INVERT_DARK, MappingMode::Toggle, _, _, _, _) => {
                "FX1: Invert Black-Safe (BLK) Toggle".to_string()
            }
            (param::DECK_A_HOT_BANK_1, MappingMode::Trigger, _, _, _, _) => {
                "Deck A: Hot-Preset Bank 1".to_string()
            }
            (param::DECK_A_HOT_BANK_2, MappingMode::Trigger, _, _, _, _) => {
                "Deck A: Hot-Preset Bank 2".to_string()
            }
            (param::DECK_A_HOT_BANK_3, MappingMode::Trigger, _, _, _, _) => {
                "Deck A: Hot-Preset Bank 3".to_string()
            }
            (param::DECK_A_HOT_BANK_4, MappingMode::Trigger, _, _, _, _) => {
                "Deck A: Hot-Preset Bank 4".to_string()
            }
            (param::DECK_B_HOT_BANK_1, MappingMode::Trigger, _, _, _, _) => {
                "Deck B: Hot-Preset Bank 1".to_string()
            }
            (param::DECK_B_HOT_BANK_2, MappingMode::Trigger, _, _, _, _) => {
                "Deck B: Hot-Preset Bank 2".to_string()
            }
            (param::DECK_B_HOT_BANK_3, MappingMode::Trigger, _, _, _, _) => {
                "Deck B: Hot-Preset Bank 3".to_string()
            }
            (param::DECK_B_HOT_BANK_4, MappingMode::Trigger, _, _, _, _) => {
                "Deck B: Hot-Preset Bank 4".to_string()
            }
            _ => format!("{} ({:?})", self.target, self.mode),
        }
    }
}

/// Converts a canonical key name (like `"BracketLeft"`, `"ArrowRight"`, `"Backspace"`) into
/// a compact button hint string (`"["`, `"->"`, `"Bksp"`).
pub fn short_key_name(key: &str) -> &str {
    match key {
        "BracketLeft" => "[",
        "BracketRight" => "]",
        "Backslash" => "\\",
        "Hash" => "#",
        "Backquote" => "`",
        "ArrowLeft" => "<-",
        "ArrowRight" => "->",
        "ArrowUp" => "Up",
        "ArrowDown" => "Down",
        "Backspace" => "Bksp",
        "Delete" => "Del",
        "Insert" => "Ins",
        "PageUp" => "PgUp",
        "PageDown" => "PgDn",
        "Enter" => "Enter",
        "Space" => "Space",
        "Slash" => "/",
        "Minus" => "-",
        "Equal" => "=",
        "Comma" => ",",
        "Period" => ".",
        "Semicolon" => ";",
        "Quote" => "'",
        other => other,
    }
}

/// Returns canonical sorted modifier names (`["Ctrl", "Shift", "Alt"]`) for exact matching.
pub fn normalize_modifiers(shift: bool, ctrl: bool, alt: bool) -> Vec<String> {
    let mut mods = Vec::new();
    if ctrl {
        mods.push("Ctrl".to_string());
    }
    if shift {
        mods.push("Shift".to_string());
    }
    if alt {
        mods.push("Alt".to_string());
    }
    mods
}

fn modifiers_equal(a: &[String], b: &[String]) -> bool {
    if a.len() != b.len() {
        return false;
    }
    let norm = |list: &[String]| {
        let mut s = false;
        let mut c = false;
        let mut al = false;
        for m in list {
            if m.eq_ignore_ascii_case("shift") {
                s = true;
            } else if m.eq_ignore_ascii_case("ctrl") || m.eq_ignore_ascii_case("control") {
                c = true;
            } else if m.eq_ignore_ascii_case("alt") {
                al = true;
            }
        }
        (c, s, al)
    };
    norm(a) == norm(b)
}

impl MappingsConfig {
    /// Verified Novation Launch Control XL MK2 default profile on User Template #1 (`Ch 1`).
    /// Matches `midi_profiles/novation_launch_control_xl_mk2.json` 1:1.
    pub fn launch_control_xl_mk2_defaults() -> Vec<MidiMapping> {
        let dev = || "Launch Control XL".to_string();
        let cc_cont = |number: u8, target: &str| MidiMapping {
            device: dev(),
            channel: 1,
            kind: "cc".to_string(),
            number,
            target: target.to_string(),
            mode: MappingMode::Continuous,
            min: Some(0.0),
            max: Some(1.0),
            value: None,
            steps: None,
        };
        let note_btn = |number: u8, target: &str, mode: MappingMode| MidiMapping {
            device: dev(),
            channel: 1,
            kind: "note".to_string(),
            number,
            target: target.to_string(),
            mode,
            min: None,
            max: None,
            value: Some(1.0),
            steps: None,
        };
        let cc_btn = |number: u8, target: &str, mode: MappingMode, steps: Option<usize>| MidiMapping {
            device: dev(),
            channel: 1,
            kind: "cc".to_string(),
            number,
            target: target.to_string(),
            mode,
            min: None,
            max: None,
            value: if steps.is_some() { None } else { Some(1.0) },
            steps,
        };

        vec![
            // Symmetric 8 Faders: Cols 1-3 Deck A EQ, Col 4 Deck A Level, Col 5 Deck B Level, Cols 6-8 Deck B EQ
            cc_cont(77, param::DECK_A_EQ_BASS),
            cc_cont(78, param::DECK_A_EQ_MID),
            cc_cont(79, param::DECK_A_EQ_TREBLE),
            cc_cont(80, param::DECK_A_LEVEL),
            cc_cont(81, param::DECK_B_LEVEL),
            cc_cont(82, param::DECK_B_EQ_TREBLE),
            cc_cont(83, param::DECK_B_EQ_MID),
            cc_cont(84, param::DECK_B_EQ_BASS),
            // Knob Row 1: FX1 (Hue, Colorize, Vibrance) + Input Trim + Beat Pulse Strength
            cc_cont(13, param::MASTER_FX_HUE),
            cc_cont(14, param::MASTER_FX_COLORIZE),
            cc_cont(15, param::MASTER_FX_VIBRANCE),
            cc_cont(16, param::AUDIO_INPUT_GAIN),
            cc_cont(17, param::MASTER_BEAT_STRENGTH),
            // Knob Row 2 (Cols 1-3): FX2 (Trails, RGB Prism, Blacklight Edge)
            cc_cont(29, param::MASTER_FX_TRAILS),
            cc_cont(30, param::MASTER_FX_RGB_PRISM),
            cc_cont(31, param::MASTER_FX_EDGE),
            // Track Focus Pads (Row 1): Deck A Hot Banks 1-4 + Deck B Hot Banks 1-4
            note_btn(41, param::DECK_A_HOT_BANK_1, MappingMode::Trigger),
            note_btn(42, param::DECK_A_HOT_BANK_2, MappingMode::Trigger),
            note_btn(43, param::DECK_A_HOT_BANK_3, MappingMode::Trigger),
            note_btn(44, param::DECK_A_HOT_BANK_4, MappingMode::Trigger),
            note_btn(57, param::DECK_B_HOT_BANK_1, MappingMode::Trigger),
            note_btn(58, param::DECK_B_HOT_BANK_2, MappingMode::Trigger),
            note_btn(59, param::DECK_B_HOT_BANK_3, MappingMode::Trigger),
            note_btn(60, param::DECK_B_HOT_BANK_4, MappingMode::Trigger),
            // Track Control Pads (Row 2): EQ Kills (mirrored on Deck B) + FX2 Hit / FX1 BLK Toggle
            note_btn(73, param::DECK_A_EQ_BASS_KILL, MappingMode::Toggle),
            note_btn(74, param::DECK_A_EQ_MID_KILL, MappingMode::Toggle),
            note_btn(75, param::DECK_A_EQ_TREBLE_KILL, MappingMode::Toggle),
            note_btn(76, param::MASTER_FX_HIT, MappingMode::Momentary),
            note_btn(89, param::MASTER_FX_INVERT_DARK, MappingMode::Toggle),
            note_btn(90, param::DECK_B_EQ_TREBLE_KILL, MappingMode::Toggle),
            note_btn(91, param::DECK_B_EQ_MID_KILL, MappingMode::Toggle),
            note_btn(92, param::DECK_B_EQ_BASS_KILL, MappingMode::Toggle),
            // Side buttons: Device (Force On-Air modifier), Mute (Blackout), Solo (Tap), Rec (Pulse)
            note_btn(105, param::MIDI_MODIFIER_FORCE, MappingMode::Momentary),
            note_btn(106, param::MASTER_BLACKOUT, MappingMode::Toggle),
            note_btn(107, param::MASTER_TAP_TEMPO, MappingMode::Trigger),
            note_btn(108, param::MASTER_BEAT_PULSE, MappingMode::Trigger),
            // 4 Arrows (CC buttons: 127 press / 0 release)
            cc_btn(104, param::BROWSER_SELECT_PREV, MappingMode::Trigger, None),
            cc_btn(105, param::BROWSER_SELECT_NEXT, MappingMode::Trigger, None),
            cc_btn(106, param::MIXER_BLEND_MODE, MappingMode::Cycle, Some(BLEND_MODE_COUNT)),
            cc_btn(107, param::MASTER_FX_INVERT, MappingMode::Momentary, None),
        ]
    }

    /// Curated list of Control Bus targets available under `+ Add MIDI Mapping` in MIDI Learn.
    pub fn midi_learnable_targets() -> &'static [(&'static str, MappingMode, Option<usize>)] {
        &[
            (param::DECK_A_LEVEL, MappingMode::Continuous, None),
            (param::DECK_B_LEVEL, MappingMode::Continuous, None),
            (param::MIXER_SOLO_A, MappingMode::Trigger, None),
            (param::MIXER_BOTH_FULL, MappingMode::Trigger, None),
            (param::MIXER_SOLO_B, MappingMode::Trigger, None),
            (param::MIXER_BLEND_MODE, MappingMode::Cycle, Some(BLEND_MODE_COUNT)),
            (param::MASTER_BLACKOUT, MappingMode::Toggle, None),
            (param::AUDIO_INPUT_GAIN, MappingMode::Continuous, None),
            (param::DECK_A_EQ_BASS, MappingMode::Continuous, None),
            (param::DECK_A_EQ_MID, MappingMode::Continuous, None),
            (param::DECK_A_EQ_TREBLE, MappingMode::Continuous, None),
            (param::DECK_B_EQ_BASS, MappingMode::Continuous, None),
            (param::DECK_B_EQ_MID, MappingMode::Continuous, None),
            (param::DECK_B_EQ_TREBLE, MappingMode::Continuous, None),
            (param::DECK_A_EQ_BASS_KILL, MappingMode::Toggle, None),
            (param::DECK_A_EQ_MID_KILL, MappingMode::Toggle, None),
            (param::DECK_A_EQ_TREBLE_KILL, MappingMode::Toggle, None),
            (param::DECK_B_EQ_BASS_KILL, MappingMode::Toggle, None),
            (param::DECK_B_EQ_MID_KILL, MappingMode::Toggle, None),
            (param::DECK_B_EQ_TREBLE_KILL, MappingMode::Toggle, None),
            (param::MASTER_FX_HUE, MappingMode::Continuous, None),
            (param::MASTER_FX_COLORIZE, MappingMode::Continuous, None),
            (param::MASTER_FX_VIBRANCE, MappingMode::Continuous, None),
            (param::MASTER_FX_INVERT, MappingMode::Momentary, None),
            (param::MASTER_FX_INVERT_DARK, MappingMode::Toggle, None),
            (param::MASTER_FX_TRAILS, MappingMode::Continuous, None),
            (param::MASTER_FX_RGB_PRISM, MappingMode::Continuous, None),
            (param::MASTER_FX_EDGE, MappingMode::Continuous, None),
            (param::MASTER_FX_HIT, MappingMode::Momentary, None),
            (param::MASTER_FX_HIT_LATCH, MappingMode::Toggle, None),
            (param::MASTER_FX1_ROUTE_A, MappingMode::Toggle, None),
            (param::MASTER_FX1_ROUTE_B, MappingMode::Toggle, None),
            (param::MASTER_FX1_ROUTE_MASTER, MappingMode::Toggle, None),
            (param::MASTER_FX2_ROUTE_A, MappingMode::Toggle, None),
            (param::MASTER_FX2_ROUTE_B, MappingMode::Toggle, None),
            (param::MASTER_FX2_ROUTE_MASTER, MappingMode::Toggle, None),
            (param::MASTER_BEAT_PULSE, MappingMode::Trigger, None),
            (param::MASTER_TAP_TEMPO, MappingMode::Trigger, None),
            (param::MASTER_BEAT_AUTO, MappingMode::Toggle, None),
            (param::MASTER_BEAT_STRENGTH, MappingMode::Continuous, None),
            (param::BROWSER_SELECT_PREV, MappingMode::Trigger, None),
            (param::BROWSER_SELECT_NEXT, MappingMode::Trigger, None),
            (param::BROWSER_LOAD_OFF_AIR, MappingMode::Trigger, None),
            (param::DECK_A_LOAD_SELECTED, MappingMode::Trigger, None),
            (param::DECK_B_LOAD_SELECTED, MappingMode::Trigger, None),
            (param::DECK_A_HOT_BANK_1, MappingMode::Trigger, None),
            (param::DECK_A_HOT_BANK_2, MappingMode::Trigger, None),
            (param::DECK_A_HOT_BANK_3, MappingMode::Trigger, None),
            (param::DECK_A_HOT_BANK_4, MappingMode::Trigger, None),
            (param::DECK_B_HOT_BANK_1, MappingMode::Trigger, None),
            (param::DECK_B_HOT_BANK_2, MappingMode::Trigger, None),
            (param::DECK_B_HOT_BANK_3, MappingMode::Trigger, None),
            (param::DECK_B_HOT_BANK_4, MappingMode::Trigger, None),
            (param::MIDI_MODIFIER_FORCE, MappingMode::Momentary, None),
        ]
    }

    /// Finds all MIDI mappings matching `(channel, kind, number)` (`channel` is 1-based `1..=16`).
    pub fn find_midi_matches(&self, channel: u8, kind: &str, number: u8) -> Vec<MidiMapping> {
        self.midi
            .iter()
            .filter(|m| {
                m.channel == channel
                    && m.kind.eq_ignore_ascii_case(kind)
                    && m.number == number
            })
            .cloned()
            .collect()
    }

    /// Updates `(device, channel, kind, number)` of MIDI binding `index` and returns any conflicting index.
    pub fn remap_midi(
        &mut self,
        index: usize,
        device: String,
        channel: u8,
        kind: String,
        number: u8,
    ) -> Option<usize> {
        let conflict = self.midi.iter().enumerate().find_map(|(i, m)| {
            if i != index
                && m.channel == channel
                && m.kind.eq_ignore_ascii_case(&kind)
                && m.number == number
            {
                Some(i)
            } else {
                None
            }
        });
        if let Some(slot) = self.midi.get_mut(index) {
            slot.device = device;
            slot.channel = channel;
            slot.kind = kind;
            slot.number = number;
        }
        conflict
    }

    /// Upgrades older Milestone 2/3 `mappings.json` files that still contain only the 2 generic
    /// placeholder MIDI bindings (`device == "*"`) to the verified Launch Control XL MK2 profile,
    /// without touching any user-edited MIDI mappings.
    pub fn upgrade_legacy_placeholder_midi(&mut self) -> bool {
        let is_legacy_placeholder = self.midi.is_empty()
            || (self.midi.len() <= 2 && self.midi.iter().all(|m| m.device == "*"));
        if is_legacy_placeholder {
            self.midi = Self::launch_control_xl_mk2_defaults();
            true
        } else {
            false
        }
    }

    /// Finds all keyboard mappings matching `(key_name, shift, ctrl, alt)`.
    pub fn find_keyboard_matches(
        &self,
        key_name: &str,
        shift: bool,
        ctrl: bool,
        alt: bool,
    ) -> Vec<KeyboardMapping> {
        let wanted_mods = normalize_modifiers(shift, ctrl, alt);
        self.keyboard
            .iter()
            .filter(|m| {
                m.key.eq_ignore_ascii_case(key_name)
                    && modifiers_equal(&m.modifiers, &wanted_mods)
            })
            .cloned()
            .collect()
    }

    /// Updates the key + modifiers of binding `index` and returns any conflicting binding index.
    pub fn remap_keyboard(
        &mut self,
        index: usize,
        new_key: String,
        new_modifiers: Vec<String>,
    ) -> Option<usize> {
        let conflict = self.keyboard.iter().enumerate().find_map(|(i, m)| {
            if i != index
                && m.key.eq_ignore_ascii_case(&new_key)
                && modifiers_equal(&m.modifiers, &new_modifiers)
            {
                Some(i)
            } else {
                None
            }
        });
        if let Some(slot) = self.keyboard.get_mut(index) {
            slot.key = new_key;
            slot.modifiers = new_modifiers;
        }
        conflict
    }

    /// Finds the current short key badge for a specific `(target, mode)` binding.
    pub fn hint_for_target(&self, target: &str, mode: MappingMode) -> String {
        self.keyboard
            .iter()
            .find(|m| m.target == target && m.mode == mode && !m.hard_cut && !m.force_on_air)
            .map(|m| m.short_key_badge())
            .unwrap_or_else(|| "—".to_string())
    }

    /// Finds the current short key badge for a directional `Nudge` binding (`positive = true` for up).
    pub fn hint_for_nudge(&self, target: &str, positive: bool) -> String {
        self.keyboard
            .iter()
            .find(|m| {
                m.target == target
                    && m.mode == MappingMode::Nudge
                    && m.step
                        .map(|s| if positive { s > 0.0 } else { s < 0.0 })
                        .unwrap_or(false)
            })
            .map(|m| m.short_key_badge())
            .unwrap_or_else(|| "—".to_string())
    }

    /// Appends any newly introduced default keyboard targets that do not yet exist in an older
    /// `mappings.json` file, preserving all of the user's personal remaps.
    pub fn merge_missing_default_targets(&mut self) -> usize {
        let defaults = Self::default();
        let mut added = 0usize;
        for def in defaults.keyboard {
            let exists = self.keyboard.iter().any(|existing| {
                existing.target == def.target
                    && existing.mode == def.mode
                    && existing.hard_cut == def.hard_cut
                    && existing.force_on_air == def.force_on_air
                    && existing.value == def.value
                    && existing.step == def.step
            });
            if !exists {
                self.keyboard.push(def);
                added += 1;
            }
        }
        added
    }

    /// One-time migration from `schema_version 1` (legacy crossfader) to `schema_version 2`
    /// (independent per-deck level faders). Preserves every custom keyboard remap and MIDI Learn
    /// binding, and returns a plain-language log of every change applied.
    fn migrate_v1_to_v2(&mut self) -> Vec<String> {
        // Legacy v1 target string — matched only during one-time v1 -> v2 file migration.
        const LEGACY_V1_XFADE_TARGET: &str = "mixer.crossfader";
        let mut notes = Vec::new();

        // 1. Migrate keyboard bindings in-place, preserving every custom key/modifier remap.
        let mut new_kb = Vec::with_capacity(self.keyboard.len());
        for mut kb in std::mem::take(&mut self.keyboard) {
            if kb.target == LEGACY_V1_XFADE_TARGET {
                match kb.mode {
                    MappingMode::Set => {
                        let v = kb.value.unwrap_or(0.5);
                        let new_target = if v <= 0.01 {
                            param::MIXER_SOLO_A
                        } else if v >= 0.99 {
                            param::MIXER_SOLO_B
                        } else {
                            param::MIXER_BOTH_FULL
                        };
                        let badge = kb.short_key_badge();
                        kb.target = new_target.to_string();
                        kb.mode = MappingMode::Trigger;
                        kb.value = Some(1.0);
                        kb.step = None;
                        notes.push(format!(
                            "Keyboard [{badge}]: migrated legacy Set({v:.1}) -> `{new_target}` (Trigger)"
                        ));
                        new_kb.push(kb);
                    }
                    MappingMode::Nudge => {
                        let badge = kb.short_key_badge();
                        notes.push(format!(
                            "Keyboard [{badge}]: removed retired legacy Nudge binding"
                        ));
                    }
                    other => {
                        let badge = kb.short_key_badge();
                        notes.push(format!(
                            "Keyboard [{badge}]: removed retired legacy binding ({other:?})"
                        ));
                    }
                }
            } else {
                new_kb.push(kb);
            }
        }
        self.keyboard = new_kb;

        // 2. Migrate MIDI bindings in-place: keep all user MIDI Learn entries intact!
        if self.upgrade_legacy_placeholder_midi() {
            notes.push(format!(
                "MIDI: upgraded legacy placeholder MIDI entries -> Launch Control XL MK2 defaults ({} bindings)",
                self.midi.len()
            ));
        } else {
            let mut migrated_xfade_dev: Option<(String, u8)> = None;
            for midi in &mut self.midi {
                if midi.target == LEGACY_V1_XFADE_TARGET {
                    let badge = midi.short_badge();
                    midi.target = param::DECK_A_LEVEL.to_string();
                    migrated_xfade_dev = Some((midi.device.clone(), midi.channel));
                    notes.push(format!(
                        "MIDI [{badge}]: migrated legacy target -> `deck_a.level`"
                    ));
                }
            }
            // If we migrated a Deck A level binding and no Deck B level binding exists yet,
            // assign Fader 5 (CC 81 on the same channel) only if that CC is not already taken.
            if let Some((dev, ch)) = migrated_xfade_dev {
                let has_b = self.midi.iter().any(|m| m.target == param::DECK_B_LEVEL);
                if !has_b {
                    let cc81_free = self.find_midi_matches(ch, "cc", 81).is_empty();
                    if cc81_free {
                        self.midi.push(MidiMapping {
                            device: dev,
                            channel: ch,
                            kind: "cc".to_string(),
                            number: 81,
                            target: param::DECK_B_LEVEL.to_string(),
                            mode: MappingMode::Continuous,
                            min: Some(0.0),
                            max: Some(1.0),
                            value: None,
                            steps: None,
                        });
                        notes.push(format!(
                            "MIDI [Ch{ch} CC 81]: added `deck_b.level` (Fader 5 was unused)"
                        ));
                    } else {
                        notes.push(format!(
                            "MIDI: skipped auto-adding `deck_b.level` on Ch{ch} CC 81 because CC 81 is already bound by your custom mapping"
                        ));
                    }
                }
            }
        }

        // 3. Append any missing v2 default keyboard bindings (R/F/U/J level nudges, etc.).
        let added = self.merge_missing_default_targets();
        if added > 0 {
            notes.push(format!(
                "Keyboard: appended {added} new default v2 binding(s) (Deck A R/F, Deck B U/J)"
            ));
        }

        self.schema_version = 2;
        notes
    }

    /// One-time migration from `schema_version 2` (Milestone 3 FX) to `schema_version 3`
    /// (Stage 6B symmetric rotary FX1/FX2 redesign). Preserves every custom keyboard remap
    /// and MIDI Learn binding, migrating retired Strobe/Freeze/Kaleidoscope/Zoom-Punch bindings
    /// cleanly and adding new LCXL MK2 knob defaults only on unused CCs.
    fn migrate_v2_to_v3(&mut self) -> Vec<String> {
        const LEGACY_STROBE: &str = "master.fx.strobe";
        const LEGACY_FREEZE: &str = "master.fx.freeze";
        const LEGACY_KALEID: &str = "master.fx.kaleidoscope";
        const LEGACY_ZOOM: &str = "master.fx.zoom_punch";
        let mut notes = Vec::new();

        // 1. Migrate keyboard bindings in-place while keeping every custom remap intact.
        let mut new_kb = Vec::with_capacity(self.keyboard.len());
        for mut kb in std::mem::take(&mut self.keyboard) {
            match kb.target.as_str() {
                LEGACY_STROBE => {
                    let badge = kb.short_key_badge();
                    kb.target = param::MASTER_FX_HIT.to_string();
                    notes.push(format!(
                        "Keyboard [{badge}]: migrated retired Strobe -> `master.fx.hit` (Glitch Slice Hit)"
                    ));
                    new_kb.push(kb);
                }
                LEGACY_FREEZE | LEGACY_KALEID | LEGACY_ZOOM => {
                    let badge = kb.short_key_badge();
                    notes.push(format!(
                        "Keyboard [{badge}]: removed retired `{}` binding",
                        kb.target
                    ));
                }
                _ => new_kb.push(kb),
            }
        }
        self.keyboard = new_kb;

        // 2. Migrate MIDI bindings in-place without clobbering any custom MIDI Learn entries.
        if self.upgrade_legacy_placeholder_midi() {
            notes.push(format!(
                "MIDI: upgraded legacy placeholder MIDI entries -> Launch Control XL MK2 v3 defaults ({} bindings)",
                self.midi.len()
            ));
        } else {
            let mut new_midi = Vec::with_capacity(self.midi.len() + 4);
            for mut m in std::mem::take(&mut self.midi) {
                match m.target.as_str() {
                    LEGACY_KALEID => {
                        let badge = m.short_badge();
                        m.target = param::MASTER_FX_COLORIZE.to_string();
                        notes.push(format!(
                            "MIDI [{badge}]: migrated retired Kaleidoscope -> `master.fx.colorize`"
                        ));
                        new_midi.push(m);
                    }
                    LEGACY_STROBE => {
                        let badge = m.short_badge();
                        m.target = param::MASTER_FX_HIT.to_string();
                        notes.push(format!(
                            "MIDI [{badge}]: migrated retired Strobe -> `master.fx.hit`"
                        ));
                        new_midi.push(m);
                    }
                    LEGACY_FREEZE => {
                        let badge = m.short_badge();
                        m.target = param::MASTER_FX_INVERT_DARK.to_string();
                        m.mode = MappingMode::Toggle;
                        notes.push(format!(
                            "MIDI [{badge}]: migrated retired Freeze -> `master.fx.invert_dark` (Toggle)"
                        ));
                        new_midi.push(m);
                    }
                    LEGACY_ZOOM => {
                        let badge = m.short_badge();
                        notes.push(format!(
                            "MIDI [{badge}]: removed retired `master.fx.zoom_punch` binding"
                        ));
                    }
                    _ => new_midi.push(m),
                }
            }
            self.midi = new_midi;

            // Add new LCXL MK2 v3 FX knobs on unused Ch 1 CCs (15, 29, 30, 31) only if free.
            let lcxl_dev = self
                .midi
                .iter()
                .find(|m| m.device.to_ascii_lowercase().contains("launch control"))
                .map(|m| (m.device.clone(), m.channel));
            if let Some((dev, ch)) = lcxl_dev {
                for (cc, target) in [
                    (15u8, param::MASTER_FX_VIBRANCE),
                    (29u8, param::MASTER_FX_TRAILS),
                    (30u8, param::MASTER_FX_RGB_PRISM),
                    (31u8, param::MASTER_FX_EDGE),
                ] {
                    let has_target = self.midi.iter().any(|m| m.target == target);
                    if !has_target {
                        let cc_free = self.find_midi_matches(ch, "cc", cc).is_empty();
                        if cc_free {
                            self.midi.push(MidiMapping {
                                device: dev.clone(),
                                channel: ch,
                                kind: "cc".to_string(),
                                number: cc,
                                target: target.to_string(),
                                mode: MappingMode::Continuous,
                                min: Some(0.0),
                                max: Some(1.0),
                                value: None,
                                steps: None,
                            });
                            notes.push(format!(
                                "MIDI [Ch{ch} CC {cc}]: added `{target}` (knob was unused)"
                            ));
                        } else {
                            notes.push(format!(
                                "MIDI: skipped auto-adding `{target}` on Ch{ch} CC {cc} because CC {cc} is already bound by your custom mapping"
                            ));
                        }
                    }
                }
            }
        }

        // 3. Append any missing v3 default keyboard bindings (without overwriting user remaps).
        let added = self.merge_missing_default_targets();
        if added > 0 {
            notes.push(format!(
                "Keyboard: appended {added} new default v3 binding(s)"
            ));
        }

        self.schema_version = CURRENT_SCHEMA_VERSION;
        notes
    }

    /// Loads `mappings.json` from `path`, or creates a default v3 file if it does not exist yet.
    /// When upgrading from `schema_version 1` or `2` -> `3`, ALWAYS writes a timestamped backup
    /// (`mappings.json.bak-<YYYYMMDD-HHMMSS>`) first; if backup fails, aborts without modifying `path`.
    pub fn load_or_create_default(path: &Path) -> Result<MappingsLoadResult, String> {
        if path.exists() {
            let text = fs::read_to_string(path)
                .map_err(|e| format!("Failed to read {}: {e}", path.display()))?;
            let mut cfg: Self = serde_json::from_str(&text)
                .map_err(|e| format!("Failed to parse {}: {e}", path.display()))?;

            match cfg.schema_version {
                1 | 2 => {
                    let from_ver = cfg.schema_version;
                    let backup_path = build_backup_path(path);
                    fs::copy(path, &backup_path).map_err(|e| {
                        format!(
                            "Aborted v{from_ver}->v{CURRENT_SCHEMA_VERSION} mappings migration because backup {} could not be written: {e}",
                            backup_path.display()
                        )
                    })?;
                    let mut migration_notes = Vec::new();
                    if from_ver == 1 {
                        migration_notes.extend(cfg.migrate_v1_to_v2());
                    }
                    migration_notes.extend(cfg.migrate_v2_to_v3());
                    cfg.save(path)?;
                    Ok(MappingsLoadResult {
                        config: cfg,
                        created_new: false,
                        backup_path: Some(backup_path),
                        migration_notes,
                    })
                }
                CURRENT_SCHEMA_VERSION => {
                    let mut changed = cfg.merge_missing_default_targets() > 0;
                    if cfg.upgrade_legacy_placeholder_midi() {
                        changed = true;
                    }
                    if changed {
                        cfg.save(path)?;
                    }
                    Ok(MappingsLoadResult {
                        config: cfg,
                        created_new: false,
                        backup_path: None,
                        migration_notes: Vec::new(),
                    })
                }
                other => Err(format!(
                    "Unsupported schema_version {other} in {} (expected 1, 2, or {CURRENT_SCHEMA_VERSION})",
                    path.display()
                )),
            }
        } else {
            let cfg = Self::default();
            cfg.save(path)?;
            Ok(MappingsLoadResult {
                config: cfg,
                created_new: true,
                backup_path: None,
                migration_notes: Vec::new(),
            })
        }
    }

    /// Saves this mapping configuration as pretty-printed JSON.
    pub fn save(&self, path: &Path) -> Result<(), String> {
        if let Some(parent) = path.parent() {
            if !parent.as_os_str().is_empty() {
                fs::create_dir_all(parent)
                    .map_err(|e| format!("Failed to create folder {}: {e}", parent.display()))?;
            }
        }
        let json = serde_json::to_string_pretty(self)
            .map_err(|e| format!("Failed to serialize mappings.json: {e}"))?;
        fs::write(path, json)
            .map_err(|e| format!("Failed to write {}: {e}", path.display()))?;
        Ok(())
    }
}

/// Outcome returned by `MappingsConfig::load_or_create_default()`, including any backup & v1->v2 notes.
#[derive(Debug, Clone)]
pub struct MappingsLoadResult {
    pub config: MappingsConfig,
    pub created_new: bool,
    pub backup_path: Option<PathBuf>,
    pub migration_notes: Vec<String>,
}

fn format_utc_timestamp_compact() -> String {
    let secs = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_secs();
    let days = (secs / 86_400) as i64;
    let rem = secs % 86_400;
    let hour = rem / 3600;
    let min = (rem % 3600) / 60;
    let sec = rem % 60;
    // Howard Hinnant civil-from-days algorithm (UTC YYYYMMDD).
    let z = days + 719_468;
    let era = if z >= 0 { z } else { z - 146_096 } / 146_097;
    let doe = (z - era * 146_097) as u64;
    let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146_096) / 365;
    let y = (yoe as i64) + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let day = doy - (153 * mp + 2) / 5 + 1;
    let month = if mp < 10 { mp + 3 } else { mp - 9 };
    let year = if month <= 2 { y + 1 } else { y };
    format!("{year:04}{month:02}{day:02}-{hour:02}{min:02}{sec:02}")
}

fn build_backup_path(path: &Path) -> PathBuf {
    let stamp = format_utc_timestamp_compact();
    let file_name = path
        .file_name()
        .and_then(|n| n.to_str())
        .unwrap_or("mappings.json");
    let mut candidate = path.with_file_name(format!("{file_name}.bak-{stamp}"));
    let mut suffix = 1u32;
    while candidate.exists() {
        candidate = path.with_file_name(format!("{file_name}.bak-{stamp}-{suffix}"));
        suffix += 1;
    }
    candidate
}

/// One queued one-shot action emitted onto the Control Bus (by a UI button, key, or MIDI pad).
#[derive(Debug, Clone, PartialEq)]
pub struct ControlTrigger {
    pub target: String,
    pub value: f32,
    pub hard_cut: bool,
    pub force_on_air: bool,
}

/// The central parameter store (`0.0..=1.0`) and action queue shared by UI, keyboard, and MIDI.
#[derive(Debug, Clone)]
pub struct ControlBus {
    params: BTreeMap<String, f32>,
    triggers: Vec<ControlTrigger>,
    pub mappings: MappingsConfig,
}

impl ControlBus {
    /// Creates a new `ControlBus` initialized with safe Milestone 2 default values.
    pub fn new(mappings: MappingsConfig) -> Self {
        let mut params = BTreeMap::new();
        // Start full Deck A (1.0) and Deck B off-air (0.0 = CUE).
        params.insert(param::DECK_A_LEVEL.to_string(), 1.0);
        params.insert(param::DECK_B_LEVEL.to_string(), 0.0);
        // Index 0 = Mix (default blend mode).
        params.insert(param::MIXER_BLEND_MODE.to_string(), 0.0);
        // Blackout OFF at startup.
        params.insert(param::MASTER_BLACKOUT.to_string(), 0.0);
        // Default preset transition: Smooth (1.5s) = 1.0 (0.0 = Hard Cut).
        params.insert(param::DECK_A_TRANSITION_SMOOTH.to_string(), 1.0);
        params.insert(param::DECK_B_TRANSITION_SMOOTH.to_string(), 1.0);
        // Milestone 3 (3A): Per-deck 3-band Visual EQ defaults (`0.5` = 1.0x unity, kills OFF).
        params.insert(param::DECK_A_EQ_BASS.to_string(), 0.5);
        params.insert(param::DECK_A_EQ_MID.to_string(), 0.5);
        params.insert(param::DECK_A_EQ_TREBLE.to_string(), 0.5);
        params.insert(param::DECK_A_EQ_BASS_KILL.to_string(), 0.0);
        params.insert(param::DECK_A_EQ_MID_KILL.to_string(), 0.0);
        params.insert(param::DECK_A_EQ_TREBLE_KILL.to_string(), 0.0);
        params.insert(param::DECK_B_EQ_BASS.to_string(), 0.5);
        params.insert(param::DECK_B_EQ_MID.to_string(), 0.5);
        params.insert(param::DECK_B_EQ_TREBLE.to_string(), 0.5);
        params.insert(param::DECK_B_EQ_BASS_KILL.to_string(), 0.0);
        params.insert(param::DECK_B_EQ_MID_KILL.to_string(), 0.0);
        params.insert(param::DECK_B_EQ_TREBLE_KILL.to_string(), 0.0);
        // Milestone 3 (3B): Beat Pulse strength (0.75 = punchy default) & Auto-Pulse OFF.
        params.insert(param::MASTER_BEAT_AUTO.to_string(), 0.0);
        params.insert(param::MASTER_BEAT_STRENGTH.to_string(), 0.75);
        // Stage 6B: Two Symmetric GPU Effect Racks (all active FX OFF at startup;
        // Vibrance = 0.5 neutral, Invert Black-Safe = ON, Hit Mode = HLD momentary;
        // both FX1 and FX2 routed to Master by default, independently toggleable for A/B/M).
        params.insert(param::MASTER_FX_HUE.to_string(), 0.0);
        params.insert(param::MASTER_FX_COLORIZE.to_string(), 0.0);
        params.insert(param::MASTER_FX_VIBRANCE.to_string(), 0.5);
        params.insert(param::MASTER_FX_INVERT.to_string(), 0.0);
        params.insert(param::MASTER_FX_INVERT_DARK.to_string(), 1.0);
        params.insert(param::MASTER_FX_TRAILS.to_string(), 0.0);
        params.insert(param::MASTER_FX_RGB_PRISM.to_string(), 0.0);
        params.insert(param::MASTER_FX_EDGE.to_string(), 0.0);
        params.insert(param::MASTER_FX_HIT.to_string(), 0.0);
        params.insert(param::MASTER_FX_HIT_LATCH.to_string(), 0.0);
        params.insert(param::MASTER_FX1_ROUTE_A.to_string(), 0.0);
        params.insert(param::MASTER_FX1_ROUTE_B.to_string(), 0.0);
        params.insert(param::MASTER_FX1_ROUTE_MASTER.to_string(), 1.0);
        params.insert(param::MASTER_FX2_ROUTE_A.to_string(), 0.0);
        params.insert(param::MASTER_FX2_ROUTE_B.to_string(), 0.0);
        params.insert(param::MASTER_FX2_ROUTE_MASTER.to_string(), 1.0);
        // Milestone 4 (4A): Audio Input Trim Gain (`0.5` = `0.0 dB` unity).
        params.insert(param::AUDIO_INPUT_GAIN.to_string(), 0.5);

        Self {
            params,
            triggers: Vec::new(),
            mappings,
        }
    }

    /// Reads a normalized parameter value (`0.0..=1.0`), returning `0.0` if unset.
    pub fn get(&self, target: &str) -> f32 {
        self.params.get(target).copied().unwrap_or(0.0)
    }

    /// Reads a boolean parameter (`>= 0.5` is `true`).
    pub fn get_bool(&self, target: &str) -> bool {
        self.get(target) >= 0.5
    }

    /// Sets a parameter value, clamped strictly to `0.0..=1.0`.
    pub fn set(&mut self, target: &str, value: f32) {
        let clamped = if value.is_nan() {
            0.0
        } else {
            value.clamp(0.0, 1.0)
        };
        self.params.insert(target.to_string(), clamped);
    }

    /// Flips a parameter between `0.0` and `1.0`.
    pub fn toggle(&mut self, target: &str) -> bool {
        let next = if self.get_bool(target) { 0.0 } else { 1.0 };
        self.set(target, next);
        next >= 0.5
    }

    /// Independent FX Unit routing toggle (`unit` = `1` or `2`, `slot` = `'A'`, `'B'`, or `'M'`).
    ///
    /// `A`, `B`, and `M` are independently toggleable so any combination (`A`, `B`, `M`, `A+B`,
    /// `A+M`, `B+M`, `A+B+M`, or `OFF`) can be engaged simultaneously.
    pub fn toggle_fx_route(&mut self, unit: u8, slot: char) {
        let (p_a, p_b, p_m) = if unit == 1 {
            (
                param::MASTER_FX1_ROUTE_A,
                param::MASTER_FX1_ROUTE_B,
                param::MASTER_FX1_ROUTE_MASTER,
            )
        } else {
            (
                param::MASTER_FX2_ROUTE_A,
                param::MASTER_FX2_ROUTE_B,
                param::MASTER_FX2_ROUTE_MASTER,
            )
        };
        match slot {
            'A' => {
                self.toggle(p_a);
            }
            'B' => {
                self.toggle(p_b);
            }
            'M' => {
                self.toggle(p_m);
            }
            _ => {}
        }
    }

    /// Adds a signed delta to a parameter, clamped to `0.0..=1.0`.
    pub fn nudge(&mut self, target: &str, step: f32) -> f32 {
        let next = (self.get(target) + step).clamp(0.0, 1.0);
        self.set(target, next);
        next
    }

    /// Advances a discrete parameter with `steps` states (`0..steps`) evenly across `0.0..=1.0`.
    pub fn cycle(&mut self, target: &str, steps: usize) -> usize {
        if steps <= 1 {
            self.set(target, 0.0);
            return 0;
        }
        let max_idx = (steps - 1) as f32;
        let current_idx = (self.get(target) * max_idx).round() as usize;
        let next_idx = (current_idx + 1) % steps;
        self.set(target, next_idx as f32 / max_idx);
        next_idx
    }

    /// Converts a discrete parameter in `0.0..=1.0` back into an integer index `0..steps`.
    pub fn get_discrete_index(&self, target: &str, steps: usize) -> usize {
        if steps <= 1 {
            return 0;
        }
        let max_idx = (steps - 1) as f32;
        ((self.get(target) * max_idx).round() as usize).min(steps - 1)
    }

    /// Queues a one-shot action trigger (for example a preset load button or key press).
    pub fn trigger(&mut self, target: &str, hard_cut: bool, force_on_air: bool) {
        self.triggers.push(ControlTrigger {
            target: target.to_string(),
            value: 1.0,
            hard_cut,
            force_on_air,
        });
    }

    /// Drains all queued triggers for the current frame so the engine can execute them once.
    pub fn drain_triggers(&mut self) -> Vec<ControlTrigger> {
        std::mem::take(&mut self.triggers)
    }

    /// Applies one `KeyboardMapping` event (`pressed = true` on key down, `false` on key up).
    pub fn apply_keyboard_mapping(&mut self, mapping: &KeyboardMapping, pressed: bool) {
        match mapping.mode {
            MappingMode::Trigger => {
                if pressed {
                    self.triggers.push(ControlTrigger {
                        target: mapping.target.clone(),
                        value: mapping.value.unwrap_or(1.0).clamp(0.0, 1.0),
                        hard_cut: mapping.hard_cut,
                        force_on_air: mapping.force_on_air,
                    });
                }
            }
            MappingMode::Toggle => {
                if pressed {
                    self.toggle(&mapping.target);
                }
            }
            MappingMode::Momentary => {
                if pressed {
                    self.set(&mapping.target, mapping.value.unwrap_or(1.0));
                } else {
                    self.set(&mapping.target, 0.0);
                }
            }
            MappingMode::Set => {
                if pressed {
                    self.set(&mapping.target, mapping.value.unwrap_or(0.0));
                }
            }
            MappingMode::Nudge => {
                if pressed {
                    self.nudge(&mapping.target, mapping.step.unwrap_or(0.05));
                }
            }
            MappingMode::Cycle => {
                if pressed {
                    self.cycle(&mapping.target, mapping.steps.unwrap_or(2));
                }
            }
            MappingMode::Continuous => {
                if pressed {
                    self.set(&mapping.target, mapping.value.unwrap_or(0.0));
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn bus_clamps_and_updates_modes_cleanly() {
        let mut bus = ControlBus::new(MappingsConfig::default());

        // Default levels start at Deck A = 1.0 (ON-AIR), Deck B = 0.0 (CUE).
        assert_eq!(bus.get(param::DECK_A_LEVEL), 1.0);
        assert_eq!(bus.get(param::DECK_B_LEVEL), 0.0);
        assert!(bus.get_bool(param::DECK_A_TRANSITION_SMOOTH));

        // Set clamps out-of-range inputs safely.
        bus.set(param::DECK_B_LEVEL, 1.8);
        assert_eq!(bus.get(param::DECK_B_LEVEL), 1.0);
        bus.set(param::DECK_B_LEVEL, -0.4);
        assert_eq!(bus.get(param::DECK_B_LEVEL), 0.0);

        // Nudge moves in 0.05 increments and clamps cleanly.
        bus.nudge(param::DECK_B_LEVEL, 0.05);
        assert!((bus.get(param::DECK_B_LEVEL) - 0.05).abs() < 1e-6);
        bus.nudge(param::DECK_B_LEVEL, -0.20);
        assert_eq!(bus.get(param::DECK_B_LEVEL), 0.0);

        // Toggle flips blackout on and off.
        assert!(!bus.get_bool(param::MASTER_BLACKOUT));
        assert!(bus.toggle(param::MASTER_BLACKOUT));
        assert!(bus.get_bool(param::MASTER_BLACKOUT));
        assert!(!bus.toggle(param::MASTER_BLACKOUT));

        // Cycle wraps smoothly across 5 blend modes (0..4 -> 0).
        for expected in [1, 2, 3, 4, 0] {
            assert_eq!(bus.cycle(param::MIXER_BLEND_MODE, BLEND_MODE_COUNT), expected);
            assert_eq!(
                bus.get_discrete_index(param::MIXER_BLEND_MODE, BLEND_MODE_COUNT),
                expected
            );
        }

        // Momentary sets on press and clears on release.
        let momentary = KeyboardMapping {
            key: "Z".to_string(),
            modifiers: vec![],
            target: "test.momentary".to_string(),
            mode: MappingMode::Momentary,
            value: Some(0.8),
            step: None,
            steps: None,
            hard_cut: false,
            force_on_air: false,
        };
        bus.apply_keyboard_mapping(&momentary, true);
        assert!((bus.get("test.momentary") - 0.8).abs() < 1e-6);
        bus.apply_keyboard_mapping(&momentary, false);
        assert_eq!(bus.get("test.momentary"), 0.0);

        // Trigger queues and drains cleanly.
        bus.trigger(param::DECK_A_NEXT_PRESET, true, false);
        let drained = bus.drain_triggers();
        assert_eq!(drained.len(), 1);
        assert_eq!(drained[0].target, param::DECK_A_NEXT_PRESET);
        assert!(drained[0].hard_cut);
        assert!(bus.drain_triggers().is_empty());
    }

    #[test]
    fn mappings_json_round_trips() {
        let cfg = MappingsConfig::default();
        let json = serde_json::to_string_pretty(&cfg).expect("serialize default mappings");
        let parsed: MappingsConfig =
            serde_json::from_str(&json).expect("deserialize default mappings");
        assert_eq!(cfg, parsed);
        assert_eq!(parsed.schema_version, CURRENT_SCHEMA_VERSION);
        assert!(!parsed.keyboard.is_empty());
        assert!(!parsed.midi.is_empty());
    }

    #[test]
    fn keyboard_matching_and_remapping_work_cleanly() {
        let mut cfg = MappingsConfig::default();

        // Default `M` cycles blend mode, and `Shift+M` does not match plain `M`.
        let hits = cfg.find_keyboard_matches("M", false, false, false);
        assert_eq!(hits.len(), 1);
        assert_eq!(hits[0].target, param::MIXER_BLEND_MODE);
        assert!(cfg.find_keyboard_matches("M", true, false, false).is_empty());

        // Default `Ctrl+A` sets `force_on_air = true`, `Shift+A` sets `hard_cut = true`.
        let ctrl_a = cfg.find_keyboard_matches("A", false, true, false);
        assert_eq!(ctrl_a.len(), 1);
        assert!(ctrl_a[0].force_on_air);
        assert!(!ctrl_a[0].hard_cut);

        let shift_a = cfg.find_keyboard_matches("A", true, false, false);
        assert_eq!(shift_a.len(), 1);
        assert!(shift_a[0].hard_cut);
        assert!(!shift_a[0].force_on_air);

        // Remap Blend Mode (`M`) -> `N` and verify dynamic UI hint updates.
        let blend_idx = cfg
            .keyboard
            .iter()
            .position(|m| m.target == param::MIXER_BLEND_MODE)
            .expect("blend binding present");
        let conflict = cfg.remap_keyboard(blend_idx, "N".to_string(), vec![]);
        assert!(conflict.is_none());
        assert_eq!(
            cfg.hint_for_target(param::MIXER_BLEND_MODE, MappingMode::Cycle),
            "N"
        );
        assert!(cfg.find_keyboard_matches("M", false, false, false).is_empty());
        assert_eq!(cfg.find_keyboard_matches("N", false, false, false).len(), 1);
    }

    #[test]
    fn merge_missing_defaults_adds_milestone_3_eq_keys_without_clobbering_remaps() {
        // Simulate an older Milestone 2 mappings.json containing only Blend Mode remapped to `N`.
        let mut old_cfg = MappingsConfig {
            schema_version: 1,
            keyboard: vec![KeyboardMapping {
                key: "N".to_string(),
                modifiers: vec![],
                target: param::MIXER_BLEND_MODE.to_string(),
                mode: MappingMode::Cycle,
                value: None,
                step: None,
                steps: Some(BLEND_MODE_COUNT),
                hard_cut: false,
                force_on_air: false,
            }],
            midi: vec![],
        };

        let added = old_cfg.merge_missing_default_targets();
        assert!(added >= 6, "Expected new default targets including Q/W/E/I/O/P");
        // User's custom `N` remap for Blend Mode must remain untouched!
        assert_eq!(
            old_cfg.hint_for_target(param::MIXER_BLEND_MODE, MappingMode::Cycle),
            "N"
        );
        // New Milestone 3A Visual EQ kills must be present!
        assert_eq!(
            old_cfg.hint_for_target(param::DECK_A_EQ_BASS_KILL, MappingMode::Toggle),
            "Q"
        );
        assert_eq!(
            old_cfg.hint_for_target(param::DECK_B_EQ_TREBLE_KILL, MappingMode::Toggle),
            "P"
        );
    }

    #[test]
    fn independent_fx_routing_allows_simultaneous_a_b_and_master() {
        let mut bus = ControlBus::new(MappingsConfig::default());
        // Default: both FX units routed to Master only.
        assert!(bus.get_bool(param::MASTER_FX1_ROUTE_MASTER));
        assert!(!bus.get_bool(param::MASTER_FX1_ROUTE_A));
        assert!(!bus.get_bool(param::MASTER_FX1_ROUTE_B));

        // Clicking A engages A while keeping Master ON (simultaneous A + M).
        bus.toggle_fx_route(1, 'A');
        assert!(bus.get_bool(param::MASTER_FX1_ROUTE_A));
        assert!(!bus.get_bool(param::MASTER_FX1_ROUTE_B));
        assert!(bus.get_bool(param::MASTER_FX1_ROUTE_MASTER));

        // Clicking B engages B too (simultaneous A + B + M).
        bus.toggle_fx_route(1, 'B');
        assert!(bus.get_bool(param::MASTER_FX1_ROUTE_A));
        assert!(bus.get_bool(param::MASTER_FX1_ROUTE_B));
        assert!(bus.get_bool(param::MASTER_FX1_ROUTE_MASTER));

        // Clicking M turns off only Master while keeping A + B active.
        bus.toggle_fx_route(1, 'M');
        assert!(bus.get_bool(param::MASTER_FX1_ROUTE_A));
        assert!(bus.get_bool(param::MASTER_FX1_ROUTE_B));
        assert!(!bus.get_bool(param::MASTER_FX1_ROUTE_MASTER));

        // Turning off A and B bypasses FX1 cleanly (all OFF / dry).
        bus.toggle_fx_route(1, 'A');
        bus.toggle_fx_route(1, 'B');
        assert!(!bus.get_bool(param::MASTER_FX1_ROUTE_A));
        assert!(!bus.get_bool(param::MASTER_FX1_ROUTE_B));
        assert!(!bus.get_bool(param::MASTER_FX1_ROUTE_MASTER));
    }

    #[test]
    fn launch_control_xl_defaults_match_verified_hardware_and_detect_conflicts() {
        let mut cfg = MappingsConfig::default();
        assert_eq!(cfg.midi.len(), 40);

        // Verify symmetric Launch Control XL MK2 faders on Ch 1:
        // Fader 4 (CC 80) = Deck A Level, Fader 5 (CC 81) = Deck B Level, Deck B EQ mirrored (CC 82/83/84).
        let level_a = cfg.find_midi_matches(1, "cc", 80);
        assert_eq!(level_a.len(), 1);
        assert_eq!(level_a[0].target, param::DECK_A_LEVEL);
        assert_eq!(level_a[0].mode, MappingMode::Continuous);

        let level_b = cfg.find_midi_matches(1, "cc", 81);
        assert_eq!(level_b.len(), 1);
        assert_eq!(level_b[0].target, param::DECK_B_LEVEL);
        assert_eq!(level_b[0].mode, MappingMode::Continuous);

        let deck_b_treble = cfg.find_midi_matches(1, "cc", 82);
        assert_eq!(deck_b_treble[0].target, param::DECK_B_EQ_TREBLE);

        // Stage 6B FX1 knobs (CC 13-15) & FX2 knobs (CC 29-31) + Pad 4 (HIT) & Pad 5 (BLK)
        assert_eq!(cfg.find_midi_matches(1, "cc", 13)[0].target, param::MASTER_FX_HUE);
        assert_eq!(cfg.find_midi_matches(1, "cc", 14)[0].target, param::MASTER_FX_COLORIZE);
        assert_eq!(cfg.find_midi_matches(1, "cc", 15)[0].target, param::MASTER_FX_VIBRANCE);
        assert_eq!(cfg.find_midi_matches(1, "cc", 29)[0].target, param::MASTER_FX_TRAILS);
        assert_eq!(cfg.find_midi_matches(1, "cc", 30)[0].target, param::MASTER_FX_RGB_PRISM);
        assert_eq!(cfg.find_midi_matches(1, "cc", 31)[0].target, param::MASTER_FX_EDGE);
        assert_eq!(cfg.find_midi_matches(1, "note", 76)[0].target, param::MASTER_FX_HIT);
        assert_eq!(cfg.find_midi_matches(1, "note", 89)[0].target, param::MASTER_FX_INVERT_DARK);

        let force_mod = cfg.find_midi_matches(1, "note", 105);
        assert_eq!(force_mod[0].target, param::MIDI_MODIFIER_FORCE);
        assert_eq!(force_mod[0].mode, MappingMode::Momentary);

        let blend_arrow = cfg.find_midi_matches(1, "cc", 106);
        assert_eq!(blend_arrow[0].target, param::MIXER_BLEND_MODE);
        assert_eq!(blend_arrow[0].mode, MappingMode::Cycle);
        assert_eq!(blend_arrow[0].steps, Some(BLEND_MODE_COUNT));

        // Knob Row 2 cols 4-8 (CC 32-36) remain spare for future MIDI Learn.
        for cc in 32..=36 {
            assert!(cfg.find_midi_matches(1, "cc", cc).is_empty());
        }

        // Remapping a row onto an existing (channel, kind, number) reports the conflict index.
        let conflict = cfg.remap_midi(0, "Launch Control XL".to_string(), 1, "cc".to_string(), 80);
        assert!(conflict.is_some());

        // Legacy 2-entry placeholder config upgrades automatically, while custom bindings stay untouched.
        let mut legacy = MappingsConfig {
            schema_version: CURRENT_SCHEMA_VERSION,
            keyboard: vec![],
            midi: vec![MidiMapping {
                device: "*".to_string(),
                channel: 1,
                kind: "cc".to_string(),
                number: 1,
                target: param::DECK_A_LEVEL.to_string(),
                mode: MappingMode::Continuous,
                min: Some(0.0),
                max: Some(1.0),
                value: None,
                steps: None,
            }],
        };
        assert!(legacy.upgrade_legacy_placeholder_midi());
        assert_eq!(legacy.midi.len(), 40);
        assert!(!legacy.upgrade_legacy_placeholder_midi());
    }

    fn temp_test_dir(tag: &str) -> PathBuf {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap_or_default()
            .as_nanos();
        let dir = std::env::temp_dir().join(format!("milkdrop_vj_mig_{tag}_{nanos}"));
        fs::create_dir_all(&dir).expect("create temp test dir");
        dir
    }

    #[test]
    fn migration_v1_to_v2_unmodified_default_creates_backup_and_runs_once() {
        let dir = temp_test_dir("default");
        let path = dir.join("mappings.json");
        let raw_v1 = r#"{
  "schema_version": 1,
  "keyboard": [
    { "key": "BracketLeft", "modifiers": [], "target": "mixer.crossfader", "mode": "set", "value": 0.0 },
    { "key": "Backslash", "modifiers": [], "target": "mixer.crossfader", "mode": "set", "value": 0.5 },
    { "key": "BracketRight", "modifiers": [], "target": "mixer.crossfader", "mode": "set", "value": 1.0 },
    { "key": "ArrowLeft", "modifiers": [], "target": "mixer.crossfader", "mode": "nudge", "step": -0.05 },
    { "key": "ArrowRight", "modifiers": [], "target": "mixer.crossfader", "mode": "nudge", "step": 0.05 },
    { "key": "M", "modifiers": [], "target": "mixer.blend_mode", "mode": "cycle", "steps": 5 }
  ],
  "midi": [
    { "device": "Launch Control XL", "channel": 1, "kind": "cc", "number": 80, "target": "mixer.crossfader", "mode": "continuous", "min": 0.0, "max": 1.0 },
    { "device": "Launch Control XL", "channel": 1, "kind": "note", "number": 106, "target": "master.blackout", "mode": "toggle", "value": 1.0 }
  ]
}"#;
        fs::write(&path, raw_v1).expect("write v1 fixture");

        let res = MappingsConfig::load_or_create_default(&path).expect("migrate v1");
        assert!(!res.created_new);
        assert_eq!(res.config.schema_version, CURRENT_SCHEMA_VERSION);
        let bak = res.backup_path.expect("backup file created");
        assert!(bak.exists(), "backup file must exist on disk");
        assert_eq!(fs::read_to_string(&bak).unwrap(), raw_v1);
        assert!(!res.migration_notes.is_empty());

        // Keyboard migrated cleanly: [, \, ] -> Solo A / Both / Solo B; ArrowLeft/Right removed; R/F/U/J added.
        assert_eq!(res.config.hint_for_target(param::MIXER_SOLO_A, MappingMode::Trigger), "[");
        assert_eq!(res.config.hint_for_target(param::MIXER_BOTH_FULL, MappingMode::Trigger), "\\");
        assert_eq!(res.config.hint_for_target(param::MIXER_SOLO_B, MappingMode::Trigger), "]");
        assert_eq!(res.config.hint_for_nudge(param::DECK_A_LEVEL, true), "R");
        assert_eq!(res.config.hint_for_nudge(param::DECK_A_LEVEL, false), "F");
        assert_eq!(res.config.hint_for_nudge(param::DECK_B_LEVEL, true), "U");
        assert_eq!(res.config.hint_for_nudge(param::DECK_B_LEVEL, false), "J");
        assert!(res.config.find_keyboard_matches("ArrowLeft", false, false, false).is_empty());
        assert!(res.config.find_keyboard_matches("ArrowRight", false, false, false).is_empty());

        // MIDI migrated CC 80 -> deck_a.level and added CC 81 -> deck_b.level.
        assert_eq!(res.config.find_midi_matches(1, "cc", 80)[0].target, param::DECK_A_LEVEL);
        assert_eq!(res.config.find_midi_matches(1, "cc", 81)[0].target, param::DECK_B_LEVEL);

        // Second load must NOT re-migrate or create a second backup.
        let res2 = MappingsConfig::load_or_create_default(&path).expect("reload v2");
        assert!(res2.backup_path.is_none());
        assert!(res2.migration_notes.is_empty());

        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn migration_v1_to_v2_preserves_custom_keyboard_remaps_including_center_to_z() {
        let dir = temp_test_dir("custom_kb");
        let path = dir.join("mappings.json");
        let raw_v1 = r#"{
  "schema_version": 1,
  "keyboard": [
    { "key": "BracketLeft", "modifiers": [], "target": "mixer.crossfader", "mode": "set", "value": 0.0 },
    { "key": "Z", "modifiers": [], "target": "mixer.crossfader", "mode": "set", "value": 0.5 },
    { "key": "BracketRight", "modifiers": [], "target": "mixer.crossfader", "mode": "set", "value": 1.0 },
    { "key": "N", "modifiers": [], "target": "mixer.blend_mode", "mode": "cycle", "steps": 5 }
  ],
  "midi": []
}"#;
        fs::write(&path, raw_v1).expect("write custom kb fixture");

        let res = MappingsConfig::load_or_create_default(&path).expect("migrate custom kb");
        assert!(res.backup_path.expect("backup created").exists());
        // Custom Center -> Z remap MUST survive as `mixer.both_full`!
        assert_eq!(res.config.hint_for_target(param::MIXER_BOTH_FULL, MappingMode::Trigger), "Z");
        // Custom Blend Mode -> N remap MUST survive!
        assert_eq!(res.config.hint_for_target(param::MIXER_BLEND_MODE, MappingMode::Cycle), "N");

        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn migration_v1_to_v2_preserves_user_midi_learn_bindings() {
        let dir = temp_test_dir("custom_midi");
        let path = dir.join("mappings.json");
        let raw_v1 = r#"{
  "schema_version": 1,
  "keyboard": [
    { "key": "M", "modifiers": [], "target": "mixer.blend_mode", "mode": "cycle", "steps": 5 }
  ],
  "midi": [
    { "device": "Launch Control XL", "channel": 1, "kind": "cc", "number": 49, "target": "deck_a.eq.bass", "mode": "continuous", "min": 0.0, "max": 1.0 },
    { "device": "Launch Control XL", "channel": 1, "kind": "cc", "number": 80, "target": "mixer.crossfader", "mode": "continuous", "min": 0.0, "max": 1.0 },
    { "device": "Launch Control XL", "channel": 1, "kind": "cc", "number": 81, "target": "master.fx.hue", "mode": "continuous", "min": 0.0, "max": 1.0 },
    { "device": "Launch Control XL", "channel": 1, "kind": "note", "number": 107, "target": "master.fx.strobe", "mode": "momentary", "value": 1.0 }
  ]
}"#;
        fs::write(&path, raw_v1).expect("write custom midi fixture");

        let res = MappingsConfig::load_or_create_default(&path).expect("migrate custom midi");
        assert!(res.backup_path.expect("backup created").exists());
        // CC 80 migrated to deck_a.level.
        assert_eq!(res.config.find_midi_matches(1, "cc", 80)[0].target, param::DECK_A_LEVEL);
        // Custom MIDI Learn bindings (CC 49, CC 81) survive untouched; retired Strobe on Note 107 migrates to FX2 Hit!
        assert_eq!(res.config.find_midi_matches(1, "cc", 49)[0].target, param::DECK_A_EQ_BASS);
        assert_eq!(res.config.find_midi_matches(1, "cc", 81)[0].target, param::MASTER_FX_HUE);
        assert_eq!(res.config.find_midi_matches(1, "note", 107)[0].target, param::MASTER_FX_HIT);

        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn migration_v2_to_v3_creates_backup_migrates_retired_fx_and_protects_custom_midi() {
        let dir = temp_test_dir("v2_to_v3");
        let path = dir.join("mappings.json");
        let raw_v2 = r#"{
  "schema_version": 2,
  "keyboard": [
    { "key": "G", "modifiers": [], "target": "master.fx.strobe", "mode": "momentary", "value": 1.0 },
    { "key": "X", "modifiers": [], "target": "master.fx.invert", "mode": "momentary", "value": 1.0 },
    { "key": "C", "modifiers": [], "target": "master.fx.kaleidoscope", "mode": "momentary", "value": 0.67 },
    { "key": "V", "modifiers": [], "target": "master.fx.freeze", "mode": "momentary", "value": 1.0 }
  ],
  "midi": [
    { "device": "Launch Control XL", "channel": 1, "kind": "cc", "number": 13, "target": "master.fx.hue", "mode": "continuous", "min": 0.0, "max": 1.0 },
    { "device": "Launch Control XL", "channel": 1, "kind": "cc", "number": 14, "target": "master.fx.kaleidoscope", "mode": "continuous", "min": 0.0, "max": 1.0 },
    { "device": "Launch Control XL", "channel": 1, "kind": "cc", "number": 15, "target": "audio.input_gain", "mode": "continuous", "min": 0.0, "max": 1.0 },
    { "device": "Launch Control XL", "channel": 1, "kind": "note", "number": 76, "target": "master.fx.strobe", "mode": "momentary", "value": 1.0 },
    { "device": "Launch Control XL", "channel": 1, "kind": "note", "number": 89, "target": "master.fx.freeze", "mode": "momentary", "value": 1.0 }
  ]
}"#;
        fs::write(&path, raw_v2).expect("write v2 fixture");

        let res = MappingsConfig::load_or_create_default(&path).expect("migrate v2 -> v3");
        assert_eq!(res.config.schema_version, CURRENT_SCHEMA_VERSION);
        let bak = res.backup_path.expect("backup must be created");
        assert!(bak.exists());
        assert_eq!(fs::read_to_string(&bak).unwrap(), raw_v2);

        // Custom keyboard remap G (was Strobe) -> FX2 Hit; C/V removed; X kept.
        assert_eq!(res.config.hint_for_target(param::MASTER_FX_HIT, MappingMode::Momentary), "G");
        assert_eq!(res.config.hint_for_target(param::MASTER_FX_INVERT, MappingMode::Momentary), "X");
        assert!(res.config.find_keyboard_matches("C", false, false, false).is_empty());
        assert!(res.config.find_keyboard_matches("V", false, false, false).is_empty());

        // MIDI: CC 14 -> Colorize, Note 76 -> Hit, Note 89 -> Invert Dark Toggle.
        assert_eq!(res.config.find_midi_matches(1, "cc", 14)[0].target, param::MASTER_FX_COLORIZE);
        assert_eq!(res.config.find_midi_matches(1, "note", 76)[0].target, param::MASTER_FX_HIT);
        assert_eq!(res.config.find_midi_matches(1, "note", 89)[0].target, param::MASTER_FX_INVERT_DARK);
        assert_eq!(res.config.find_midi_matches(1, "note", 89)[0].mode, MappingMode::Toggle);

        // Custom user MIDI Learn on CC 15 (audio.input_gain) MUST NOT be overwritten by Vibrance!
        assert_eq!(res.config.find_midi_matches(1, "cc", 15)[0].target, param::AUDIO_INPUT_GAIN);
        // Free Row 2 CCs (29, 30, 31) ARE populated cleanly with Trails, RGB Prism, Blacklight Edge!
        assert_eq!(res.config.find_midi_matches(1, "cc", 29)[0].target, param::MASTER_FX_TRAILS);
        assert_eq!(res.config.find_midi_matches(1, "cc", 30)[0].target, param::MASTER_FX_RGB_PRISM);
        assert_eq!(res.config.find_midi_matches(1, "cc", 31)[0].target, param::MASTER_FX_EDGE);

        // Second load must NOT re-migrate or create a second backup.
        let res2 = MappingsConfig::load_or_create_default(&path).expect("reload v3");
        assert!(res2.backup_path.is_none());
        assert!(res2.migration_notes.is_empty());

        let _ = fs::remove_dir_all(&dir);
    }
}
