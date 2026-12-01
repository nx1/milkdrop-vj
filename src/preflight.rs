//! Stage `4E`: `--preflight` Pre-Gig Diagnostic Report.
//!
//! Runs a fast, plain-English pre-show readiness check across GPU/OpenGL, displays,
//! Windows audio devices, USB MIDI ports, preset library, and saved user config files
//! (`mappings.json`, `playlists.json` including Scenes, `hot_banks.json`, `session.json`).
//!
//! Exit codes:
//! - `0` when every check is `PASS` or `WARN` (ready to perform, with any cautions listed)
//! - `1` when one or more checks are `FAIL` (blocking issue that must be fixed before a gig)

use std::path::Path;

use crate::control::MappingsConfig;
use crate::hot_banks::HotBankStore;
use crate::playlists::PlaylistStore;
use crate::preset_browser::PresetCacheFile;
use crate::session::SessionState;

/// Outcome of a single pre-gig diagnostic check.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CheckStatus {
    Pass,
    Warn,
    Fail,
}

impl CheckStatus {
    pub fn tag(self) -> &'static str {
        match self {
            Self::Pass => "PASS",
            Self::Warn => "WARN",
            Self::Fail => "FAIL",
        }
    }
}

/// One row in the pre-gig diagnostic table.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PreflightCheck {
    pub category: String,
    pub status: CheckStatus,
    pub summary: String,
    pub details: Vec<String>,
}

/// Complete pre-gig diagnostic report with summary counts and plain-English formatting.
#[derive(Debug, Clone, Default)]
pub struct PreflightReport {
    pub checks: Vec<PreflightCheck>,
}

impl PreflightReport {
    pub fn push(
        &mut self,
        category: impl Into<String>,
        status: CheckStatus,
        summary: impl Into<String>,
        details: Vec<String>,
    ) {
        self.checks.push(PreflightCheck {
            category: category.into(),
            status,
            summary: summary.into(),
            details,
        });
    }

    pub fn pass_count(&self) -> usize {
        self.checks
            .iter()
            .filter(|c| c.status == CheckStatus::Pass)
            .count()
    }

    pub fn warn_count(&self) -> usize {
        self.checks
            .iter()
            .filter(|c| c.status == CheckStatus::Warn)
            .count()
    }

    pub fn fail_count(&self) -> usize {
        self.checks
            .iter()
            .filter(|c| c.status == CheckStatus::Fail)
            .count()
    }

    pub fn has_failures(&self) -> bool {
        self.fail_count() > 0
    }

    pub fn exit_code(&self) -> i32 {
        if self.has_failures() { 1 } else { 0 }
    }

    /// Formats the complete report in clear, scannable plain English for terminal & log output.
    pub fn format_text(&self) -> String {
        let mut out = String::new();
        out.push_str("========================================================================\n");
        out.push_str("  MilkDrop VJ — Pre-Gig Preflight Check (--preflight)\n");
        out.push_str("========================================================================\n");
        for chk in &self.checks {
            out.push_str(&format!(
                "[{}] {:<16} {}\n",
                chk.status.tag(),
                chk.category,
                chk.summary
            ));
            for d in &chk.details {
                out.push_str(&format!("       - {d}\n"));
            }
        }
        out.push_str("------------------------------------------------------------------------\n");
        let verdict = if self.has_failures() {
            "NOT READY — fix FAIL items above before going live."
        } else if self.warn_count() > 0 {
            "READY WITH WARNINGS — review WARN items above before going live."
        } else {
            "ALL SYSTEMS GO — ready for live performance."
        };
        out.push_str(&format!(
            "Summary: {} PASS | {} WARN | {} FAIL  ->  {verdict}\n",
            self.pass_count(),
            self.warn_count(),
            self.fail_count()
        ));
        out.push_str("========================================================================\n");
        out
    }
}

/// Checks `mappings.json`, `playlists.json` (including Scene disk-file verification),
/// `hot_banks.json` (including Hot-Bank slot disk-file verification), `preset_cache.json`,
/// and `session.json` under `base_dir` and `presets_root`.
pub fn check_saved_files(
    base_dir: &Path,
    presets_root: &Path,
    report: &mut PreflightReport,
) {
    // 1. Preset folder & warm cache check.
    let cache_path = base_dir.join("preset_cache.json");
    if !presets_root.is_dir() {
        report.push(
            "Presets",
            CheckStatus::Fail,
            format!("Presets folder `{}` does not exist.", presets_root.display()),
            vec!["Create `presets\\library\\` and add .milk files (see README.md).".to_string()],
        );
    } else {
        let cache = PresetCacheFile::load_or_empty(&cache_path);
        let cached_count = cache.entries.len();
        if cached_count > 0 {
            report.push(
                "Presets",
                CheckStatus::Pass,
                format!(
                    "Preset folder found; warm cache lists {cached_count} presets ({})",
                    cache_path.display()
                ),
                Vec::new(),
            );
        } else {
            report.push(
                "Presets",
                CheckStatus::Warn,
                "Preset folder found, but preset_cache.json is missing or empty (first launch will scan in background)."
                    .to_string(),
                Vec::new(),
            );
        }
    }

    // 2. mappings.json (Control Bus keyboard + MIDI bindings).
    let mappings_path = base_dir.join("mappings.json");
    if !mappings_path.exists() {
        report.push(
            "Mappings",
            CheckStatus::Warn,
            "mappings.json does not exist yet (defaults will be created on launch).".to_string(),
            Vec::new(),
        );
    } else {
        match std::fs::read_to_string(&mappings_path)
            .map_err(|e| e.to_string())
            .and_then(|txt| {
                serde_json::from_str::<MappingsConfig>(&txt).map_err(|e| e.to_string())
            }) {
            Ok(cfg) => {
                report.push(
                    "Mappings",
                    CheckStatus::Pass,
                    format!(
                        "mappings.json v{} valid ({} keyboard, {} MIDI bindings)",
                        cfg.schema_version,
                        cfg.keyboard.len(),
                        cfg.midi.len()
                    ),
                    Vec::new(),
                );
            }
            Err(err) => {
                report.push(
                    "Mappings",
                    CheckStatus::Fail,
                    format!("mappings.json failed to parse: {err}"),
                    vec!["Fix or rename mappings.json so defaults can be recreated cleanly.".to_string()],
                );
            }
        }
    }

    // 3. playlists.json (Favorites, Playlists, Scenes + file existence, Hidden presets).
    let playlists_path = base_dir.join("playlists.json");
    match PlaylistStore::load_or_empty(&playlists_path) {
        Ok((store, existed)) => {
            let mut missing_scene_files = Vec::new();
            for scene in store.scenes() {
                let pa = presets_root.join(&scene.deck_a_rel_path);
                let pb = presets_root.join(&scene.deck_b_rel_path);
                if !pa.is_file() {
                    missing_scene_files.push(format!(
                        "Scene \"{}\" missing Deck A file: {}",
                        scene.name, scene.deck_a_rel_path
                    ));
                }
                if !pb.is_file() {
                    missing_scene_files.push(format!(
                        "Scene \"{}\" missing Deck B file: {}",
                        scene.name, scene.deck_b_rel_path
                    ));
                }
            }
            let summary = format!(
                "{}: {} favorites, {} playlists, {} scenes, {} hidden",
                if existed {
                    "playlists.json"
                } else {
                    "playlists.json (not created yet)"
                },
                store.favorite_count(),
                store.playlists().len(),
                store.scene_count(),
                store.hidden_count()
            );
            if missing_scene_files.is_empty() {
                report.push("Playlists/Scenes", CheckStatus::Pass, summary, Vec::new());
            } else {
                report.push(
                    "Playlists/Scenes",
                    CheckStatus::Warn,
                    format!(
                        "{summary} — {} missing Scene file(s)",
                        missing_scene_files.len()
                    ),
                    missing_scene_files,
                );
            }
        }
        Err(err) => {
            report.push(
                "Playlists/Scenes",
                CheckStatus::Fail,
                format!("playlists.json failed to load: {err}"),
                Vec::new(),
            );
        }
    }

    // 4. hot_banks.json (verify all assigned slots point to existing .milk files).
    let hot_banks_path = base_dir.join("hot_banks.json");
    match HotBankStore::load_or_default(&hot_banks_path) {
        Ok((banks, existed)) => {
            let mut missing_slots = Vec::new();
            for is_a in [true, false] {
                let deck_lbl = if is_a { "Deck A" } else { "Deck B" };
                for slot in 0..4 {
                    if let Some(entry) = banks.get(is_a, slot) {
                        if !presets_root.join(&entry.rel_path).is_file() {
                            missing_slots.push(format!(
                                "{deck_lbl} slot {} (`{}`) missing file: {}",
                                slot + 1,
                                entry.display_name,
                                entry.rel_path
                            ));
                        }
                    }
                }
            }
            let summary = format!(
                "{}: {} / 8 slot(s) assigned",
                if existed {
                    "hot_banks.json"
                } else {
                    "hot_banks.json (not created yet)"
                },
                banks.assigned_count()
            );
            if missing_slots.is_empty() {
                report.push("Hot Banks", CheckStatus::Pass, summary, Vec::new());
            } else {
                report.push(
                    "Hot Banks",
                    CheckStatus::Warn,
                    format!("{summary} — {} missing file(s)", missing_slots.len()),
                    missing_slots,
                );
            }
        }
        Err(err) => {
            report.push(
                "Hot Banks",
                CheckStatus::Fail,
                format!("hot_banks.json failed to load: {err}"),
                Vec::new(),
            );
        }
    }

    // 5. session.json (Session Restore preview + disk check).
    let session_path = base_dir.join("session.json");
    if !session_path.exists() {
        report.push(
            "Session Restore",
            CheckStatus::Pass,
            "No session.json yet (will start fresh with FX OFF and Blackout OFF).".to_string(),
            Vec::new(),
        );
    } else if let Some(sess) = SessionState::load_optional(&session_path) {
        let (w, h) = sess.validated_deck_size();
        let mut notes = Vec::new();
        if let Some(ref rel_a) = sess.deck_a_rel_path {
            if !presets_root.join(rel_a).is_file() {
                notes.push(format!("Saved Deck A preset missing (will fall back): {rel_a}"));
            }
        }
        if let Some(ref rel_b) = sess.deck_b_rel_path {
            if !presets_root.join(rel_b).is_file() {
                notes.push(format!("Saved Deck B preset missing (will fall back): {rel_b}"));
            }
        }
        let status = if notes.is_empty() {
            CheckStatus::Pass
        } else {
            CheckStatus::Warn
        };
        report.push(
            "Session Restore",
            status,
            format!(
                "session.json valid ({w}x{h}, blend={}, audio={}, FX & Blackout forced OFF)",
                sess.clamped_blend_mode(),
                if sess.audio_is_live { "Live" } else { "Test" }
            ),
            notes,
        );
    } else {
        report.push(
            "Session Restore",
            CheckStatus::Warn,
            "session.json is unreadable or outdated (will be ignored safely on launch).".to_string(),
            Vec::new(),
        );
    }
}

/// Checks available USB MIDI ports via `midir` (listen-only, non-destructive).
pub fn check_midi_ports(report: &mut PreflightReport) {
    let input = match midir::MidiInput::new("milkdrop-vj-preflight-in") {
        Ok(i) => i,
        Err(e) => {
            report.push(
                "USB MIDI",
                CheckStatus::Warn,
                format!("Could not query MIDI inputs ({e}); keyboard/mouse mode still works."),
                Vec::new(),
            );
            return;
        }
    };

    let in_ports: Vec<String> = input
        .ports()
        .iter()
        .filter_map(|p| input.port_name(p).ok())
        .collect();

    let out_ports: Vec<String> = midir::MidiOutput::new("milkdrop-vj-preflight-out")
        .map(|o| {
            o.ports()
                .iter()
                .filter_map(|p| o.port_name(p).ok())
                .collect()
        })
        .unwrap_or_default();

    if in_ports.is_empty() {
        report.push(
            "USB MIDI",
            CheckStatus::Warn,
            "No USB MIDI controller connected (keyboard & mouse mode ready).".to_string(),
            Vec::new(),
        );
        return;
    }

    let preferred = crate::midi::choose_auto_port(&in_ports)
        .unwrap_or_else(|| in_ports[0].clone());

    // Test opening the preferred MIDI Input port briefly to catch exclusive busy locks
    // (for example, Novation Components left open in the background).
    let target_port = input
        .ports()
        .into_iter()
        .find(|p| input.port_name(p).ok().as_deref() == Some(preferred.as_str()));

    let mut details = vec![
        format!("Input ports ({}): {}", in_ports.len(), in_ports.join(", ")),
        format!("Output ports ({}): {}", out_ports.len(), out_ports.join(", ")),
    ];

    if let Some(port) = target_port {
        match input.connect(&port, "preflight-probe", |_, _, _| {}, ()) {
            Ok(conn) => {
                drop(conn);
                let has_led_out = out_ports.iter().any(|o| o == &preferred);
                if has_led_out {
                    details.push("MIDI Output port ready for Launch Control XL LED feedback.".to_string());
                }
                report.push(
                    "USB MIDI",
                    CheckStatus::Pass,
                    format!("Controller `{preferred}` connected and available."),
                    details,
                );
            }
            Err(err) => {
                details.push("Close Novation Components, DAWs, or browser MIDI tabs and re-run.".to_string());
                report.push(
                    "USB MIDI",
                    CheckStatus::Warn,
                    format!("Port `{preferred}` is busy or could not be opened ({err})."),
                    details,
                );
            }
        }
    } else {
        report.push(
            "USB MIDI",
            CheckStatus::Warn,
            format!("Detected MIDI port(s), but `{preferred}` disappeared during probe."),
            details,
        );
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::playlists::SceneEntry;
    use std::fs;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn preflight_detects_missing_scene_and_hot_bank_files_and_sets_exit_codes() {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let dir = std::env::temp_dir().join(format!("vj_preflight_test_{nanos}"));
        let presets_dir = dir.join("presets");
        fs::create_dir_all(&presets_dir).unwrap();
        fs::write(presets_dir.join("a.milk"), "shapecode_0_enabled=0\n").unwrap();

        // Valid mappings.json
        MappingsConfig::default()
            .save(&dir.join("mappings.json"))
            .unwrap();

        // Scene referencing existing a.milk and missing b.milk -> WARN
        let mut playlists = PlaylistStore::default();
        playlists
            .save_scene(SceneEntry {
                name: "BrokenScene".to_string(),
                deck_a_rel_path: "a.milk".to_string(),
                deck_b_rel_path: "b_missing.milk".to_string(),
                deck_a_name: "a".to_string(),
                deck_b_name: "b_missing".to_string(),
                playlist_names: Vec::new(),
                blend_mode: None,
                deck_levels: None,
                fx1_route: None,
                fx2_route: None,
            })
            .unwrap();
        playlists.save_atomic(&dir.join("playlists.json")).unwrap();

        // Hot bank slot referencing missing file -> WARN
        let mut banks = HotBankStore::default();
        banks.assign(true, 0, "gone.milk".to_string(), "gone".to_string());
        banks.save(&dir.join("hot_banks.json")).unwrap();

        let mut report = PreflightReport::default();
        check_saved_files(&dir, &presets_dir, &mut report);

        assert!(!report.has_failures());
        assert_eq!(report.exit_code(), 0);
        assert!(report.warn_count() >= 2);
        let text = report.format_text();
        assert!(text.contains("BrokenScene"));
        assert!(text.contains("b_missing.milk"));
        assert!(text.contains("gone.milk"));

        // Corrupt mappings.json -> FAIL and exit code 1.
        fs::write(dir.join("mappings.json"), "{corrupt").unwrap();
        let mut fail_report = PreflightReport::default();
        check_saved_files(&dir, &presets_dir, &mut fail_report);
        assert!(fail_report.has_failures());
        assert_eq!(fail_report.exit_code(), 1);

        let _ = fs::remove_dir_all(&dir);
    }
}
