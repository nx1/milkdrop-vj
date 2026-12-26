//! Session Restore (`session.json`, gitignored) — Stage `4D`.
//!
//! Saves and restores the user's last working setup cleanly between launches:
//! - Deck A and Deck B loaded preset paths (verified on disk before loading)
//! - GPU mixer Blend Mode (`0..5`)
//! - Deck render resolution (`1280x720` or `1920x1080`)
//! - Audio source (`Live WASAPI` vs `Test Audio`) and selected Windows audio endpoint ID
//!
//! **Hard Live Safety Rule (always enforced on launch):**
//! - All active GPU effects (`Hue`, `Colorize`, `Vibrance`, `Invert`, `Trails`, `RGB Prism`,
//!   `Blacklight Edge`, `Glitch Slice Hit`) start **OFF / neutral** on every launch
//!   (`Invert Black-Safe` defaults to ON, `Hit` defaults to `HLD` momentary).
//! - Emergency **Blackout** starts **OFF** on every launch.
//! - Deck levels start at their safe default (`Deck A 100% / Deck B 0%`).

use std::fs;
use std::path::Path;

use serde::{Deserialize, Serialize};

use crate::control::{param, ControlBus, BLEND_MODE_COUNT};

/// Current JSON schema version for `session.json`.
pub const SESSION_SCHEMA_VERSION: u32 = 1;

/// Persisted session snapshot written atomically to local `session.json`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct SessionState {
    pub schema_version: u32,
    /// Relative path under `presets/` for Deck A (`None` if a hidden test file was loaded).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub deck_a_rel_path: Option<String>,
    /// Relative path under `presets/` for Deck B.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub deck_b_rel_path: Option<String>,
    /// Mixer blend mode index (`0 = Mix`, `1 = Additive`, `2 = Multiply`, `3 = Difference`, `4 = Luma Key`).
    #[serde(default)]
    pub blend_mode: u8,
    /// Deck render width (`1280` or `1920`).
    #[serde(default = "default_deck_width")]
    pub deck_width: u32,
    /// Deck render height (`720` or `1080`).
    #[serde(default = "default_deck_height")]
    pub deck_height: u32,
    /// `true` = Live WASAPI capture; `false` = Synthetic Test Audio.
    #[serde(default = "default_audio_is_live")]
    pub audio_is_live: bool,
    /// Specific Windows WASAPI endpoint ID (`None` = System Default Output Loopback).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub audio_device_id: Option<String>,
    /// Human-readable device name stored for clear fallback notices if unplugged.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub audio_device_name: Option<String>,
}

fn default_deck_width() -> u32 {
    1280
}

fn default_deck_height() -> u32 {
    720
}

fn default_audio_is_live() -> bool {
    true
}

impl Default for SessionState {
    fn default() -> Self {
        Self {
            schema_version: SESSION_SCHEMA_VERSION,
            deck_a_rel_path: None,
            deck_b_rel_path: None,
            blend_mode: 0,
            deck_width: 1280,
            deck_height: 720,
            audio_is_live: true,
            audio_device_id: None,
            audio_device_name: None,
        }
    }
}

impl SessionState {
    /// Loads `session.json` if it exists, parses cleanly, and matches `SESSION_SCHEMA_VERSION`.
    /// Missing or corrupt files return `None` so startup can never be blocked.
    pub fn load_optional(path: &Path) -> Option<Self> {
        let text = fs::read_to_string(path).ok()?;
        let parsed: Self = serde_json::from_str(&text).ok()?;
        if parsed.schema_version != SESSION_SCHEMA_VERSION {
            return None;
        }
        Some(parsed)
    }

    /// Writes `session.json` atomically via a temporary file so interrupted writes never corrupt it.
    pub fn save_atomic(&self, path: &Path) -> Result<(), String> {
        if let Some(parent) = path.parent() {
            if !parent.as_os_str().is_empty() {
                fs::create_dir_all(parent)
                    .map_err(|e| format!("Failed to create folder {}: {e}", parent.display()))?;
            }
        }
        let json = serde_json::to_string_pretty(self)
            .map_err(|e| format!("Failed to serialize session.json: {e}"))?;
        let tmp_path = path.with_extension("json.tmp");
        fs::write(&tmp_path, &json)
            .map_err(|e| format!("Failed to write {}: {e}", tmp_path.display()))?;
        if let Err(rename_err) = fs::rename(&tmp_path, path) {
            fs::write(path, &json).map_err(|e| {
                format!(
                    "Failed to save {} (rename: {rename_err}; direct write: {e})",
                    path.display()
                )
            })?;
            let _ = fs::remove_file(&tmp_path);
        }
        Ok(())
    }

    /// Returns a validated deck resolution (`1280x720` or `1920x1080`), defaulting to `1280x720`.
    pub fn validated_deck_size(&self) -> (u32, u32) {
        match (self.deck_width, self.deck_height) {
            (1920, 1080) => (1920, 1080),
            _ => (1280, 720),
        }
    }

    /// Returns a blend mode index guaranteed to lie within `0..BLEND_MODE_COUNT`.
    pub fn clamped_blend_mode(&self) -> usize {
        (self.blend_mode as usize).min(BLEND_MODE_COUNT - 1)
    }
}

/// Applies restored mixer parameters (Blend Mode only) while explicitly forcing all GPU FX
/// and Emergency Blackout **OFF** on every startup.
pub fn apply_session_to_bus_safely(bus: &mut ControlBus, session: Option<&SessionState>) {
    if let Some(s) = session {
        let idx = s.clamped_blend_mode();
        let norm = idx as f32 / (BLEND_MODE_COUNT - 1) as f32;
        bus.set(param::MIXER_BLEND_MODE, norm);
    }

    // Hard Safety Invariant: FX ALWAYS OFF / neutral and Blackout ALWAYS OFF on startup!
    bus.set(param::MASTER_BLACKOUT, 0.0);
    bus.set(param::MASTER_FX_HUE, 0.0);
    bus.set(param::MASTER_FX_COLORIZE, 0.0);
    bus.set(param::MASTER_FX_VIBRANCE, 0.5);
    bus.set(param::MASTER_FX_INVERT, 0.0);
    bus.set(param::MASTER_FX_INVERT_DARK, 1.0);
    bus.set(param::MASTER_FX_TRAILS, 0.0);
    bus.set(param::MASTER_FX_RGB_PRISM, 0.0);
    bus.set(param::MASTER_FX_EDGE, 0.0);
    bus.set(param::MASTER_FX_HIT, 0.0);
    bus.set(param::MASTER_FX_HIT_LATCH, 0.0);
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::control::MappingsConfig;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn session_round_trip_and_missing_or_corrupt_returns_none() {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let path = std::env::temp_dir().join(format!("vj_session_test_{nanos}.json"));

        assert!(SessionState::load_optional(&path).is_none());

        let original = SessionState {
            schema_version: SESSION_SCHEMA_VERSION,
            deck_a_rel_path: Some("library/Fractal/Glow.milk".to_string()),
            deck_b_rel_path: Some("01_Starter.milk".to_string()),
            blend_mode: 4,
            deck_width: 1920,
            deck_height: 1080,
            audio_is_live: true,
            audio_device_id: Some("{0.0.1.00000000}.{abc-123}".to_string()),
            audio_device_name: Some("USB Audio CODEC".to_string()),
        };
        original.save_atomic(&path).expect("save session.json");

        let reloaded = SessionState::load_optional(&path).expect("load session.json");
        assert_eq!(reloaded, original);
        assert_eq!(reloaded.validated_deck_size(), (1920, 1080));
        assert_eq!(reloaded.clamped_blend_mode(), 4);

        // Corrupt JSON must never crash or fail startup.
        fs::write(&path, "{not valid json").unwrap();
        assert!(SessionState::load_optional(&path).is_none());

        let _ = fs::remove_file(&path);
    }

    #[test]
    fn session_restore_enforces_fx_off_and_blackout_off_and_clamps_values() {
        let mut bus = ControlBus::new(MappingsConfig::default());
        // Simulate dirty FX + Blackout state before startup safeguard runs.
        bus.set(param::MASTER_BLACKOUT, 1.0);
        bus.set(param::MASTER_FX_HUE, 0.7);
        bus.set(param::MASTER_FX_COLORIZE, 0.8);
        bus.set(param::MASTER_FX_VIBRANCE, 0.9);
        bus.set(param::MASTER_FX_INVERT, 1.0);
        bus.set(param::MASTER_FX_INVERT_DARK, 0.0);
        bus.set(param::MASTER_FX_TRAILS, 0.85);
        bus.set(param::MASTER_FX_RGB_PRISM, 0.6);
        bus.set(param::MASTER_FX_EDGE, 0.5);
        bus.set(param::MASTER_FX_HIT, 1.0);
        bus.set(param::MASTER_FX_HIT_LATCH, 1.0);

        let weird = SessionState {
            blend_mode: 99,
            deck_width: 640,
            deck_height: 480,
            ..SessionState::default()
        };
        assert_eq!(weird.validated_deck_size(), (1280, 720));
        assert_eq!(weird.clamped_blend_mode(), BLEND_MODE_COUNT - 1);

        apply_session_to_bus_safely(&mut bus, Some(&weird));

        assert_eq!(
            bus.get_discrete_index(param::MIXER_BLEND_MODE, BLEND_MODE_COUNT),
            BLEND_MODE_COUNT - 1
        );
        assert!(!bus.get_bool(param::MASTER_BLACKOUT));
        assert_eq!(bus.get(param::MASTER_FX_HUE), 0.0);
        assert_eq!(bus.get(param::MASTER_FX_COLORIZE), 0.0);
        assert_eq!(bus.get(param::MASTER_FX_VIBRANCE), 0.5);
        assert!(!bus.get_bool(param::MASTER_FX_INVERT));
        assert!(bus.get_bool(param::MASTER_FX_INVERT_DARK));
        assert_eq!(bus.get(param::MASTER_FX_TRAILS), 0.0);
        assert_eq!(bus.get(param::MASTER_FX_RGB_PRISM), 0.0);
        assert_eq!(bus.get(param::MASTER_FX_EDGE), 0.0);
        assert!(!bus.get_bool(param::MASTER_FX_HIT));
        assert!(!bus.get_bool(param::MASTER_FX_HIT_LATCH));
    }
}
