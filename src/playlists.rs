//! Favorites and Curated Playlists (`playlists.json`) — Stage `2A-4b`.
//!
//! Stores user-curated favorites and named playlists (like Traktor crates) locally in
//! `playlists.json` (gitignored). Presets are referenced by their normalized relative path
//! under `presets/` (`PresetEntry::rel_path`) so favorites and playlists stay valid across
//! rescans and library updates.
//!
//! Rust concepts explained for Python developers:
//! - **`HashSet<String>`:** Like a Python `set[str]` — gives O(1) `is_favorite()` checks
//!   during every 60 FPS UI frame without scanning a list.
//! - **Atomic save (`.tmp` + `rename`):** Writes JSON to a temporary file first and renames
//!   it into place so a crash or power cut never leaves a half-written `playlists.json`.

use std::collections::HashSet;
use std::fs;
use std::path::Path;

use serde::{Deserialize, Serialize};

/// Current JSON schema version for `playlists.json`.
pub const PLAYLISTS_SCHEMA_VERSION: u32 = 1;

/// Which collection view is currently active in the Preset Browser.
#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub enum CollectionFilter {
    #[default]
    All,
    Favorites,
    Scenes,
    Playlist(String),
}

/// Saved FX unit routing (`A`, `B`, `M`) stored optionally inside a `SceneEntry`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct FxRouteSaved {
    pub deck_a: bool,
    pub deck_b: bool,
    pub master: bool,
}

/// One saved matched Deck A + Deck B pair ("Scene") stored in `playlists.json` (Section 14).
/// All audience-visible options (`blend_mode`, `deck_levels`, `fx1_route`, `fx2_route`) default to `None`.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct SceneEntry {
    pub name: String,
    pub deck_a_rel_path: String,
    pub deck_b_rel_path: String,
    pub deck_a_name: String,
    pub deck_b_name: String,
    #[serde(default)]
    pub playlist_names: Vec<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub blend_mode: Option<u8>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub deck_levels: Option<[f32; 2]>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub fx1_route: Option<FxRouteSaved>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub fx2_route: Option<FxRouteSaved>,
}

impl SceneEntry {
    /// Returns `true` if this scene includes any audience-visible mixer/routing changes
    /// (`blend_mode`, `deck_levels`, `fx1_route`, or `fx2_route`).
    pub fn has_audience_visible_options(&self) -> bool {
        self.blend_mode.is_some()
            || self.deck_levels.is_some()
            || self.fx1_route.is_some()
            || self.fx2_route.is_some()
    }

    pub fn in_playlist(&self, playlist_name: &str) -> bool {
        self.playlist_names
            .iter()
            .any(|p| p.eq_ignore_ascii_case(playlist_name))
    }

    pub fn matches_search(&self, query: &str) -> bool {
        let q = query.trim().to_lowercase();
        if q.is_empty() {
            return true;
        }
        let hay = format!(
            "{} {} {} {}",
            self.name,
            self.deck_a_name,
            self.deck_b_name,
            self.playlist_names.join(" ")
        )
        .to_lowercase();
        q.split_whitespace().all(|term| hay.contains(term))
    }
}

/// Safe-recall plan computed from Section 14.2's state table (unit-tested for all combinations).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct SceneRecallPlan {
    pub load_a_now: bool,
    pub load_b_now: bool,
    pub apply_options_now: bool,
    pub queue_a: bool,
    pub queue_b: bool,
    pub queue_options: bool,
}

impl SceneRecallPlan {
    pub fn has_pending(&self) -> bool {
        self.queue_a || self.queue_b || self.queue_options
    }
}

/// Computes the exact Section 14.2 safe-recall plan from `(deck_a_protected, deck_b_protected,
/// blackout_alpha, has_audience_visible_options)`.
///
/// - Only full Blackout (`blackout_alpha >= 0.99`) counts as Blackout ON (fading `< 0.99` queues normally).
/// - Audience-visible options (`blend_mode`, `deck_levels`, `fx1_route`, `fx2_route`) NEVER apply
///   immediately while Blackout is OFF; they wait for explicit Commit.
pub fn plan_scene_recall(
    deck_a_protected: bool,
    deck_b_protected: bool,
    blackout_alpha: f32,
    has_audience_visible_options: bool,
) -> SceneRecallPlan {
    if blackout_alpha >= 0.99 {
        return SceneRecallPlan {
            load_a_now: true,
            load_b_now: true,
            apply_options_now: has_audience_visible_options,
            queue_a: false,
            queue_b: false,
            queue_options: false,
        };
    }

    match (deck_a_protected, deck_b_protected) {
        // CUE + CUE: both presets load immediately; any optional audience-visible changes wait for Commit.
        (false, false) => SceneRecallPlan {
            load_a_now: true,
            load_b_now: true,
            apply_options_now: false,
            queue_a: false,
            queue_b: false,
            queue_options: has_audience_visible_options,
        },
        // ON-AIR + CUE: Deck B loads immediately; Deck A + options wait for Commit.
        (true, false) => SceneRecallPlan {
            load_a_now: false,
            load_b_now: true,
            apply_options_now: false,
            queue_a: true,
            queue_b: false,
            queue_options: has_audience_visible_options,
        },
        // CUE + ON-AIR: Deck A loads immediately; Deck B + options wait for Commit.
        (false, true) => SceneRecallPlan {
            load_a_now: true,
            load_b_now: false,
            apply_options_now: false,
            queue_a: false,
            queue_b: true,
            queue_options: has_audience_visible_options,
        },
        // MIXED + MIXED: nothing loads immediately; both decks + options wait for Commit.
        (true, true) => SceneRecallPlan {
            load_a_now: false,
            load_b_now: false,
            apply_options_now: false,
            queue_a: true,
            queue_b: true,
            queue_options: has_audience_visible_options,
        },
    }
}

/// Smooth `1.5 s` deck-level glide used when a Scene includes optional `deck_levels`.
/// Any user touch on either level fader (mouse, keyboard, Solo/Both, or MIDI) cancels the glide immediately.
pub const SCENE_LEVEL_GLIDE_SECONDS: f32 = 1.5;

#[derive(Debug, Clone)]
pub struct SceneLevelGlide {
    pub scene_name: String,
    pub start: [f32; 2],
    pub target: [f32; 2],
    pub last_written: [f32; 2],
    pub elapsed_secs: f32,
    pub duration_secs: f32,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum GlideStepOutcome {
    /// Updated `(level_a, level_b)` to write to the Control Bus; `finished = true` on final step.
    Step { levels: [f32; 2], finished: bool },
    /// User moved a level fader manually during the glide — user wins immediately!
    CancelledByUser,
}

impl SceneLevelGlide {
    pub fn new(scene_name: String, current: [f32; 2], target: [f32; 2]) -> Self {
        let cur = [current[0].clamp(0.0, 1.0), current[1].clamp(0.0, 1.0)];
        let tgt = [target[0].clamp(0.0, 1.0), target[1].clamp(0.0, 1.0)];
        Self {
            scene_name,
            start: cur,
            target: tgt,
            last_written: cur,
            elapsed_secs: 0.0,
            duration_secs: SCENE_LEVEL_GLIDE_SECONDS,
        }
    }

    /// Checks whether the user moved either level fader away from our last written value,
    /// and if not, advances the linear glide by `dt_secs`.
    pub fn step(&mut self, current_bus: [f32; 2], dt_secs: f32) -> GlideStepOutcome {
        if (current_bus[0] - self.last_written[0]).abs() > 0.008
            || (current_bus[1] - self.last_written[1]).abs() > 0.008
        {
            return GlideStepOutcome::CancelledByUser;
        }
        self.elapsed_secs += dt_secs.clamp(0.0, 0.1);
        let finished = self.elapsed_secs + 1e-4 >= self.duration_secs;
        let t = if finished {
            1.0
        } else {
            (self.elapsed_secs / self.duration_secs.max(0.001)).clamp(0.0, 1.0)
        };
        let next = [
            self.start[0] + (self.target[0] - self.start[0]) * t,
            self.start[1] + (self.target[1] - self.start[1]) * t,
        ];
        self.last_written = next;
        GlideStepOutcome::Step {
            levels: next,
            finished,
        }
    }
}

/// One user-created playlist (ordered list of relative preset paths).
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Playlist {
    pub name: String,
    #[serde(default)]
    pub presets: Vec<String>,
}

/// Top-level `playlists.json` schema saved on disk (backward-compatible with existing files).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct PlaylistsFile {
    pub schema_version: u32,
    #[serde(default)]
    pub favorites: Vec<String>,
    #[serde(default)]
    pub playlists: Vec<Playlist>,
    #[serde(default)]
    pub scenes: Vec<SceneEntry>,
    /// Presets manually hidden by the user (`Show Hidden` reveals them; never auto-populated).
    #[serde(default)]
    pub hidden: Vec<String>,
}

impl Default for PlaylistsFile {
    fn default() -> Self {
        Self {
            schema_version: PLAYLISTS_SCHEMA_VERSION,
            favorites: Vec::new(),
            playlists: Vec::new(),
            scenes: Vec::new(),
            hidden: Vec::new(),
        }
    }
}

/// In-memory manager for Favorites, Playlists, Scenes, and manually Hidden presets with O(1) lookups.
#[derive(Debug, Clone, Default)]
pub struct PlaylistStore {
    data: PlaylistsFile,
    favorite_set: HashSet<String>,
    hidden_set: HashSet<String>,
}

impl PlaylistStore {
    /// Loads `playlists.json` from `path`, or returns an empty store if the file does not exist yet.
    pub fn load_or_empty(path: &Path) -> Result<(Self, bool), String> {
        if !path.exists() {
            return Ok((Self::default(), false));
        }
        let text = fs::read_to_string(path)
            .map_err(|e| format!("Failed to read {}: {e}", path.display()))?;
        let data: PlaylistsFile = serde_json::from_str(&text)
            .map_err(|e| format!("Failed to parse {}: {e}", path.display()))?;
        if data.schema_version != PLAYLISTS_SCHEMA_VERSION {
            return Err(format!(
                "Unsupported schema_version {} in {} (expected {})",
                data.schema_version,
                path.display(),
                PLAYLISTS_SCHEMA_VERSION
            ));
        }
        let favorite_set: HashSet<String> = data.favorites.iter().cloned().collect();
        let hidden_set: HashSet<String> = data.hidden.iter().cloned().collect();
        Ok((
            Self {
                data,
                favorite_set,
                hidden_set,
            },
            true,
        ))
    }

    /// Saves `playlists.json` cleanly as pretty-printed JSON using an atomic temp-file swap.
    /// Copies any existing file to `<path>.bak` first so the previous state is always recoverable.
    pub fn save_atomic(&self, path: &Path) -> Result<(), String> {
        if let Some(parent) = path.parent() {
            if !parent.as_os_str().is_empty() {
                fs::create_dir_all(parent)
                    .map_err(|e| format!("Failed to create folder {}: {e}", parent.display()))?;
            }
        }
        let json = serde_json::to_string_pretty(&self.data)
            .map_err(|e| format!("Failed to serialize playlists.json: {e}"))?;
        let tmp_path = path.with_extension("json.tmp");
        fs::write(&tmp_path, &json)
            .map_err(|e| format!("Failed to write {}: {e}", tmp_path.display()))?;
        if path.is_file() {
            let bak_path = path.with_extension("json.bak");
            let _ = fs::copy(path, &bak_path);
        }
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

    /// Returns `true` if `rel_path` is starred as a Favorite (O(1)).
    pub fn is_favorite(&self, rel_path: &str) -> bool {
        self.favorite_set.contains(rel_path)
    }

    /// Returns all starred Favorite relative paths in saved order.
    pub fn favorites(&self) -> &[String] {
        &self.data.favorites
    }

    /// Adds `rel_path` to Favorites idempotently (returns `true` if it was newly added).
    pub fn add_favorite(&mut self, rel_path: &str) -> bool {
        if self.favorite_set.insert(rel_path.to_string()) {
            self.data.favorites.push(rel_path.to_string());
            true
        } else {
            false
        }
    }

    /// Toggles `rel_path` in Favorites and returns the new state (`true` = now favorited).
    pub fn toggle_favorite(&mut self, rel_path: &str) -> bool {
        if self.favorite_set.remove(rel_path) {
            self.data.favorites.retain(|p| p != rel_path);
            false
        } else {
            self.favorite_set.insert(rel_path.to_string());
            self.data.favorites.push(rel_path.to_string());
            true
        }
    }

    pub fn favorite_count(&self) -> usize {
        self.data.favorites.len()
    }

    pub fn playlists(&self) -> &[Playlist] {
        &self.data.playlists
    }

    pub fn get_playlist(&self, name: &str) -> Option<&Playlist> {
        self.data
            .playlists
            .iter()
            .find(|p| p.name.eq_ignore_ascii_case(name))
    }

    /// Creates a new empty playlist, rejecting blank or duplicate names.
    pub fn create_playlist(&mut self, raw_name: &str) -> Result<String, String> {
        let name = raw_name.trim();
        if name.is_empty() {
            return Err("Playlist name cannot be empty.".to_string());
        }
        if self
            .data
            .playlists
            .iter()
            .any(|p| p.name.eq_ignore_ascii_case(name))
        {
            return Err(format!("A playlist named `{name}` already exists."));
        }
        let owned = name.to_string();
        self.data.playlists.push(Playlist {
            name: owned.clone(),
            presets: Vec::new(),
        });
        Ok(owned)
    }

    /// Renames an existing playlist, returning the old and new names on success.
    pub fn rename_playlist(&mut self, idx: usize, raw_new_name: &str) -> Result<(String, String), String> {
        let new_name = raw_new_name.trim();
        if new_name.is_empty() {
            return Err("Playlist name cannot be empty.".to_string());
        }
        if self
            .data
            .playlists
            .iter()
            .enumerate()
            .any(|(i, p)| i != idx && p.name.eq_ignore_ascii_case(new_name))
        {
            return Err(format!("A playlist named `{new_name}` already exists."));
        }
        let Some(slot) = self.data.playlists.get_mut(idx) else {
            return Err("Playlist not found.".to_string());
        };
        let old_name = slot.name.clone();
        slot.name = new_name.to_string();
        let final_name = slot.name.clone();
        // Keep scene playlist tags in sync when a playlist is renamed.
        for scene in &mut self.data.scenes {
            for tag in &mut scene.playlist_names {
                if tag.eq_ignore_ascii_case(&old_name) {
                    *tag = final_name.clone();
                }
            }
        }
        Ok((old_name, final_name))
    }

    /// Deletes a playlist by index and returns its removed name.
    pub fn delete_playlist(&mut self, idx: usize) -> Option<String> {
        if idx < self.data.playlists.len() {
            let removed = self.data.playlists.remove(idx).name;
            for scene in &mut self.data.scenes {
                scene
                    .playlist_names
                    .retain(|tag| !tag.eq_ignore_ascii_case(&removed));
            }
            Some(removed)
        } else {
            None
        }
    }

    /// Returns `true` if `rel_path` is inside the named playlist.
    pub fn playlist_contains(&self, playlist_name: &str, rel_path: &str) -> bool {
        self.get_playlist(playlist_name)
            .map(|pl| pl.presets.iter().any(|p| p == rel_path))
            .unwrap_or(false)
    }

    /// Adds or removes `rel_path` in the named playlist; returns `true` if now present.
    pub fn toggle_in_playlist(&mut self, playlist_name: &str, rel_path: &str) -> bool {
        let Some(pl) = self
            .data
            .playlists
            .iter_mut()
            .find(|p| p.name.eq_ignore_ascii_case(playlist_name))
        else {
            return false;
        };
        if let Some(pos) = pl.presets.iter().position(|p| p == rel_path) {
            pl.presets.remove(pos);
            false
        } else {
            pl.presets.push(rel_path.to_string());
            true
        }
    }

    /// Removes `rel_path` from the named playlist; returns `true` if it was removed.
    pub fn remove_from_playlist(&mut self, playlist_name: &str, rel_path: &str) -> bool {
        let Some(pl) = self
            .data
            .playlists
            .iter_mut()
            .find(|p| p.name.eq_ignore_ascii_case(playlist_name))
        else {
            return false;
        };
        let before = pl.presets.len();
        pl.presets.retain(|p| p != rel_path);
        pl.presets.len() != before
    }

    /// Moves `rel_path` up (`delta = -1`) or down (`delta = 1`) inside the named playlist.
    pub fn move_in_playlist(&mut self, playlist_name: &str, rel_path: &str, delta: isize) -> bool {
        let Some(pl) = self
            .data
            .playlists
            .iter_mut()
            .find(|p| p.name.eq_ignore_ascii_case(playlist_name))
        else {
            return false;
        };
        let Some(pos) = pl.presets.iter().position(|p| p == rel_path) else {
            return false;
        };
        let target = pos as isize + delta;
        if target < 0 || target as usize >= pl.presets.len() {
            return false;
        }
        pl.presets.swap(pos, target as usize);
        true
    }

    /// Counts how many custom playlists contain `rel_path` (for compact row badges).
    pub fn playlist_membership_count(&self, rel_path: &str) -> usize {
        self.data
            .playlists
            .iter()
            .filter(|pl| pl.presets.iter().any(|p| p == rel_path))
            .count()
    }

    // --- Stage 4C / Post-M4: Scenes (Matched Deck A + Deck B Pairs) ---

    pub fn scenes(&self) -> &[SceneEntry] {
        &self.data.scenes
    }

    pub fn scene_count(&self) -> usize {
        self.data.scenes.len()
    }

    /// Saves a new named Scene, rejecting blank or duplicate case-insensitive names.
    pub fn save_scene(&mut self, mut entry: SceneEntry) -> Result<String, String> {
        let clean = entry.name.trim().to_string();
        if clean.is_empty() {
            return Err("Scene name cannot be empty.".to_string());
        }
        if self
            .data
            .scenes
            .iter()
            .any(|s| s.name.eq_ignore_ascii_case(&clean))
        {
            return Err(format!("A scene named `{clean}` already exists."));
        }
        entry.name = clean.clone();
        self.data.scenes.push(entry);
        Ok(clean)
    }

    /// Deletes a Scene by index and returns its removed name.
    pub fn delete_scene(&mut self, idx: usize) -> Option<String> {
        if idx < self.data.scenes.len() {
            Some(self.data.scenes.remove(idx).name)
        } else {
            None
        }
    }

    /// Adds or removes a playlist tag on a Scene; returns `true` if now tagged.
    pub fn toggle_scene_in_playlist(&mut self, scene_idx: usize, playlist_name: &str) -> bool {
        let Some(scene) = self.data.scenes.get_mut(scene_idx) else {
            return false;
        };
        if let Some(pos) = scene
            .playlist_names
            .iter()
            .position(|p| p.eq_ignore_ascii_case(playlist_name))
        {
            scene.playlist_names.remove(pos);
            false
        } else {
            scene.playlist_names.push(playlist_name.to_string());
            true
        }
    }

    // --- Stage 4D: Manual "Hide This Preset" Flag ---

    /// Returns `true` if `rel_path` was manually hidden by the user (O(1)).
    pub fn is_hidden(&self, rel_path: &str) -> bool {
        self.hidden_set.contains(rel_path)
    }

    pub fn hidden_count(&self) -> usize {
        self.data.hidden.len()
    }

    /// Manually hides `rel_path`; returns `true` if newly hidden (`false` if already hidden).
    pub fn hide_preset(&mut self, rel_path: &str) -> bool {
        if self.hidden_set.insert(rel_path.to_string()) {
            self.data.hidden.push(rel_path.to_string());
            true
        } else {
            false
        }
    }

    /// Unhides `rel_path`; returns `true` if it was hidden and is now visible again.
    pub fn unhide_preset(&mut self, rel_path: &str) -> bool {
        if self.hidden_set.remove(rel_path) {
            self.data.hidden.retain(|p| p != rel_path);
            true
        } else {
            false
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn favorites_and_playlists_round_trip_and_reorder() {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let path = std::env::temp_dir().join(format!("vj_playlists_test_{nanos}.json"));

        let mut store = PlaylistStore::default();
        assert!(!store.is_favorite("library/A/one.milk"));
        assert!(store.toggle_favorite("library/A/one.milk"));
        assert!(store.is_favorite("library/A/one.milk"));
        assert_eq!(store.favorite_count(), 1);

        // Create playlist and reject case-insensitive duplicates.
        assert_eq!(store.create_playlist("  Peak Drop ").unwrap(), "Peak Drop");
        assert!(store.create_playlist("peak drop").is_err());

        // Add two presets and reorder them.
        assert!(store.toggle_in_playlist("Peak Drop", "library/A/one.milk"));
        assert!(store.toggle_in_playlist("Peak Drop", "library/B/two.milk"));
        assert!(store.playlist_contains("Peak Drop", "library/A/one.milk"));
        assert_eq!(store.playlist_membership_count("library/A/one.milk"), 1);

        assert!(store.move_in_playlist("Peak Drop", "library/B/two.milk", -1));
        assert_eq!(
            store.get_playlist("Peak Drop").unwrap().presets,
            vec![
                "library/B/two.milk".to_string(),
                "library/A/one.milk".to_string()
            ]
        );

        // Save and reload cleanly.
        store.save_atomic(&path).unwrap();
        let (reloaded, existed) = PlaylistStore::load_or_empty(&path).unwrap();
        assert!(existed);
        assert!(reloaded.is_favorite("library/A/one.milk"));
        assert_eq!(
            reloaded.get_playlist("Peak Drop").unwrap().presets,
            vec![
                "library/B/two.milk".to_string(),
                "library/A/one.milk".to_string()
            ]
        );

        let _ = fs::remove_file(&path);
    }

    #[test]
    fn scenes_round_trip_and_sync_playlist_tags() {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let path = std::env::temp_dir().join(format!("vj_scenes_test_{nanos}.json"));

        let mut store = PlaylistStore::default();
        store.create_playlist("Warm Intro").unwrap();

        let scene = SceneEntry {
            name: "  Warm Glow ".to_string(),
            deck_a_rel_path: "library/A/a.milk".to_string(),
            deck_b_rel_path: "library/B/b.milk".to_string(),
            deck_a_name: "Preset A".to_string(),
            deck_b_name: "Preset B".to_string(),
            playlist_names: vec!["Warm Intro".to_string()],
            blend_mode: Some(1),
            deck_levels: Some([1.0, 0.75]),
            fx1_route: Some(FxRouteSaved {
                deck_a: true,
                deck_b: false,
                master: false,
            }),
            fx2_route: None,
        };
        assert_eq!(store.save_scene(scene.clone()).unwrap(), "Warm Glow");
        assert!(store.save_scene(scene).is_err());

        // Renaming playlist updates scene's playlist tag cleanly.
        store.rename_playlist(0, "Opening Set").unwrap();
        assert!(store.scenes()[0].in_playlist("Opening Set"));
        assert!(!store.scenes()[0].in_playlist("Warm Intro"));

        // Save and reload cleanly.
        store.save_atomic(&path).unwrap();
        let (reloaded, existed) = PlaylistStore::load_or_empty(&path).unwrap();
        assert!(existed);
        assert_eq!(reloaded.scene_count(), 1);
        assert_eq!(reloaded.scenes()[0].name, "Warm Glow");
        assert_eq!(reloaded.scenes()[0].deck_levels, Some([1.0, 0.75]));
        assert_eq!(reloaded.scenes()[0].blend_mode, Some(1));

        let _ = fs::remove_file(&path);
    }

    #[test]
    fn scene_recall_state_table_matches_section_14_spec() {
        // 1. CUE + CUE, Blackout OFF, no options -> loads both immediately, nothing queued.
        let p = plan_scene_recall(false, false, 0.0, false);
        assert!(p.load_a_now && p.load_b_now && !p.apply_options_now && !p.has_pending());

        // 2. CUE + CUE, Blackout OFF, WITH options -> loads both presets, queues options for Commit.
        let p = plan_scene_recall(false, false, 0.0, true);
        assert!(p.load_a_now && p.load_b_now && !p.apply_options_now);
        assert!(!p.queue_a && !p.queue_b && p.queue_options && p.has_pending());

        // 3. ON-AIR + CUE, Blackout OFF -> Deck B loads immediately, Deck A + options queued.
        let p = plan_scene_recall(true, false, 0.0, true);
        assert!(!p.load_a_now && p.load_b_now && !p.apply_options_now);
        assert!(p.queue_a && !p.queue_b && p.queue_options);

        // 4. CUE + ON-AIR, Blackout OFF -> Deck A loads immediately, Deck B + options queued.
        let p = plan_scene_recall(false, true, 0.0, false);
        assert!(p.load_a_now && !p.load_b_now && !p.apply_options_now);
        assert!(!p.queue_a && p.queue_b && !p.queue_options);

        // 5. MIXED + MIXED, Blackout OFF -> nothing loads immediately, both + options queued.
        let p = plan_scene_recall(true, true, 0.0, true);
        assert!(!p.load_a_now && !p.load_b_now && !p.apply_options_now);
        assert!(p.queue_a && p.queue_b && p.queue_options);

        // 6. Fading Blackout (0.50 < 0.99) MUST be treated as Blackout OFF!
        let p = plan_scene_recall(true, true, 0.50, true);
        assert!(!p.load_a_now && !p.load_b_now && p.queue_a && p.queue_b);

        // 7. Full Blackout (>= 0.99) -> loads BOTH decks + options immediately, nothing queued!
        let p = plan_scene_recall(true, true, 1.0, true);
        assert!(p.load_a_now && p.load_b_now && p.apply_options_now && !p.has_pending());
    }

    #[test]
    fn scene_level_glide_reaches_target_and_cancels_on_manual_touch() {
        let mut glide = SceneLevelGlide::new("Test".to_string(), [1.0, 0.0], [0.5, 1.0]);
        let mut cur = [1.0, 0.0];
        // Halfway (0.75s): 15 steps of 0.05s
        for _ in 0..15 {
            match glide.step(cur, 0.05) {
                GlideStepOutcome::Step { levels, finished } => {
                    assert!(!finished);
                    cur = levels;
                }
                GlideStepOutcome::CancelledByUser => panic!("Unexpected cancel"),
            }
        }
        assert!((cur[0] - 0.75).abs() < 0.01);
        assert!((cur[1] - 0.50).abs() < 0.01);

        // User moves Deck A fader manually -> cancels immediately!
        assert_eq!(
            glide.step([0.20, cur[1]], 0.05),
            GlideStepOutcome::CancelledByUser
        );

        // Fresh glide completes cleanly at 1.5s.
        let mut glide2 = SceneLevelGlide::new("Done".to_string(), [0.0, 1.0], [1.0, 0.0]);
        let mut cur2 = [0.0, 1.0];
        let mut done = false;
        for _ in 0..30 {
            match glide2.step(cur2, 0.05) {
                GlideStepOutcome::Step { levels, finished } => {
                    cur2 = levels;
                    if finished {
                        done = true;
                        break;
                    }
                }
                GlideStepOutcome::CancelledByUser => panic!("Unexpected cancel"),
            }
        }
        assert!(done);
        assert!((cur2[0] - 1.0).abs() < 1e-4);
        assert!(cur2[1].abs() < 1e-4);
    }

    #[test]
    fn save_atomic_preserves_previous_snapshot_in_bak() {
        let dir = std::env::temp_dir().join(format!(
            "milkdrop_vj_playlists_bak_test_{}",
            std::process::id()
        ));
        let _ = fs::create_dir_all(&dir);
        let path = dir.join("playlists.json");
        let bak_path = dir.join("playlists.json.bak");
        let _ = fs::remove_file(&path);
        let _ = fs::remove_file(&bak_path);

        let mut store = PlaylistStore::default();
        assert!(store.add_favorite("library/a.milk"));
        assert!(!store.add_favorite("library/a.milk")); // idempotent
        store.save_atomic(&path).expect("first save");
        assert!(!bak_path.exists());

        assert!(!store.toggle_favorite("library/a.milk"));
        store.save_atomic(&path).expect("second save");
        assert!(bak_path.is_file());

        let (bak_store, existed) = PlaylistStore::load_or_empty(&bak_path).expect("load bak");
        assert!(existed);
        assert!(bak_store.is_favorite("library/a.milk"));

        let _ = fs::remove_dir_all(&dir);
    }
}
