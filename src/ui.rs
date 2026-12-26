//! Dark-Venue Traktor-Style `egui 0.37` Console UI (Milestone 2 — Stage `2B`).
//!
//! Layout specification: Section 13 of `docs/project_research_and_design.md`.
//! - All sizes are in `egui` logical points (`pt`), automatically scaled by Windows DPI.
//! - Design size: `1920x1080 pt`; minimum supported window size: `1280x720 pt`.
//! - Preview sizes follow available stage height (`(window_h * 0.40).clamp(306, 432)`)
//!   keeping exact `16:9` aspect ratio, and the Preset Browser fills all remaining height.
//! - Every working control (deck level faders, solo/both cuts, blend modes, blackout, deck load
//!   buttons, browser row Load A/B buttons, transition mode, remappable keyboard shortcuts, and
//!   USB MIDI) reads and writes through the unified `ControlBus` (`0.0..=1.0`) and `mappings.json`.
//! - Top Bar (`2A-5` + `2B`): live Audio Source switch, unplug-safe Audio Device dropdown,
//!   runtime `720p` <-> `1080p` deck toggle, and Borderless Fullscreen Projector Output menu.

use std::path::Path;
use std::time::{Duration, Instant};

use egui::{
    Align, Color32, CornerRadius, FontId, Frame, Layout, Margin, Rect, RichText, ScrollArea,
    Stroke, TextStyle, TextureId, Vec2,
};

use crate::mixer::{BlendMode, DeckAirState, CUE_LEVEL_THRESHOLD};
use crate::projector::{DisplayMonitorInfo, ProjectorTarget};
use crate::render_deck::BlankDeckStatus;
use milkdrop_vj::audio::{input_gain_norm_to_db, AudioDeviceInfo, AudioDeviceKind};
use milkdrop_vj::control::{
    param, target_display_name, ControlBus, MappingMode, MappingsConfig, BLEND_MODE_COUNT,
};
use milkdrop_vj::hot_banks::{HotBankStore, HOT_BANK_SLOTS_PER_DECK};
use milkdrop_vj::midi::{MidiConnectionState, MidiLedState, PickupHint, SoftTakeoverState};
use milkdrop_vj::playlists::{CollectionFilter, PlaylistStore, SceneEntry};
use milkdrop_vj::preset_browser::{PresetEntry, ScanStatus, WeightFilter};
use milkdrop_vj::preset_meta::{ComplexityTier, PresetComplexity};
use milkdrop_vj::thumbnails::ThumbnailUiCache;

/// Thresholds for per-deck rolling GPU render time (`ms`) warnings (provisional, laptop-limited).
pub const DECK_MS_WARN: f64 = 6.0;
pub const DECK_MS_ALERT: f64 = 10.0;

/// Thresholds for highlighting the Status Strip's `Last load` stall readout (Risk 8).
pub const LOAD_STALL_WARN_MS: f64 = 16.7;
pub const LOAD_STALL_ALERT_MS: f64 = 33.3;

/// Seconds a protected on-air/mixed load button stays armed (`[CONFIRM?]`) before disarming.
const LOAD_CONFIRM_WINDOW: Duration = Duration::from_secs(3);
/// Duration for inline status notices (such as Load Safety guard messages).
const TOAST_DURATION: Duration = Duration::from_millis(3500);

// Brutalist monochrome terminal palette inspired by nx1.info:
// Pure #000000 ground, pure #FFFFFF ink, neutral greys, sharp 0pt corners,
// and raw semantic color strictly for live status/alert signals.
const BG_WINDOW: Color32 = Color32::BLACK; // #000000
const BG_PANEL: Color32 = Color32::BLACK; // #000000
const BG_CARD: Color32 = Color32::from_rgb(6, 6, 6);
const BG_ROW_ALT: Color32 = Color32::from_rgb(12, 12, 12);
const BG_SURFACE_HOVER: Color32 = Color32::from_rgb(24, 24, 24);
const BORDER_SUBTLE: Color32 = Color32::from_rgb(56, 56, 56);
const BORDER_STRONG: Color32 = Color32::from_rgb(130, 130, 130);
const TEXT_PRIMARY: Color32 = Color32::WHITE;
#[allow(dead_code)]
const TEXT_SECONDARY: Color32 = Color32::from_rgb(211, 211, 211); // #D3D3D3 (nx1.info visited)
const TEXT_MUTED: Color32 = Color32::from_rgb(142, 142, 142);

const ACCENT_DECK_A: Color32 = Color32::from_rgb(0, 229, 255); // Crisp terminal cyan keyline
const ACCENT_DECK_B: Color32 = Color32::from_rgb(255, 196, 0); // Crisp terminal amber keyline
const COLOR_OK: Color32 = Color32::from_rgb(0, 224, 96); // Raw terminal green
const COLOR_WARN: Color32 = Color32::from_rgb(255, 220, 0); // Raw terminal yellow
const COLOR_ALERT: Color32 = Color32::from_rgb(255, 51, 51); // Raw terminal red

/// Tracks two-step `[CONFIRM?]` arming for protected on-air/mixed load buttons (Load Safety).
#[derive(Default)]
pub struct LoadGuardState {
    armed_target: Option<String>,
    armed_at: Option<Instant>,
}

impl LoadGuardState {
    pub fn expire_if_needed(&mut self) {
        if let Some(t) = self.armed_at {
            if t.elapsed() >= LOAD_CONFIRM_WINDOW {
                self.armed_target = None;
                self.armed_at = None;
            }
        }
    }

    pub fn is_armed(&self, target: &str) -> bool {
        self.armed_target.as_deref() == Some(target)
            && self
                .armed_at
                .map(|t| t.elapsed() < LOAD_CONFIRM_WINDOW)
                .unwrap_or(false)
    }

    pub fn click_load(&mut self, target: &str, air_state: DeckAirState) -> bool {
        if !air_state.is_protected() {
            self.disarm();
            return true;
        }
        if self.is_armed(target) {
            self.disarm();
            true
        } else {
            self.armed_target = Some(target.to_string());
            self.armed_at = Some(Instant::now());
            false
        }
    }

    pub fn disarm(&mut self) {
        self.armed_target = None;
        self.armed_at = None;
    }
}

/// Top-bar hardware/system actions emitted by UI widgets and executed cleanly by `main.rs`.
#[derive(Debug, Clone)]
pub enum TopBarAction {
    SetAudioSourceLive(bool),
    SelectAudioDevice {
        /// `None` = Windows System Default; `Some(id)` = specific active endpoint ID.
        device_id: Option<String>,
        label: String,
    },
    RefreshAudioDevices,
    ReconnectAudio,
    ToggleDeckResolution,
    EnterBrowseMode,
    OpenProjector(ProjectorTarget),
    CloseProjector,
    RefreshMonitors,
    MidiSelectAuto,
    MidiSelectPort(String),
    MidiDisconnect,
    MidiRefreshPorts,
    MidiSetLedsEnabled(bool),
}

/// Active tab inside the `Keys & MIDI Mappings (mappings.json)` modal.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum MappingsModalTab {
    #[default]
    Keyboard,
    Midi,
}

/// MIDI mapping table mutations emitted by the MIDI Learn tab and saved to `mappings.json`.
#[derive(Debug, Clone)]
pub enum MidiMappingAction {
    LoadLcxlDefaults,
    AddTargetAndLearn {
        target: String,
        mode: MappingMode,
        steps: Option<usize>,
    },
    Delete(usize),
}

/// User curation actions emitted by UI widgets and persisted to `playlists.json` by `main.rs`.
#[derive(Debug, Clone)]
pub enum PlaylistAction {
    ToggleFavorite {
        rel_path: String,
        display_name: String,
    },
    RestoreFavorite {
        rel_path: String,
        display_name: String,
    },
    ToggleInPlaylist {
        playlist_name: String,
        rel_path: String,
        display_name: String,
    },
    MoveInPlaylist {
        playlist_name: String,
        rel_path: String,
        delta: isize,
    },
    RemoveFromPlaylist {
        playlist_name: String,
        rel_path: String,
    },
    CreatePlaylist {
        name: String,
        also_add: Option<(String, String)>,
    },
    RenamePlaylist {
        idx: usize,
        new_name: String,
    },
    DeletePlaylist {
        idx: usize,
    },
    HidePreset {
        rel_path: String,
        display_name: String,
    },
    UnhidePreset {
        rel_path: String,
        display_name: String,
    },
}

/// Hot-Preset Bank assignment/clear actions emitted by Deck A/B pads and saved to `hot_banks.json`.
#[derive(Debug, Clone)]
pub enum HotBankAction {
    Assign {
        is_deck_a: bool,
        slot: usize,
        rel_path: String,
        display_name: String,
    },
    Clear {
        is_deck_a: bool,
        slot: usize,
    },
}

/// Minimum pointer travel (logical points) before a row press becomes a drag-to-deck gesture.
const PRESET_DRAG_THRESHOLD_PT: f32 = 6.0;

/// Active mouse drag from a Preset Browser row toward Deck A or Deck B (Stage 5B).
#[derive(Debug, Clone)]
pub struct PresetDragState {
    pub rel_path: String,
    pub display_name: String,
    pub origin: egui::Pos2,
    pub last_pos: egui::Pos2,
    /// Becomes `true` once pointer travel reaches `>= 6.0 pt` (keeps normal row clicks clean).
    pub active: bool,
}

/// Direct deck-load action emitted when a user drops a dragged Browser preset onto Deck A or Deck B.
#[derive(Debug, Clone)]
pub struct PresetDropAction {
    pub is_deck_a: bool,
    pub rel_path: String,
    pub display_name: String,
    pub hard_cut: bool,
}

/// Matched Deck A + Deck B Scene actions emitted by the UI and handled safely by `main.rs` (Section 14).
#[derive(Debug, Clone)]
pub enum SceneAction {
    Save {
        name: String,
        include_blend: bool,
        include_levels: bool,
        include_fx1: bool,
        include_fx2: bool,
        playlist_names: Vec<String>,
    },
    Recall(usize),
    CommitPending,
    CancelPending,
    Delete(usize),
    ToggleInPlaylist {
        scene_idx: usize,
        playlist_name: String,
    },
}

/// Read-only summary of a queued (pending) Scene shown in the floating overlay banner.
#[derive(Debug, Clone)]
pub struct PendingSceneSummary {
    pub scene_name: String,
    pub queue_a: bool,
    pub queue_b: bool,
    pub queue_options: bool,
    pub deck_a_name: String,
    pub deck_b_name: String,
    pub has_blend: bool,
    pub has_levels: bool,
    pub has_fx1: bool,
    pub has_fx2: bool,
}

/// Interactive focus, selection, filter, playlist, and key-remapping modal state.
#[derive(Default)]
pub struct UiInteractionState {
    /// Highlighted row index inside the currently filtered Preset Browser list (`Up`/`Down` or click).
    pub selected_preset_idx: usize,
    /// True after Up/Down moved selection so the virtualized scroll area scrolls the row into view.
    pub scroll_to_selected: bool,
    /// Live search query text (case-insensitive multi-term match against preset name and folder).
    pub search_query: String,
    /// Active estimated-load (`Weight:`) filter pill (`All`, `Light`, `Med`, `Heavy`).
    pub weight_filter: WeightFilter,
    /// Optional folder filter (`None` = All folders).
    pub folder_filter: Option<String>,
    /// Active collection view (`All`, `Favorites`, `Scenes`, or a specific curated playlist).
    pub collection_filter: CollectionFilter,
    /// When `true`, presets manually hidden by the user are revealed in the browser with `Unhide`.
    pub show_hidden: bool,
    /// Last manually hidden preset `(rel_path, display_name, at)` powering the Status Strip `Undo` button.
    undo_hide: Option<(String, String, Instant)>,
    /// Last removed favorite `(rel_path, display_name, at)` powering the Status Strip `Undo Unfav` button.
    undo_unfav: Option<(String, String, Instant)>,
    /// Set when the user clicks `Rescan` in the Preset Browser toolbar.
    pub request_rescan: bool,
    /// True while the Search `TextEdit` has keyboard focus (pauses performance shortcuts).
    pub search_focused: bool,
    /// Set by `/` key to focus the Search box on the next UI frame.
    pub request_focus_search: bool,
    /// Set by `Esc` or `Enter` in Typing Mode to return focus cleanly to performance keys.
    pub request_blur_search: bool,
    /// True while the `Keys & MIDI Mappings (mappings.json)` modal is open.
    pub keys_modal_open: bool,
    /// Active tab (`Keyboard` or `MIDI Learn`) inside the Keys & MIDI modal.
    pub mappings_tab: MappingsModalTab,
    /// Index in `bus.mappings.keyboard` currently capturing a replacement key press.
    pub remapping_idx: Option<usize>,
    /// Index in `bus.mappings.midi` currently capturing an incoming MIDI control (`MIDI Learn`).
    pub midi_learning_idx: Option<usize>,
    /// Status text shown inside the Keys & MIDI modal (save confirmation or conflict warning).
    pub remap_feedback: Option<String>,
    /// Set when the user clicks `Reset Keyboard Defaults` in the Keys modal.
    pub request_reset_defaults: bool,
    /// Queued MIDI mapping table edits handled and saved to `mappings.json` by `main.rs`.
    pub midi_mapping_actions: Vec<MidiMappingAction>,
    /// True while the `Curated Playlists (playlists.json)` manager modal is open.
    pub playlists_modal_open: bool,
    /// Text buffer for creating a new playlist inside the Playlists modal.
    pub new_playlist_name: String,
    /// Optional `(rel_path, display_name)` queued to be added automatically when creating a new playlist.
    pub pending_add_on_create: Option<(String, String)>,
    /// Playlist index currently being renamed inside the Playlists modal.
    pub renaming_playlist_idx: Option<usize>,
    /// Draft text while renaming a playlist.
    pub rename_playlist_draft: String,
    /// 2-click delete confirmation `(playlist_idx, armed_at)` inside the Playlists modal.
    pub armed_delete_playlist: Option<(usize, Instant)>,
    /// Status text shown inside the Playlists modal.
    pub playlist_modal_feedback: Option<String>,
    /// Queued favorite/playlist mutations handled and saved by `main.rs`.
    pub playlist_actions: Vec<PlaylistAction>,
    /// Queued Hot-Preset Bank assign/clear mutations handled and saved to `hot_banks.json`.
    pub hot_bank_actions: Vec<HotBankAction>,
    /// Highlighted row index inside the `Scenes` collection tab (`Up`/`Down` or click).
    pub selected_scene_idx: usize,
    /// True while the `Save Scene (playlists.json)` modal is open (pauses live performance keys).
    pub save_scene_modal_open: bool,
    /// Draft scene name inside the Save Scene modal.
    pub save_scene_name: String,
    /// Optional audience-visible Save Scene toggles (ALL default `false` when opening the modal).
    pub save_scene_inc_blend: bool,
    pub save_scene_inc_levels: bool,
    pub save_scene_inc_fx1: bool,
    pub save_scene_inc_fx2: bool,
    /// Optional playlist tags ticked inside the Save Scene modal.
    pub save_scene_playlists: Vec<String>,
    /// Inline validation / error feedback shown inside the Save Scene modal.
    pub save_scene_feedback: Option<String>,
    /// 2-click delete confirmation `(scene_idx, armed_at)` inside the Scenes browser list.
    pub armed_delete_scene: Option<(usize, Instant)>,
    /// Queued Scene save/recall/commit/cancel/delete actions handled by `main.rs`.
    pub scene_actions: Vec<SceneAction>,
    /// Active browser-row drag toward Deck A or Deck B (Stage 5B).
    pub dragging_preset: Option<PresetDragState>,
    /// Direct preset drop actions (no Load Safety confirmation; deliberate drag-to-deck gesture).
    pub drop_actions: Vec<PresetDropAction>,
    /// Queued Top Bar hardware/audio/resolution actions handled cleanly by `main.rs`.
    pub top_bar_actions: Vec<TopBarAction>,
    /// Set when the user clicks `x` next to the Tap Tempo BPM pill to clear BPM/Auto-Pulse.
    pub request_clear_tempo: bool,
    /// True while the user is holding the mouse button down on `FX2 HIT [Z]` in momentary `HLD` mode.
    pub fx_hit_mouse_held: bool,
    /// Temporary inline warning/notice shown in the Status Strip (e.g. Load Safety messages).
    toast: Option<(String, Instant)>,
    /// Measured logical-point layout snapshot captured each frame for real-run layout verification.
    pub last_layout_report: Option<String>,
}

impl UiInteractionState {
    /// Returns `true` whenever any blocking modal dialog is currently open.
    pub fn any_modal_open(&self) -> bool {
        self.keys_modal_open || self.playlists_modal_open || self.save_scene_modal_open
    }

    /// Returns `true` whenever live performance keyboard shortcuts must be paused.
    #[allow(dead_code)]
    pub fn performance_keys_paused(&self) -> bool {
        self.search_focused || self.any_modal_open()
    }

    pub fn show_toast(&mut self, msg: impl Into<String>) {
        self.toast = Some((msg.into(), Instant::now()));
    }

    pub fn active_toast(&self) -> Option<&str> {
        let (msg, at) = self.toast.as_ref()?;
        if at.elapsed() < TOAST_DURATION {
            Some(msg.as_str())
        } else {
            None
        }
    }

    pub fn set_undo_hide(&mut self, rel_path: String, display_name: String) {
        self.undo_hide = Some((rel_path, display_name, Instant::now()));
    }

    pub fn clear_undo_hide(&mut self) {
        self.undo_hide = None;
    }

    pub fn active_undo_hide(&self) -> Option<(&str, &str)> {
        let (rel, name, at) = self.undo_hide.as_ref()?;
        if at.elapsed() < Duration::from_secs(8) {
            Some((rel.as_str(), name.as_str()))
        } else {
            None
        }
    }

    pub fn set_undo_unfav(&mut self, rel_path: String, display_name: String) {
        self.undo_unfav = Some((rel_path, display_name, Instant::now()));
    }

    pub fn clear_undo_unfav(&mut self) {
        self.undo_unfav = None;
    }

    pub fn active_undo_unfav(&self) -> Option<(&str, &str)> {
        let (rel, name, at) = self.undo_unfav.as_ref()?;
        if at.elapsed() < Duration::from_secs(15) {
            Some((rel.as_str(), name.as_str()))
        } else {
            None
        }
    }
}

/// High-level audio link state shown prominently in the Top Bar.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AudioBadgeState {
    Live,
    Test,
    Silence,
    MicBlocked,
    Switching,
    DeviceLost,
}

/// Summary of the most recent preset load for the Status Strip.
#[derive(Debug, Clone)]
pub struct LastLoadSummary {
    pub deck_label: String,
    pub preset_name: String,
    pub load_ms: f64,
    pub error: Option<String>,
}

/// Read-only per-deck snapshot passed into `draw_console_ui()` each frame.
pub struct DeckUiSnapshot<'a> {
    pub texture_id: TextureId,
    pub preset_name: &'a str,
    pub preset_path: &'a Path,
    /// Relative path under `presets/` for starring/playlists (`None` for `_bad_shader_test.milk`).
    pub preset_rel_path: Option<&'a str>,
    pub complexity: PresetComplexity,
    pub render_ms_avg: f64,
    pub blank: BlankDeckStatus,
}

/// All live readouts needed to draw one frame of the `2A-5` Control Console.
pub struct ConsoleUiState<'a> {
    pub audio_is_live: bool,
    pub audio_source_label: &'a str,
    pub audio_device_name: &'a str,
    pub audio_selected_device_id: Option<&'a str>,
    pub audio_devices: &'a [AudioDeviceInfo],
    pub audio_devices_refreshing: bool,
    pub audio_sample_rate: u32,
    pub audio_peak_db: f32,
    pub audio_raw_clip: bool,
    pub audio_post_over: bool,
    pub audio_state: AudioBadgeState,
    pub deck_res_label: &'a str,
    pub deck_is_1080p: bool,
    pub projector_active_label: Option<&'a str>,
    pub projector_renderer: Option<&'a str>,
    pub monitors: &'a [DisplayMonitorInfo],
    pub gpu_label: &'a str,
    pub gpu_is_intel: bool,
    pub global_fps: f64,
    pub gl_errors: u64,
    pub blank_check_avg_us: f64,
    pub mappings_status: &'a str,
    pub last_load: Option<&'a LastLoadSummary>,
    pub master_texture_id: TextureId,
    pub blackout_alpha: f32,
    pub beat_bpm: Option<f64>,
    pub beat_flash: f32,
    pub deck_a: DeckUiSnapshot<'a>,
    pub deck_b: DeckUiSnapshot<'a>,
    pub all_presets: &'a [PresetEntry],
    pub filtered_indices: &'a [usize],
    pub folders: &'a [String],
    pub scan_status: &'a ScanStatus,
    pub playlists: &'a PlaylistStore,
    pub hot_banks: &'a HotBankStore,
    pub midi_state: &'a MidiConnectionState,
    pub midi_led_state: &'a MidiLedState,
    pub midi_leds_enabled: bool,
    pub midi_ports: &'a [String],
    pub midi_selected_port: Option<&'a str>,
    pub midi_last_seen_channel: Option<u8>,
    pub midi_last_seen_badge: Option<&'a str>,
    pub midi_force_held: bool,
    pub midi_pickup_hint: Option<&'a PickupHint>,
    pub soft_takeover: &'a SoftTakeoverState,
    pub pending_scene: Option<&'a PendingSceneSummary>,
    pub scene_glide_active: bool,
}

/// Applies the brutalist monochrome terminal theme inspired by nx1.info:
/// pure black surfaces, sharp 0pt corners, zero shadows, 1px hairline borders,
/// inverse-video active press states, and 100% monospace typography.
pub fn apply_dark_venue_style(ctx: &egui::Context) {
    let mut visuals = egui::Visuals::dark();
    visuals.window_fill = BG_WINDOW;
    visuals.panel_fill = BG_PANEL;
    visuals.extreme_bg_color = Color32::BLACK;
    visuals.faint_bg_color = BG_CARD;
    visuals.override_text_color = Some(TEXT_PRIMARY);
    visuals.window_corner_radius = CornerRadius::ZERO;
    visuals.menu_corner_radius = CornerRadius::ZERO;
    visuals.window_shadow = egui::Shadow::NONE;
    visuals.popup_shadow = egui::Shadow::NONE;
    visuals.selection.bg_fill = Color32::from_rgb(38, 38, 38);
    visuals.selection.stroke = Stroke::new(1.0, Color32::WHITE);

    // Noninteractive (labels, rules, static containers)
    visuals.widgets.noninteractive.bg_fill = Color32::BLACK;
    visuals.widgets.noninteractive.weak_bg_fill = Color32::BLACK;
    visuals.widgets.noninteractive.bg_stroke = Stroke::new(1.0, BORDER_SUBTLE);
    visuals.widgets.noninteractive.fg_stroke = Stroke::new(1.0, TEXT_PRIMARY);
    visuals.widgets.noninteractive.corner_radius = CornerRadius::ZERO;

    // Inactive (flat black bordered buttons)
    visuals.widgets.inactive.bg_fill = Color32::BLACK;
    visuals.widgets.inactive.weak_bg_fill = Color32::BLACK;
    visuals.widgets.inactive.bg_stroke = Stroke::new(1.0, BORDER_SUBTLE);
    visuals.widgets.inactive.fg_stroke = Stroke::new(1.0, TEXT_SECONDARY);
    visuals.widgets.inactive.corner_radius = CornerRadius::ZERO;

    // Hovered (subtle lift + crisp white border)
    visuals.widgets.hovered.bg_fill = BG_SURFACE_HOVER;
    visuals.widgets.hovered.weak_bg_fill = BG_SURFACE_HOVER;
    visuals.widgets.hovered.bg_stroke = Stroke::new(1.0, Color32::WHITE);
    visuals.widgets.hovered.fg_stroke = Stroke::new(1.0, Color32::WHITE);
    visuals.widgets.hovered.corner_radius = CornerRadius::ZERO;

    // Active (keep fg_stroke white because egui's Visuals::strong_text_color() reads it!)
    visuals.widgets.active.bg_fill = Color32::from_rgb(48, 48, 48);
    visuals.widgets.active.weak_bg_fill = Color32::from_rgb(48, 48, 48);
    visuals.widgets.active.bg_stroke = Stroke::new(1.5, Color32::WHITE);
    visuals.widgets.active.fg_stroke = Stroke::new(1.0, Color32::WHITE);
    visuals.widgets.active.corner_radius = CornerRadius::ZERO;

    // Open (dropdowns / menus)
    visuals.widgets.open.bg_fill = BG_SURFACE_HOVER;
    visuals.widgets.open.weak_bg_fill = BG_SURFACE_HOVER;
    visuals.widgets.open.bg_stroke = Stroke::new(1.0, Color32::WHITE);
    visuals.widgets.open.fg_stroke = Stroke::new(1.0, Color32::WHITE);
    visuals.widgets.open.corner_radius = CornerRadius::ZERO;

    ctx.set_visuals(visuals);

    let mut style = (*ctx.global_style()).clone();
    style.text_styles.insert(TextStyle::Body, FontId::monospace(13.5));
    style
        .text_styles
        .insert(TextStyle::Button, FontId::monospace(13.0));
    style
        .text_styles
        .insert(TextStyle::Heading, FontId::monospace(17.0));
    style
        .text_styles
        .insert(TextStyle::Monospace, FontId::monospace(13.0));
    style
        .text_styles
        .insert(TextStyle::Small, FontId::monospace(11.5));
    style.spacing.item_spacing = Vec2::new(7.0, 5.0);
    ctx.set_global_style(style);
}

/// Draws the entire Milestone 2 (`2A-3`) console inside `ui` (`egui 0.37` root `Ui`).
pub fn draw_console_ui(
    ui: &mut egui::Ui,
    state: &ConsoleUiState<'_>,
    bus: &mut ControlBus,
    load_guard: &mut LoadGuardState,
    interact: &mut UiInteractionState,
    thumbs: &mut ThumbnailUiCache,
) {
    load_guard.expire_if_needed();

    let window_rect = ui.ctx().content_rect();
    let window_w = window_rect.width().max(1280.0);
    let window_h = window_rect.height().max(720.0);
    let stage_h = (window_h * 0.40).clamp(312.0, 440.0);
    let shift_held = ui.input(|i| i.modifiers.shift);
    let mut stage_report = String::new();
    let mut browser_h = 0.0_f32;
    let mut deck_a_drop_rect = Rect::NOTHING;
    let mut deck_b_drop_rect = Rect::NOTHING;

    // Derive ON-AIR / MIXED / CUE live states strictly from independent Control Bus deck levels.
    let level_a = bus.get(param::DECK_A_LEVEL);
    let level_b = bus.get(param::DECK_B_LEVEL);
    let air_a = DeckAirState::from_levels(level_a, level_b);
    let air_b = DeckAirState::from_levels(level_b, level_a);

    // 1. TOP BAR — fixed 56 pt height.
    egui::Panel::top("top_bar")
        .exact_size(56.0)
        .frame(
            Frame::new()
                .fill(BG_PANEL)
                .inner_margin(Margin::symmetric(12, 8))
                .stroke(Stroke::new(1.0, BORDER_SUBTLE)),
        )
        .show(ui, |ui| {
            draw_top_bar(ui, state, bus, interact);
        });

    // 2. BOTTOM STATUS STRIP — fixed 28 pt height.
    egui::Panel::bottom("status_strip")
        .exact_size(28.0)
        .frame(
            Frame::new()
                .fill(BG_WINDOW)
                .inner_margin(Margin::symmetric(12, 4))
                .stroke(Stroke::new(1.0, BORDER_SUBTLE)),
        )
        .show(ui, |ui| {
            draw_status_strip(ui, state, interact);
        });

    // 2b. LIVE GPU EFFECT RACKS BAR (Stage 6B: Symmetric Rotary FX1 Color & Light + FX2 Optics & Trails)
    // Auto-fit height (no hard clip so text never cuts off at any resolution or Windows DPI scale),
    // positioned directly below the Top Bar and above the Deck/Master video previews.
    egui::Panel::top("fx_racks_bar")
        .resizable(false)
        .frame(
            Frame::new()
                .fill(BG_PANEL)
                .inner_margin(Margin::symmetric(12, 3))
                .stroke(Stroke::new(1.0, BORDER_SUBTLE)),
        )
        .show(ui, |ui| {
            draw_fx_racks_bar(ui, bus, state.soft_takeover, shift_held, interact);
        });

    // 3. VISUAL STAGE — 3 columns (Deck A | Live Master Mixer | Deck B).
    egui::Panel::top("visual_stage")
        .exact_size(stage_h)
        .frame(
            Frame::new()
                .fill(BG_WINDOW)
                .inner_margin(Margin::symmetric(10, 6)),
        )
        .show(ui, |ui| {
            let deck_card_inner_h = (stage_h - 28.0).max(260.0);
            let preview_h_from_stage = (stage_h - 142.0).max(150.0);
            let selected_browser_preset: Option<(&str, &str)> = state
                .filtered_indices
                .get(interact.selected_preset_idx)
                .and_then(|&idx| state.all_presets.get(idx))
                .map(|e| (e.rel_path.as_str(), e.display_name.as_str()));
            ui.columns(3, |cols| {
                let col_w = cols[0].available_width();
                let deck_a_rect = draw_deck_column(
                    &mut cols[0],
                    true,
                    "DECK A",
                    ACCENT_DECK_A,
                    air_a,
                    &state.deck_a,
                    state.playlists,
                    state.hot_banks,
                    selected_browser_preset,
                    deck_card_inner_h,
                    bus,
                    load_guard,
                    interact,
                    param::DECK_A_LEVEL,
                    param::DECK_A_PREV_PRESET,
                    param::DECK_A_NEXT_PRESET,
                    param::DECK_A_TRANSITION_SMOOTH,
                    Some(param::DECK_A_TEST_BLANK),
                    DeckEqParamNames {
                        bass: param::DECK_A_EQ_BASS,
                        mid: param::DECK_A_EQ_MID,
                        treble: param::DECK_A_EQ_TREBLE,
                        bass_kill: param::DECK_A_EQ_BASS_KILL,
                        mid_kill: param::DECK_A_EQ_MID_KILL,
                        treble_kill: param::DECK_A_EQ_TREBLE_KILL,
                    },
                    shift_held,
                    state.soft_takeover,
                );
                let master_rect = draw_master_mixer_column(
                    &mut cols[1],
                    state.master_texture_id,
                    state.blackout_alpha,
                    state.beat_bpm,
                    state.beat_flash,
                    preview_h_from_stage,
                    bus,
                    interact,
                    state.soft_takeover,
                );
                let deck_b_rect = draw_deck_column(
                    &mut cols[2],
                    false,
                    "DECK B",
                    ACCENT_DECK_B,
                    air_b,
                    &state.deck_b,
                    state.playlists,
                    state.hot_banks,
                    selected_browser_preset,
                    deck_card_inner_h,
                    bus,
                    load_guard,
                    interact,
                    param::DECK_B_LEVEL,
                    param::DECK_B_PREV_PRESET,
                    param::DECK_B_NEXT_PRESET,
                    param::DECK_B_TRANSITION_SMOOTH,
                    None,
                    DeckEqParamNames {
                        bass: param::DECK_B_EQ_BASS,
                        mid: param::DECK_B_EQ_MID,
                        treble: param::DECK_B_EQ_TREBLE,
                        bass_kill: param::DECK_B_EQ_BASS_KILL,
                        mid_kill: param::DECK_B_EQ_MID_KILL,
                        treble_kill: param::DECK_B_EQ_TREBLE_KILL,
                    },
                    shift_held,
                    state.soft_takeover,
                );
                deck_a_drop_rect = deck_a_rect;
                deck_b_drop_rect = deck_b_rect;
                stage_report = format!(
                    "col_w={col_w:.1}pt | deck_a={:.1}x{:.1}pt | master={:.1}x{:.1}pt | deck_b={:.1}x{:.1}pt | stage_cap={stage_h:.1}pt",
                    deck_a_rect.width(),
                    deck_a_rect.height(),
                    master_rect.width(),
                    master_rect.height(),
                    deck_b_rect.width(),
                    deck_b_rect.height(),
                );
            });
        });

    // 4. CONDITIONAL 30 pt AMBER TYPING BANNER — shown ONLY while Search box has focus.
    if interact.search_focused {
        egui::Panel::top("typing_mode_banner")
            .exact_size(30.0)
            .frame(
                Frame::new()
                    .fill(COLOR_WARN)
                    .inner_margin(Margin::symmetric(12, 4)),
            )
            .show(ui, |ui| {
                ui.horizontal_centered(|ui| {
                    ui.label(
                        RichText::new(
                            "KEYS PAUSED — TYPING IN SEARCH   (Press Esc to resume live keys; Enter exits search first; Up/Down still select list rows)",
                        )
                        .font(FontId::monospace(13.5))
                        .strong()
                        .color(Color32::BLACK),
                    );
                });
            });
    }

    // 5. PRESET BROWSER — CentralPanel fills 100% of remaining vertical space.
    egui::CentralPanel::default()
        .frame(
            Frame::new()
                .fill(BG_PANEL)
                .inner_margin(Margin::symmetric(12, 8))
                .stroke(Stroke::new(1.0, BORDER_SUBTLE)),
        )
        .show(ui, |ui| {
            browser_h = ui.available_height();
            draw_browser_panel(
                ui,
                state,
                air_a,
                air_b,
                shift_held,
                bus,
                load_guard,
                interact,
                thumbs,
            );
        });

    let ppp = ui.ctx().pixels_per_point();
    interact.last_layout_report = Some(format!(
        "window={window_w:.0}x{window_h:.0}pt (ppp={ppp:.2}) | {stage_report} | browser_h={browser_h:.1}pt"
    ));

    // 6. IN-APP REMAPPABLE KEYS & MIDI LEARN MODAL (`mappings.json`).
    if interact.keys_modal_open {
        draw_keys_modal(ui.ctx(), state, bus, interact);
    }

    // 7. IN-APP CURATED PLAYLISTS MANAGER MODAL (`playlists.json`).
    if interact.playlists_modal_open {
        draw_playlists_modal(ui.ctx(), state.playlists, interact);
    }

    // 8. SAVE SCENE MODAL (`playlists.json`, Section 14) — pauses live performance keys.
    if interact.save_scene_modal_open {
        draw_save_scene_modal(ui.ctx(), state, bus, interact);
    }

    // 9. ZERO-LAYOUT-SHIFT PENDING SCENE BANNER — floating overlay above Status Strip.
    if let Some(pending) = state.pending_scene {
        draw_pending_scene_overlay(ui.ctx(), pending, interact);
    }

    // 10. STAGE 5B DRAG-TO-DECK FOREGROUND OVERLAY — highlights Deck A / Deck B & floating pill.
    update_and_draw_preset_drag_overlay(
        ui.ctx(),
        deck_a_drop_rect,
        deck_b_drop_rect,
        shift_held,
        interact,
    );
}

/// Sweep geometry for Stage 6B FX rotary knobs.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum FxKnobSweep {
    /// Wide `315°` (`1.75 * PI`) sweep from `~6:45` to `~5:15` (sweeps cleanly past 5 & 7 o'clock).
    Wide315,
    /// Full continuous `360°` (`TAU`) wrapping spin starting at `12 o'clock` (`0°`), ideal for Hue.
    Full360Wrap,
}

/// How the active value arc is drawn around a Stage 6B FX rotary knob.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum FxKnobArcMode {
    Unipolar,
    Bipolar,
    CyclicFromNoon,
}

/// Converts a normalized FX knob value (`0.0..=1.0`) to screen-space angle in radians.
pub(crate) fn fx_knob_norm_to_angle_rad(norm: f32, sweep: FxKnobSweep) -> f32 {
    match sweep {
        FxKnobSweep::Wide315 => {
            let clamped = norm.clamp(0.0, 1.0);
            -std::f32::consts::FRAC_PI_2 + (clamped - 0.5) * (1.75 * std::f32::consts::PI)
        }
        FxKnobSweep::Full360Wrap => {
            let wrapped = norm.rem_euclid(1.0);
            -std::f32::consts::FRAC_PI_2 + wrapped * std::f32::consts::TAU
        }
    }
}

/// Applies vertical drag (`delta_y < 0` = drag up = increase, `delta_y > 0` = drag down = decrease).
pub(crate) fn apply_fx_knob_drag(
    current: f32,
    delta_y: f32,
    fine: bool,
    sweep: FxKnobSweep,
) -> f32 {
    let px_full_scale = if fine { 440.0 } else { 150.0 };
    let raw = current - delta_y / px_full_scale;
    match sweep {
        FxKnobSweep::Wide315 => raw.clamp(0.0, 1.0),
        FxKnobSweep::Full360Wrap => raw.rem_euclid(1.0),
    }
}

fn format_fx_route_summary(deck_a: bool, deck_b: bool, master: bool) -> String {
    let mut parts = Vec::with_capacity(3);
    if deck_a {
        parts.push("A");
    }
    if deck_b {
        parts.push("B");
    }
    if master {
        parts.push("M");
    }
    if parts.is_empty() {
        "OFF".to_string()
    } else {
        parts.join("+")
    }
}

/// Draws compact stacked `FX1`/`FX2` header + independently toggleable `[A] [B] [M]` routing pills.
fn draw_fx_route_block(
    ui: &mut egui::Ui,
    bus: &mut ControlBus,
    unit: u8,
    accent: Color32,
) {
    let (title, p_a, p_b, p_m, unit_desc) = if unit == 1 {
        (
            "FX1",
            param::MASTER_FX1_ROUTE_A,
            param::MASTER_FX1_ROUTE_B,
            param::MASTER_FX1_ROUTE_MASTER,
            "FX1 (Color & Light)",
        )
    } else {
        (
            "FX2",
            param::MASTER_FX2_ROUTE_A,
            param::MASTER_FX2_ROUTE_B,
            param::MASTER_FX2_ROUTE_MASTER,
            "FX2 (Optics & Trails)",
        )
    };
    let on_a = bus.get_bool(p_a);
    let on_b = bus.get_bool(p_b);
    let on_m = bus.get_bool(p_m);
    let any_on = on_a || on_b || on_m;

    ui.allocate_ui_with_layout(
        Vec2::new(68.0, 44.0),
        Layout::top_down(Align::Center),
        |ui| {
            ui.spacing_mut().item_spacing = Vec2::new(2.0, 2.0);
            ui.add_space(3.0);
            ui.label(
                RichText::new(title)
                    .font(FontId::monospace(11.5))
                    .strong()
                    .color(if any_on { accent } else { TEXT_MUTED }),
            )
            .on_hover_text(format!(
                "{unit_desc}: A, B, and M can be toggled independently and simultaneously."
            ));

            ui.horizontal(|ui| {
                ui.spacing_mut().item_spacing.x = 2.0;
                for (slot, active, tip) in [
                    (
                        'A',
                        on_a,
                        format!("Toggle {unit_desc} on Deck A (pre-fader; can combine with B and/or Master)"),
                    ),
                    (
                        'B',
                        on_b,
                        format!("Toggle {unit_desc} on Deck B (pre-fader; can combine with A and/or Master)"),
                    ),
                    (
                        'M',
                        on_m,
                        format!("Toggle {unit_desc} on Master Output (post-mix; can combine with A and/or B)"),
                    ),
                ] {
                    let btn = if active {
                        egui::Button::new(
                            RichText::new(slot.to_string())
                                .font(FontId::monospace(10.0))
                                .strong()
                                .color(Color32::BLACK),
                        )
                        .fill(accent)
                        .min_size(Vec2::new(19.0, 18.0))
                    } else {
                        egui::Button::new(
                            RichText::new(slot.to_string())
                                .font(FontId::monospace(10.0))
                                .color(TEXT_MUTED),
                        )
                        .min_size(Vec2::new(19.0, 18.0))
                    };
                    if ui.add(btn).on_hover_text(tip).clicked() {
                        bus.toggle_fx_route(unit, slot);
                    }
                }
            });
        },
    );
}

/// Draws compact `FX1` / `FX2` assign toggles inside a Deck or Master header (simultaneous A/B/M).
fn draw_header_fx_assign_buttons(
    ui: &mut egui::Ui,
    bus: &mut ControlBus,
    slot: char,
    active_fill: Color32,
    slot_label: &str,
) {
    let (p1, p2) = match slot {
        'A' => (param::MASTER_FX1_ROUTE_A, param::MASTER_FX2_ROUTE_A),
        'B' => (param::MASTER_FX1_ROUTE_B, param::MASTER_FX2_ROUTE_B),
        _ => (
            param::MASTER_FX1_ROUTE_MASTER,
            param::MASTER_FX2_ROUTE_MASTER,
        ),
    };
    ui.scope(|ui| {
        ui.spacing_mut().item_spacing.x = 2.0;
        for (unit, param_name, unit_name) in [
            (2_u8, p2, "FX2 (Optics & Trails)"),
            (1_u8, p1, "FX1 (Color & Light)"),
        ] {
            let active = bus.get_bool(param_name);
            let btn = if active {
                egui::Button::new(
                    RichText::new(format!("FX{unit}"))
                        .font(FontId::monospace(11.0))
                        .strong()
                        .color(Color32::BLACK),
                )
                .fill(active_fill)
            } else {
                egui::Button::new(
                    RichText::new(format!("FX{unit}"))
                        .font(FontId::monospace(11.0))
                        .color(TEXT_MUTED),
                )
            };
            if ui
                .add(btn)
                .on_hover_text(format!("Toggle {unit_name} on {slot_label} (independent of other routes)"))
                .clicked()
            {
                bus.toggle_fx_route(unit, slot);
            }
        }
    });
}

/// Draws one Stage 6B FX rotary knob (`32 pt` dial + label underneath) with MIDI Soft Takeover cue.
#[allow(clippy::too_many_arguments)]
fn draw_fx_knob(
    ui: &mut egui::Ui,
    label: &str,
    param_name: &str,
    default_val: f32,
    sweep: FxKnobSweep,
    arc_mode: FxKnobArcMode,
    accent: Color32,
    value_text: &str,
    tooltip: &str,
    bus: &mut ControlBus,
    soft_takeover: &SoftTakeoverState,
    shift_held: bool,
) {
    let knob_d = 30.0_f32;
    let col_w = 52.0_f32;
    let val = bus.get(param_name);

    ui.allocate_ui_with_layout(
        Vec2::new(col_w, 44.0),
        Layout::top_down(Align::Center),
        |ui| {
            ui.spacing_mut().item_spacing.y = 1.0;

            let (knob_rect, resp) =
                ui.allocate_exact_size(Vec2::splat(knob_d), egui::Sense::click_and_drag());

            if resp.double_clicked() {
                bus.set(param_name, default_val);
            } else if resp.dragged() {
                let dy = resp.drag_delta().y;
                if dy.abs() > 0.0 {
                    let next = apply_fx_knob_drag(val, dy, shift_held, sweep);
                    bus.set(param_name, next);
                }
            }

            let cur_val = bus.get(param_name);
            let center = knob_rect.center();
            let outer_r = knob_d * 0.5 - 1.0;
            let arc_r = outer_r - 1.5;
            let cap_r = outer_r - 4.0;
            let painter = ui.painter();

            // Outer recessed black bezel.
            painter.circle_filled(center, outer_r, Color32::BLACK);
            painter.circle_stroke(center, outer_r, Stroke::new(1.0, BORDER_SUBTLE));

            // Subtle background track arc showing travel range.
            let track_stroke = Stroke::new(1.6, Color32::from_rgb(36, 36, 36));
            match sweep {
                FxKnobSweep::Wide315 => {
                    let a0 = fx_knob_norm_to_angle_rad(0.0, sweep);
                    let a1 = fx_knob_norm_to_angle_rad(1.0, sweep);
                    let steps = 28usize;
                    let mut pts = Vec::with_capacity(steps + 1);
                    for i in 0..=steps {
                        let t = i as f32 / steps as f32;
                        let a = a0 + (a1 - a0) * t;
                        pts.push(egui::pos2(center.x + arc_r * a.cos(), center.y + arc_r * a.sin()));
                    }
                    painter.add(egui::Shape::line(pts, track_stroke));
                }
                FxKnobSweep::Full360Wrap => {
                    painter.circle_stroke(center, arc_r, track_stroke);
                }
            }

            // Crisp reference tick at 12 o'clock for bipolar & 360° wrapping knobs.
            if matches!(arc_mode, FxKnobArcMode::Bipolar | FxKnobArcMode::CyclicFromNoon) {
                painter.line_segment(
                    [
                        egui::pos2(center.x, center.y - outer_r - 1.0),
                        egui::pos2(center.x, center.y - outer_r + 2.5),
                    ],
                    Stroke::new(1.2, BORDER_STRONG),
                );
            }

            // Active value arc.
            let cur_angle = fx_knob_norm_to_angle_rad(cur_val, sweep);
            let is_moved = match arc_mode {
                FxKnobArcMode::Unipolar => cur_val > 0.008,
                FxKnobArcMode::Bipolar => (cur_val - 0.5).abs() > 0.012,
                FxKnobArcMode::CyclicFromNoon => cur_val > 0.004 && cur_val < 0.996,
            };

            if is_moved {
                let start_angle = match arc_mode {
                    FxKnobArcMode::Unipolar => fx_knob_norm_to_angle_rad(0.0, sweep),
                    FxKnobArcMode::Bipolar => -std::f32::consts::FRAC_PI_2,
                    FxKnobArcMode::CyclicFromNoon => -std::f32::consts::FRAC_PI_2,
                };
                let steps = 28usize;
                let mut pts = Vec::with_capacity(steps + 1);
                for i in 0..=steps {
                    let t = i as f32 / steps as f32;
                    let a = start_angle + (cur_angle - start_angle) * t;
                    pts.push(egui::pos2(center.x + arc_r * a.cos(), center.y + arc_r * a.sin()));
                }
                painter.add(egui::Shape::line(pts, Stroke::new(2.5, accent)));
            }

            // Inner matte dark-grey knob cap.
            let cap_fill = if resp.dragged() {
                Color32::from_rgb(52, 52, 52)
            } else if resp.hovered() {
                Color32::from_rgb(34, 34, 34)
            } else {
                Color32::from_rgb(16, 16, 16)
            };
            painter.circle_filled(center, cap_r, cap_fill);
            painter.circle_stroke(center, cap_r, Stroke::new(1.0, BORDER_STRONG));

            // Crisp radial pointer notch.
            let notch_col = if is_moved { accent } else { TEXT_SECONDARY };
            let notch_inner = cap_r * 0.28;
            let notch_outer = cap_r - 1.2;
            painter.line_segment(
                [
                    egui::pos2(
                        center.x + notch_inner * cur_angle.cos(),
                        center.y + notch_inner * cur_angle.sin(),
                    ),
                    egui::pos2(
                        center.x + notch_outer * cur_angle.cos(),
                        center.y + notch_outer * cur_angle.sin(),
                    ),
                ],
                Stroke::new(2.2, notch_col),
            );

            // Soft Takeover (MIDI Pickup) cue: amber outer ring + physical MIDI position dot.
            if let Some(hint) =
                soft_takeover.hint_for_target(param_name, cur_val, Duration::from_secs(3))
            {
                let phys_a = fx_knob_norm_to_angle_rad(hint.physical_norm, sweep);
                painter.circle_stroke(center, outer_r + 1.0, Stroke::new(1.4, COLOR_WARN));
                let dot_pos = egui::pos2(
                    center.x + arc_r * phys_a.cos(),
                    center.y + arc_r * phys_a.sin(),
                );
                painter.circle_filled(dot_pos, 2.8, COLOR_WARN);
            }

            resp.on_hover_text(format!(
                "{tooltip}\nCurrent: {value_text}\nDrag up/down (Shift = fine) | Double-click to reset."
            ));

            ui.label(
                RichText::new(label)
                    .font(FontId::monospace(10.0))
                    .color(if is_moved { TEXT_PRIMARY } else { TEXT_MUTED }),
            );
        },
    );
}

/// Stage `6B` compact auto-fit symmetric rotary-knob GPU Effect Racks bar (`FX1` + `FX2`)
/// plus live single-line numeric readout directly underneath.
fn draw_fx_racks_bar(
    ui: &mut egui::Ui,
    bus: &mut ControlBus,
    soft_takeover: &SoftTakeoverState,
    shift_held: bool,
    interact: &mut UiInteractionState,
) {
    let hint_invert = bus
        .mappings
        .hint_for_target(param::MASTER_FX_INVERT, MappingMode::Momentary);
    let hint_hit = bus
        .mappings
        .hint_for_target(param::MASTER_FX_HIT, MappingMode::Momentary);

    let fx1_a = bus.get_bool(param::MASTER_FX1_ROUTE_A);
    let fx1_b = bus.get_bool(param::MASTER_FX1_ROUTE_B);
    let fx1_m = bus.get_bool(param::MASTER_FX1_ROUTE_MASTER);
    let fx2_a = bus.get_bool(param::MASTER_FX2_ROUTE_A);
    let fx2_b = bus.get_bool(param::MASTER_FX2_ROUTE_B);
    let fx2_m = bus.get_bool(param::MASTER_FX2_ROUTE_MASTER);

    let color_invert = Color32::from_rgb(220, 0, 180);

    ui.vertical(|ui| {
        ui.spacing_mut().item_spacing.y = 2.0;

        // --- Row 1 (44 pt): Symmetric FX1 (3 knobs + INV/BLK) | FX2 (3 knobs + HIT/MODE) | RESET ---
        let avail_w = ui.available_width();
        let reset_reserve = 64.0;
        let half_w = ((avail_w - reset_reserve - 20.0) * 0.5).max(326.0);

        ui.allocate_ui_with_layout(
            Vec2::new(avail_w, 44.0),
            Layout::left_to_right(Align::Center),
            |ui| {
            ui.spacing_mut().item_spacing.x = 8.0;

            // --- LEFT HALF: FX1 (Color & Light) ---
            ui.allocate_ui_with_layout(
                Vec2::new(half_w, 44.0),
                Layout::left_to_right(Align::Center),
                |ui| {
                    ui.spacing_mut().item_spacing.x = 10.0;

                    draw_fx_route_block(ui, bus, 1, ACCENT_DECK_A);

                    let hue_val = bus.get(param::MASTER_FX_HUE);
                    let hue_deg = (hue_val * 360.0).round() as u32 % 360;
                    draw_fx_knob(
                        ui,
                        "HUE",
                        param::MASTER_FX_HUE,
                        0.0,
                        FxKnobSweep::Full360Wrap,
                        FxKnobArcMode::CyclicFromNoon,
                        ACCENT_DECK_A,
                        &format!("{hue_deg:>3}°"),
                        "Hue Shift (0°-359°, chroma-preserving HSV rotation, full continuous 360° spin)",
                        bus,
                        soft_takeover,
                        shift_held,
                    );

                    let col_val = bus.get(param::MASTER_FX_COLORIZE);
                    let col_pct = (col_val * 100.0).round() as u32;
                    draw_fx_knob(
                        ui,
                        "COL",
                        param::MASTER_FX_COLORIZE,
                        0.0,
                        FxKnobSweep::Wide315,
                        FxKnobArcMode::Unipolar,
                        ACCENT_DECK_A,
                        &format!("{col_pct:>3}%"),
                        "Colorize (0%-100% blacklight duotone anchored on Hue; #000000 shadows stay black)",
                        bus,
                        soft_takeover,
                        shift_held,
                    );

                    let vib_val = bus.get(param::MASTER_FX_VIBRANCE);
                    let vib_pct = ((vib_val - 0.5) * 200.0).round() as i32;
                    draw_fx_knob(
                        ui,
                        "VIB",
                        param::MASTER_FX_VIBRANCE,
                        0.5,
                        FxKnobSweep::Wide315,
                        FxKnobArcMode::Bipolar,
                        ACCENT_DECK_A,
                        &format!("{vib_pct:+4}%"),
                        "Vibrance / Black Crush (-100% dark mono | 0% neutral | +100% vivid + black-level crush)",
                        bus,
                        soft_takeover,
                        shift_held,
                    );

                    // INV [X] + BLK ON/OFF stack
                    ui.allocate_ui_with_layout(
                        Vec2::new(66.0, 44.0),
                        Layout::top_down(Align::Center),
                        |ui| {
                            ui.spacing_mut().item_spacing.y = 2.0;
                            ui.add_space(2.0);
                            let inv_on = bus.get_bool(param::MASTER_FX_INVERT);
                            let inv_lbl = format!("INV [{hint_invert}]");
                            let inv_btn = if inv_on {
                                egui::Button::new(
                                    RichText::new(inv_lbl)
                                        .font(FontId::monospace(10.0))
                                        .strong()
                                        .color(Color32::WHITE),
                                )
                                .fill(color_invert)
                                .min_size(Vec2::new(64.0, 20.0))
                            } else {
                                egui::Button::new(
                                    RichText::new(inv_lbl)
                                        .font(FontId::monospace(10.0))
                                        .color(TEXT_PRIMARY),
                                )
                                .min_size(Vec2::new(64.0, 20.0))
                            };
                            if ui
                                .add(inv_btn)
                                .on_hover_text(format!(
                                    "Color Invert. Click to latch, or hold [{hint_invert}] for momentary."
                                ))
                                .clicked()
                            {
                                bus.toggle(param::MASTER_FX_INVERT);
                            }

                            let dark_on = bus.get_bool(param::MASTER_FX_INVERT_DARK);
                            let dark_btn = if dark_on {
                                egui::Button::new(
                                    RichText::new("BLK ON")
                                        .font(FontId::monospace(9.5))
                                        .strong()
                                        .color(Color32::BLACK),
                                )
                                .fill(ACCENT_DECK_A)
                                .min_size(Vec2::new(64.0, 17.0))
                            } else {
                                egui::Button::new(
                                    RichText::new("BLK OFF")
                                        .font(FontId::monospace(9.5))
                                        .color(TEXT_MUTED),
                                )
                                .min_size(Vec2::new(64.0, 17.0))
                            };
                            if ui
                                .add(dark_btn)
                                .on_hover_text(
                                    "Black-Safe Invert: ON keeps #000000 void dark while inverting visible shapes; OFF = classic full negative.",
                                )
                                .clicked()
                            {
                                bus.toggle(param::MASTER_FX_INVERT_DARK);
                            }
                        },
                    );
                },
            );

            ui.separator();

            // --- RIGHT HALF: FX2 (Optics & Trails — exact 3-knob + 1-button symmetry) ---
            ui.allocate_ui_with_layout(
                Vec2::new(half_w, 44.0),
                Layout::left_to_right(Align::Center),
                |ui| {
                    ui.spacing_mut().item_spacing.x = 10.0;

                    draw_fx_route_block(ui, bus, 2, ACCENT_DECK_B);

                    let trl_val = bus.get(param::MASTER_FX_TRAILS);
                    let trl_pct = (trl_val * 100.0).round() as u32;
                    draw_fx_knob(
                        ui,
                        "TRL",
                        param::MASTER_FX_TRAILS,
                        0.0,
                        FxKnobSweep::Wide315,
                        FxKnobArcMode::Unipolar,
                        ACCENT_DECK_B,
                        &format!("{trl_pct:>3}%"),
                        "Feedback Trails (0%-100%, smooth decaying ghost trails over #000000)",
                        bus,
                        soft_takeover,
                        shift_held,
                    );

                    let rgb_val = bus.get(param::MASTER_FX_RGB_PRISM);
                    let rgb_pct = (rgb_val * 100.0).round() as u32;
                    draw_fx_knob(
                        ui,
                        "RGB",
                        param::MASTER_FX_RGB_PRISM,
                        0.0,
                        FxKnobSweep::Wide315,
                        FxKnobArcMode::Unipolar,
                        ACCENT_DECK_B,
                        &format!("{rgb_pct:>3}%"),
                        "RGB Prism (0%-100% radial chromatic aberration outward from screen center)",
                        bus,
                        soft_takeover,
                        shift_held,
                    );

                    let edg_val = bus.get(param::MASTER_FX_EDGE);
                    let edg_pct = (edg_val * 100.0).round() as u32;
                    draw_fx_knob(
                        ui,
                        "EDG",
                        param::MASTER_FX_EDGE,
                        0.0,
                        FxKnobSweep::Wide315,
                        FxKnobArcMode::Unipolar,
                        ACCENT_DECK_B,
                        &format!("{edg_pct:>3}%"),
                        "Blacklight Edge (0%-100% glowing color contour detection over #000000)",
                        bus,
                        soft_takeover,
                        shift_held,
                    );

                    // HIT [Z] + MODE HLD/LAT stack
                    ui.allocate_ui_with_layout(
                        Vec2::new(66.0, 44.0),
                        Layout::top_down(Align::Center),
                        |ui| {
                            ui.spacing_mut().item_spacing.y = 2.0;
                            ui.add_space(2.0);
                            let hit_on = bus.get_bool(param::MASTER_FX_HIT);
                            let hit_latch = bus.get_bool(param::MASTER_FX_HIT_LATCH);
                            let hit_lbl = format!("HIT [{hint_hit}]");
                            let hit_btn = if hit_on {
                                egui::Button::new(
                                    RichText::new(hit_lbl)
                                        .font(FontId::monospace(10.0))
                                        .strong()
                                        .color(Color32::BLACK),
                                )
                                .fill(ACCENT_DECK_B)
                                .min_size(Vec2::new(64.0, 20.0))
                            } else {
                                egui::Button::new(
                                    RichText::new(hit_lbl)
                                        .font(FontId::monospace(10.0))
                                        .color(TEXT_PRIMARY),
                                )
                                .min_size(Vec2::new(64.0, 20.0))
                            };
                            let hit_resp = ui.add(hit_btn).on_hover_text(format!(
                                "Glitch Slice + Prism Burst (dark-safe, zero white flash). Hold [{hint_hit}], or click ({}).",
                                if hit_latch { "latch mode" } else { "hold mode" }
                            ));
                            if hit_latch {
                                interact.fx_hit_mouse_held = false;
                                if hit_resp.clicked() {
                                    bus.toggle(param::MASTER_FX_HIT);
                                }
                            } else if hit_resp.is_pointer_button_down_on() {
                                interact.fx_hit_mouse_held = true;
                                bus.set(param::MASTER_FX_HIT, 1.0);
                            } else if interact.fx_hit_mouse_held {
                                interact.fx_hit_mouse_held = false;
                                bus.set(param::MASTER_FX_HIT, 0.0);
                            }

                            let mode_lbl = if hit_latch { "MODE LAT" } else { "MODE HLD" };
                            let mode_btn = if hit_latch {
                                egui::Button::new(
                                    RichText::new(mode_lbl)
                                        .font(FontId::monospace(9.5))
                                        .strong()
                                        .color(Color32::BLACK),
                                )
                                .fill(ACCENT_DECK_B)
                                .min_size(Vec2::new(64.0, 17.0))
                            } else {
                                egui::Button::new(
                                    RichText::new(mode_lbl)
                                        .font(FontId::monospace(9.5))
                                        .color(TEXT_MUTED),
                                )
                                .min_size(Vec2::new(64.0, 17.0))
                            };
                            if ui
                                .add(mode_btn)
                                .on_hover_text(
                                    "Switch HIT button click behavior: HLD (momentary while held) vs LAT (click to latch).",
                                )
                                .clicked()
                            {
                                bus.toggle(param::MASTER_FX_HIT_LATCH);
                                bus.set(param::MASTER_FX_HIT, 0.0);
                                interact.fx_hit_mouse_held = false;
                            }
                        },
                    );
                },
            );

            // Right-aligned compact RESET FX button.
            let hue_now = bus.get(param::MASTER_FX_HUE);
            let any_fx_active = (hue_now > 0.004 && hue_now < 0.996)
                || bus.get(param::MASTER_FX_COLORIZE) > 0.01
                || (bus.get(param::MASTER_FX_VIBRANCE) - 0.5).abs() > 0.015
                || bus.get_bool(param::MASTER_FX_INVERT)
                || bus.get(param::MASTER_FX_TRAILS) > 0.01
                || bus.get(param::MASTER_FX_RGB_PRISM) > 0.01
                || bus.get(param::MASTER_FX_EDGE) > 0.01
                || bus.get_bool(param::MASTER_FX_HIT);
            ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                let reset_btn = if any_fx_active {
                    egui::Button::new(
                        RichText::new("RESET")
                            .font(FontId::monospace(10.0))
                            .strong()
                            .color(Color32::BLACK),
                    )
                    .fill(COLOR_WARN)
                    .min_size(Vec2::new(54.0, 24.0))
                } else {
                    egui::Button::new(
                        RichText::new("RESET")
                            .font(FontId::monospace(10.0))
                            .color(TEXT_MUTED),
                    )
                    .min_size(Vec2::new(54.0, 24.0))
                };
                if ui
                    .add(reset_btn)
                    .on_hover_text("Reset all FX1 and FX2 knobs & buttons to neutral/off immediately")
                    .clicked()
                {
                    bus.set(param::MASTER_FX_HUE, 0.0);
                    bus.set(param::MASTER_FX_COLORIZE, 0.0);
                    bus.set(param::MASTER_FX_VIBRANCE, 0.5);
                    bus.set(param::MASTER_FX_INVERT, 0.0);
                    bus.set(param::MASTER_FX_TRAILS, 0.0);
                    bus.set(param::MASTER_FX_RGB_PRISM, 0.0);
                    bus.set(param::MASTER_FX_EDGE, 0.0);
                    bus.set(param::MASTER_FX_HIT, 0.0);
                    interact.fx_hit_mouse_held = false;
                }
            });
        });

        // --- Row 2 (15 pt): Compact single-line live numeric readout directly underneath ---
        let hue_deg = (bus.get(param::MASTER_FX_HUE) * 360.0).round() as u32 % 360;
        let col_pct = (bus.get(param::MASTER_FX_COLORIZE) * 100.0).round() as u32;
        let vib_pct = ((bus.get(param::MASTER_FX_VIBRANCE) - 0.5) * 200.0).round() as i32;
        let inv_on = bus.get_bool(param::MASTER_FX_INVERT);
        let dark_on = bus.get_bool(param::MASTER_FX_INVERT_DARK);
        let trl_pct = (bus.get(param::MASTER_FX_TRAILS) * 100.0).round() as u32;
        let rgb_pct = (bus.get(param::MASTER_FX_RGB_PRISM) * 100.0).round() as u32;
        let edg_pct = (bus.get(param::MASTER_FX_EDGE) * 100.0).round() as u32;
        let hit_on = bus.get_bool(param::MASTER_FX_HIT);

        let fx1_r = format_fx_route_summary(fx1_a, fx1_b, fx1_m);
        let fx2_r = format_fx_route_summary(fx2_a, fx2_b, fx2_m);
        let inv_txt = match (inv_on, dark_on) {
            (true, true) => "INV ON(BLK)",
            (true, false) => "INV ON(NEG)",
            (false, true) => "INV OFF(BLK)",
            (false, false) => "INV OFF(NEG)",
        };
        let hit_txt = if hit_on { "HIT ON" } else { "HIT OFF" };

        Frame::new()
            .fill(BG_CARD)
            .stroke(Stroke::new(1.0, BORDER_SUBTLE))
            .corner_radius(CornerRadius::ZERO)
            .inner_margin(Margin::symmetric(8, 2))
            .show(ui, |ui| {
                ui.set_width((avail_w - 18.0).max(600.0));
                ui.spacing_mut().interact_size.y = 13.0;
                ui.horizontal(|ui| {
                    ui.spacing_mut().item_spacing.x = 9.0;
                    ui.label(
                        RichText::new(format!("FX1[{fx1_r}]"))
                            .font(FontId::monospace(10.0))
                            .color(if fx1_a || fx1_b || fx1_m {
                                ACCENT_DECK_A
                            } else {
                                TEXT_MUTED
                            }),
                    );
                    ui.label(
                        RichText::new(format!("HUE {hue_deg:>3}°"))
                            .font(FontId::monospace(10.0))
                            .color(if hue_deg > 0 { ACCENT_DECK_A } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(format!("COL {col_pct:>3}%"))
                            .font(FontId::monospace(10.0))
                            .color(if col_pct > 0 { ACCENT_DECK_A } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(format!("VIB {vib_pct:+4}%"))
                            .font(FontId::monospace(10.0))
                            .color(if vib_pct != 0 { ACCENT_DECK_A } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(inv_txt)
                            .font(FontId::monospace(10.0))
                            .color(if inv_on { color_invert } else { TEXT_MUTED }),
                    );

                    ui.separator();

                    ui.label(
                        RichText::new(format!("FX2[{fx2_r}]"))
                            .font(FontId::monospace(10.0))
                            .color(if fx2_a || fx2_b || fx2_m {
                                ACCENT_DECK_B
                            } else {
                                TEXT_MUTED
                            }),
                    );
                    ui.label(
                        RichText::new(format!("TRL {trl_pct:>3}%"))
                            .font(FontId::monospace(10.0))
                            .color(if trl_pct > 0 { ACCENT_DECK_B } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(format!("RGB {rgb_pct:>3}%"))
                            .font(FontId::monospace(10.0))
                            .color(if rgb_pct > 0 { ACCENT_DECK_B } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(format!("EDG {edg_pct:>3}%"))
                            .font(FontId::monospace(10.0))
                            .color(if edg_pct > 0 { ACCENT_DECK_B } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(hit_txt)
                            .font(FontId::monospace(10.0))
                            .color(if hit_on { ACCENT_DECK_B } else { TEXT_MUTED }),
                    );
                });
            });
    });
}

fn draw_top_bar(
    ui: &mut egui::Ui,
    state: &ConsoleUiState<'_>,
    bus: &mut ControlBus,
    interact: &mut UiInteractionState,
) {
    ui.horizontal_centered(|ui| {
        ui.spacing_mut().item_spacing.x = 6.0;

        // 1. LIVE Audio Source Switch (`Live WASAPI` <-> `Test Audio`).
        egui::ComboBox::from_id_salt("top_audio_source")
            .selected_text(RichText::new(state.audio_source_label).strong())
            .width(102.0)
            .show_ui(ui, |ui| {
                if ui
                    .selectable_label(state.audio_is_live, "Live WASAPI")
                    .on_hover_text("Capture Windows system audio (Loopback) or Line-In / USB Input")
                    .clicked()
                    && !state.audio_is_live
                {
                    interact
                        .top_bar_actions
                        .push(TopBarAction::SetAudioSourceLive(true));
                }
                if ui
                    .selectable_label(!state.audio_is_live, "Test Audio")
                    .on_hover_text("Feed built-in synthetic beat + harmonic test signal (48 kHz)")
                    .clicked()
                    && state.audio_is_live
                {
                    interact
                        .top_bar_actions
                        .push(TopBarAction::SetAudioSourceLive(false));
                }
            });

        // 2. LIVE Unplug-Safe Audio Device Dropdown (Inputs + Output Loopbacks, non-blocking restart).
        let dev_short = truncate_chars(state.audio_device_name, 18);
        ui.add_enabled_ui(state.audio_is_live, |ui| {
            let combo_resp = egui::ComboBox::from_id_salt("top_audio_device")
                .selected_text(RichText::new(dev_short).strong())
                .width(156.0)
                .show_ui(ui, |ui| {
                    let is_sys_default = state.audio_selected_device_id.is_none();
                    if ui
                        .selectable_label(is_sys_default, "[Loopback] System Default (Windows)")
                        .on_hover_text("Capture whichever output device Windows uses by default")
                        .clicked()
                    {
                        interact
                            .top_bar_actions
                            .push(TopBarAction::SelectAudioDevice {
                                device_id: None,
                                label: "System Default".to_string(),
                            });
                    }

                    let inputs: Vec<&AudioDeviceInfo> = state
                        .audio_devices
                        .iter()
                        .filter(|d| d.kind == AudioDeviceKind::Input)
                        .collect();
                    let outputs: Vec<&AudioDeviceInfo> = state
                        .audio_devices
                        .iter()
                        .filter(|d| d.kind == AudioDeviceKind::OutputLoopback)
                        .collect();

                    ui.separator();
                    ui.label(
                        RichText::new("Inputs (Line-In / USB / Mic):")
                            .font(FontId::monospace(11.5))
                            .strong()
                            .color(ACCENT_DECK_A),
                    );
                    if inputs.is_empty() {
                        ui.label(
                            RichText::new("  (No active input devices detected)")
                                .color(TEXT_MUTED)
                                .font(FontId::monospace(11.5)),
                        );
                    } else {
                        for dev in inputs {
                            let selected =
                                state.audio_selected_device_id == Some(dev.id.as_str());
                            let label = if dev.is_default {
                                format!("[Input] {} [Default]", dev.name)
                            } else {
                                format!("[Input] {}", dev.name)
                            };
                            if ui.selectable_label(selected, label).clicked() {
                                interact
                                    .top_bar_actions
                                    .push(TopBarAction::SelectAudioDevice {
                                        device_id: Some(dev.id.clone()),
                                        label: format!("[Input] {}", dev.name),
                                    });
                            }
                        }
                    }

                    ui.separator();
                    ui.label(
                        RichText::new("Outputs (System Loopback):")
                            .font(FontId::monospace(11.5))
                            .strong()
                            .color(COLOR_OK),
                    );
                    if outputs.is_empty() {
                        ui.label(
                            RichText::new("  (No active output devices detected)")
                                .color(TEXT_MUTED)
                                .font(FontId::monospace(11.5)),
                        );
                    } else {
                        for dev in outputs {
                            let selected =
                                state.audio_selected_device_id == Some(dev.id.as_str());
                            let label = if dev.is_default {
                                format!("[Loopback] {} [Default]", dev.name)
                            } else {
                                format!("[Loopback] {}", dev.name)
                            };
                            if ui.selectable_label(selected, label).clicked() {
                                interact
                                    .top_bar_actions
                                    .push(TopBarAction::SelectAudioDevice {
                                        device_id: Some(dev.id.clone()),
                                        label: dev.name.clone(),
                                    });
                            }
                        }
                    }

                    ui.separator();
                    let refresh_label = if state.audio_devices_refreshing {
                        "Refreshing devices..."
                    } else {
                        "Refresh Devices"
                    };
                    if ui
                        .add_enabled(
                            !state.audio_devices_refreshing,
                            egui::Button::new(refresh_label),
                        )
                        .clicked()
                    {
                        interact
                            .top_bar_actions
                            .push(TopBarAction::RefreshAudioDevices);
                    }
                    if ui
                        .button("Reconnect Audio")
                        .on_hover_text("Restart WASAPI capture on the selected device")
                        .clicked()
                    {
                        interact
                            .top_bar_actions
                            .push(TopBarAction::ReconnectAudio);
                    }
                });

            // Opening the dropdown triggers a throttled background device-list refresh so newly
            // plugged or unplugged USB audio interfaces show up cleanly without stalling OpenGL.
            if combo_resp.response.clicked() {
                interact
                    .top_bar_actions
                    .push(TopBarAction::RefreshAudioDevices);
            }
        });

        // 3. Stage 4A Compact Input Trim Gain Slider (-24..+24 dB, double-click resets to 0 dB).
        let mut trim_norm = bus.get(param::AUDIO_INPUT_GAIN);
        let trim_db = input_gain_norm_to_db(trim_norm);
        ui.label(
            RichText::new(format!("{trim_db:+3.0}dB"))
                .font(FontId::monospace(12.0))
                .color(if trim_db.abs() > 0.4 {
                    ACCENT_DECK_A
                } else {
                    TEXT_MUTED
                }),
        )
        .on_hover_text(
            "Input Trim Gain (-24 dB to +24 dB, through Control Bus).\n\
             Adjusts waveform/spectrum level and very quiet inputs (speakers unchanged).\n\
             Double-click slider to reset to 0 dB.",
        );
        ui.spacing_mut().slider_width = 52.0;
        let trim_resp = ui
            .add(egui::Slider::new(&mut trim_norm, 0.0..=1.0).show_value(false))
            .on_hover_text(format!(
                "Input Trim Gain: {trim_db:+.1} dB (double-click to reset to 0.0 dB)"
            ));
        draw_slider_pickup_overlay(
            ui,
            &trim_resp,
            state.soft_takeover,
            param::AUDIO_INPUT_GAIN,
            trim_norm,
            0.0,
            1.0,
        );
        if slider_double_clicked(ui, &trim_resp) {
            bus.set(param::AUDIO_INPUT_GAIN, 0.5);
        } else if trim_resp.changed() {
            bus.set(param::AUDIO_INPUT_GAIN, trim_norm);
        }

        draw_peak_meter(ui, state.audio_peak_db);

        // Separate Pre-Gain Hardware `CLIP` (red) and Post-Gain Software `OVER` (amber) indicators.
        if state.audio_raw_clip {
            Frame::new()
                .fill(COLOR_ALERT)
                .corner_radius(CornerRadius::ZERO)
                .inner_margin(Margin::symmetric(5, 2))
                .show(ui, |ui| {
                    ui.label(
                        RichText::new("CLIP")
                            .font(FontId::monospace(11.5))
                            .strong()
                            .color(Color32::WHITE),
                    )
                    .on_hover_text(
                        "Hardware input is clipping BEFORE software Trim! Turn down your mixer/interface gain or Windows input level.",
                    );
                });
        } else if state.audio_post_over {
            Frame::new()
                .fill(COLOR_WARN)
                .corner_radius(CornerRadius::ZERO)
                .inner_margin(Margin::symmetric(5, 2))
                .show(ui, |ui| {
                    ui.label(
                        RichText::new("OVER")
                            .font(FontId::monospace(11.5))
                            .strong()
                            .color(Color32::BLACK),
                    )
                    .on_hover_text(
                        "Signal exceeded full scale AFTER software Trim. Lower the Trim slider.",
                    );
                });
        }

        draw_audio_status_pill(ui, state.audio_state);
        if matches!(
            state.audio_state,
            AudioBadgeState::DeviceLost | AudioBadgeState::MicBlocked
        ) {
            let retry_btn = egui::Button::new(
                RichText::new("Retry")
                    .strong()
                    .color(Color32::BLACK),
            )
            .fill(COLOR_WARN);
            if ui
                .add(retry_btn)
                .on_hover_text("Reconnect WASAPI capture (non-blocking)")
                .clicked()
            {
                interact
                    .top_bar_actions
                    .push(TopBarAction::ReconnectAudio);
            }
        }

        ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
            let (fps_bg, fps_fg) = if state.global_fps >= 55.0 {
                (Color32::BLACK, COLOR_OK)
            } else if state.global_fps >= 45.0 {
                (Color32::from_rgb(28, 22, 0), COLOR_WARN)
            } else {
                (Color32::from_rgb(120, 0, 0), Color32::WHITE)
            };
            Frame::new()
                .fill(fps_bg)
                .corner_radius(CornerRadius::ZERO)
                .inner_margin(Margin::symmetric(10, 4))
                .stroke(Stroke::new(1.0, fps_fg))
                .show(ui, |ui| {
                    ui.label(
                        RichText::new(format!("{:5.1} FPS", state.global_fps))
                            .font(FontId::monospace(20.0))
                            .strong()
                            .color(fps_fg),
                    );
                });

            let (gpu_bg, gpu_fg) = if state.gpu_is_intel {
                (COLOR_ALERT, Color32::WHITE)
            } else {
                (BG_CARD, COLOR_OK)
            };
            Frame::new()
                .fill(gpu_bg)
                .corner_radius(CornerRadius::ZERO)
                .inner_margin(Margin::symmetric(8, 4))
                .stroke(Stroke::new(1.0, gpu_fg))
                .show(ui, |ui| {
                    ui.label(
                        RichText::new(state.gpu_label)
                            .font(FontId::monospace(13.0))
                            .strong()
                            .color(gpu_fg),
                    );
                });

            // LIVE Stage 2A-3 + 4B-2 Keys & MIDI Learn modal toggle.
            let keys_btn = if interact.keys_modal_open {
                egui::Button::new(RichText::new("Keys").strong().color(Color32::BLACK))
                    .fill(ACCENT_DECK_A)
            } else {
                egui::Button::new("Keys")
            };
            if ui
                .add(keys_btn)
                .on_hover_text("View and remap keyboard shortcuts & MIDI Learn (saved to mappings.json)")
                .clicked()
            {
                interact.keys_modal_open = !interact.keys_modal_open;
                interact.remapping_idx = None;
                interact.midi_learning_idx = None;
            }

            // LIVE Stage 4B-2 Compact USB MIDI Controller status & port selector menu.
            let (midi_btn_label, midi_fill, midi_fg) = match state.midi_state {
                MidiConnectionState::Connected { .. } => {
                    let lbl = match state.midi_last_seen_channel {
                        Some(ch) => format!("MIDI Ch{ch}"),
                        None => "MIDI ON".to_string(),
                    };
                    (lbl, Some(COLOR_OK), Color32::BLACK)
                }
                MidiConnectionState::PortBusy { .. } => {
                    ("MIDI BUSY".to_string(), Some(COLOR_WARN), Color32::BLACK)
                }
                MidiConnectionState::Error { .. } => {
                    ("MIDI ERR".to_string(), Some(COLOR_ALERT), Color32::WHITE)
                }
                MidiConnectionState::Disconnected => ("MIDI".to_string(), None, TEXT_MUTED),
            };
            let midi_btn_text = RichText::new(midi_btn_label).strong().color(midi_fg);
            let midi_menu_resp = ui.scope(|ui| {
                if let Some(fill) = midi_fill {
                    ui.visuals_mut().widgets.inactive.weak_bg_fill = fill;
                    ui.visuals_mut().widgets.hovered.weak_bg_fill = fill;
                    ui.visuals_mut().widgets.active.weak_bg_fill = fill;
                }
                ui.menu_button(midi_btn_text, |ui| {
                    match state.midi_state {
                        MidiConnectionState::Connected { port_name } => {
                            ui.label(
                                RichText::new(format!("Connected: {port_name}"))
                                    .strong()
                                    .color(COLOR_OK),
                            );
                        }
                        MidiConnectionState::PortBusy { port_name, message } => {
                            ui.label(
                                RichText::new(format!("Port busy ({port_name}):"))
                                    .strong()
                                    .color(COLOR_WARN),
                            );
                            ui.label(
                                RichText::new(message)
                                    .font(FontId::monospace(11.5))
                                    .color(TEXT_PRIMARY),
                            );
                        }
                        MidiConnectionState::Error { message } => {
                            ui.label(
                                RichText::new(message)
                                    .font(FontId::monospace(11.5))
                                    .color(COLOR_ALERT),
                            );
                        }
                        MidiConnectionState::Disconnected => {
                            ui.label(
                                RichText::new("MIDI: Not connected")
                                    .strong()
                                    .color(TEXT_MUTED),
                            );
                        }
                    }

                    // Always show last-seen MIDI channel so controller template changes are obvious.
                    if let (Some(ch), Some(badge)) =
                        (state.midi_last_seen_channel, state.midi_last_seen_badge)
                    {
                        let ch_color = if ch == 1 { ACCENT_DECK_A } else { COLOR_WARN };
                        ui.label(
                            RichText::new(format!("Last MIDI input: Ch {ch} ({badge})"))
                                .font(FontId::monospace(12.5))
                                .strong()
                                .color(ch_color),
                        );
                        if ch != 1 {
                            ui.label(
                                RichText::new(
                                    "Note: Default Launch Control XL profile uses Ch 1 (User Template 1).",
                                )
                                .font(FontId::monospace(11.0))
                                .color(COLOR_WARN),
                            );
                        }
                    } else {
                        ui.label(
                            RichText::new("Last MIDI input: (none yet — move a fader or pad)")
                                .font(FontId::monospace(12.0))
                                .color(TEXT_MUTED),
                        );
                    }

                    ui.separator();
                    ui.label(
                        RichText::new("MIDI Input Port:")
                            .font(FontId::monospace(11.5))
                            .color(TEXT_MUTED),
                    );
                    let is_auto = state.midi_selected_port.is_none();
                    if ui
                        .selectable_label(is_auto, "Auto (Launch Control XL)")
                        .on_hover_text(
                            "Automatically connects to Launch Control XL and reconnects after unplug",
                        )
                        .clicked()
                    {
                        interact.top_bar_actions.push(TopBarAction::MidiSelectAuto);
                        ui.close();
                    }
                    if state.midi_ports.is_empty() {
                        ui.label(
                            RichText::new("  (No USB MIDI controllers detected)")
                                .font(FontId::monospace(11.5))
                                .color(TEXT_MUTED),
                        );
                    } else {
                        for port in state.midi_ports {
                            let selected = state.midi_selected_port == Some(port.as_str())
                                || state.midi_state.connected_port_name() == Some(port.as_str());
                            if ui.selectable_label(selected, port).clicked() {
                                interact
                                    .top_bar_actions
                                    .push(TopBarAction::MidiSelectPort(port.clone()));
                                ui.close();
                            }
                        }
                    }

                    ui.separator();
                    let mut leds_on = state.midi_leds_enabled;
                    if ui
                        .checkbox(&mut leds_on, "Launch Control XL LED Feedback")
                        .on_hover_text(
                            "Light Hot Banks, EQ Kills, FX, Blackout, and Beat Pulse on Launch Control XL MK2 (User Template #1)",
                        )
                        .changed()
                    {
                        interact
                            .top_bar_actions
                            .push(TopBarAction::MidiSetLedsEnabled(leds_on));
                    }
                    let (led_txt, led_col) = match state.midi_led_state {
                        MidiLedState::Active { port_name } => {
                            (format!("LEDs: Active ({port_name})"), COLOR_OK)
                        }
                        MidiLedState::Disabled => ("LEDs: Off (disabled)".to_string(), TEXT_MUTED),
                        MidiLedState::Unavailable { reason } => {
                            (format!("LEDs: Unavailable ({})", truncate_chars(reason, 42)), COLOR_WARN)
                        }
                        MidiLedState::Inactive => {
                            ("LEDs: Waiting for Launch Control XL".to_string(), TEXT_MUTED)
                        }
                    };
                    ui.label(
                        RichText::new(led_txt)
                            .font(FontId::monospace(11.5))
                            .color(led_col),
                    );

                    ui.separator();
                    if state.midi_state.connected_port_name().is_some()
                        && ui.button("Disconnect MIDI").clicked()
                    {
                        interact.top_bar_actions.push(TopBarAction::MidiDisconnect);
                        ui.close();
                    }
                    if ui.button("Refresh MIDI Ports").clicked() {
                        interact.top_bar_actions.push(TopBarAction::MidiRefreshPorts);
                    }
                    if ui
                        .button("Open MIDI Learn / Mappings...")
                        .on_hover_text("Map knobs, faders, and pads to any Control Bus target")
                        .clicked()
                    {
                        interact.keys_modal_open = true;
                        interact.mappings_tab = MappingsModalTab::Midi;
                        interact.remapping_idx = None;
                        ui.close();
                    }
                })
            });
            if midi_menu_resp.inner.response.clicked() {
                interact.top_bar_actions.push(TopBarAction::MidiRefreshPorts);
            }

            // LIVE Stage 2B Projector Output menu (borderless fullscreen on external display or windowed preview).
            let proj_is_on = state.projector_active_label.is_some();
            let proj_btn_text = if proj_is_on {
                RichText::new("Proj: ON").strong().color(Color32::BLACK)
            } else {
                RichText::new("Proj: OFF").strong().color(TEXT_PRIMARY)
            };
            let proj_menu_resp = ui.scope(|ui| {
                if proj_is_on {
                    ui.visuals_mut().widgets.inactive.weak_bg_fill = COLOR_OK;
                    ui.visuals_mut().widgets.hovered.weak_bg_fill = COLOR_OK;
                    ui.visuals_mut().widgets.active.weak_bg_fill = COLOR_OK;
                }
                ui.menu_button(proj_btn_text, |ui| {
                    if let Some(active_lbl) = state.projector_active_label {
                        ui.label(
                            RichText::new(format!("Active: {active_lbl}"))
                                .strong()
                                .color(COLOR_OK),
                        );
                        if let Some(gpu_r) = state.projector_renderer {
                            ui.label(
                                RichText::new(format!("GPU: {}", truncate_chars(gpu_r, 36)))
                                    .font(FontId::monospace(12.0))
                                    .color(TEXT_MUTED),
                            );
                        }
                        if ui
                            .add(
                                egui::Button::new(
                                    RichText::new("Close Projector Output")
                                        .strong()
                                        .color(Color32::WHITE),
                                )
                                .fill(COLOR_ALERT),
                            )
                            .clicked()
                        {
                            interact.top_bar_actions.push(TopBarAction::CloseProjector);
                            ui.close();
                        }
                        ui.separator();
                    }

                    ui.label(
                        RichText::new("Borderless Fullscreen Display:")
                            .font(FontId::monospace(12.0))
                            .color(TEXT_MUTED),
                    );
                    // Show external monitors first so the audience projector is right at the top.
                    let mut ordered: Vec<&DisplayMonitorInfo> = state.monitors.iter().collect();
                    ordered.sort_by_key(|m| (m.is_primary, m.index));
                    if ordered.is_empty() {
                        ui.label(RichText::new("(No displays reported)").color(TEXT_MUTED));
                    } else {
                        for mon in ordered {
                            if ui.button(mon.short_label()).clicked() {
                                interact.top_bar_actions.push(TopBarAction::OpenProjector(
                                    ProjectorTarget::Monitor(mon.index),
                                ));
                                ui.close();
                            }
                        }
                    }

                    ui.separator();
                    if ui
                        .button("Windowed Preview (1280x720)")
                        .on_hover_text(
                            "Open a resizable Projector preview window (useful on a single-screen laptop)",
                        )
                        .clicked()
                    {
                        interact.top_bar_actions.push(TopBarAction::OpenProjector(
                            ProjectorTarget::WindowedPreview,
                        ));
                        ui.close();
                    }
                    if ui.button("Refresh Displays").clicked() {
                        interact
                            .top_bar_actions
                            .push(TopBarAction::RefreshMonitors);
                    }
                })
            });
            if proj_menu_resp.inner.response.clicked() {
                interact
                    .top_bar_actions
                    .push(TopBarAction::RefreshMonitors);
            }

            // LIVE Stage 2A-5 Runtime Deck + Master Resolution Toggle (720p <-> 1080p).
            let res_label = format!("Res: {}", state.deck_res_label);
            let res_btn = if state.deck_is_1080p {
                egui::Button::new(RichText::new(res_label).strong().color(Color32::BLACK))
                    .fill(ACCENT_DECK_A)
            } else {
                egui::Button::new(res_label)
            };
            if ui
                .add(res_btn)
                .on_hover_text(
                    "Toggle internal render resolution for both decks + Master FBO (1280x720 <-> 1920x1080).\n\
                     Default 720p during development per Light-Load Rules.",
                )
                .clicked()
            {
                interact
                    .top_bar_actions
                    .push(TopBarAction::ToggleDeckResolution);
            }

            // Stage 4F Minimal Fullscreen Preset Browse Mode (single-deck triage).
            let browse_btn = egui::Button::new(
                RichText::new("Browse")
                    .strong()
                    .color(ACCENT_DECK_A),
            )
            .stroke(Stroke::new(1.0, ACCENT_DECK_A));
            if ui
                .add(browse_btn)
                .on_hover_text(
                    "Enter minimal fullscreen Browse Mode (Left/Right = instant switch, F = favorite, Esc = exit)",
                )
                .clicked()
            {
                interact
                    .top_bar_actions
                    .push(TopBarAction::EnterBrowseMode);
            }
        });
    });
}

fn draw_peak_meter(ui: &mut egui::Ui, peak_db: f32) {
    let desired = Vec2::new(82.0, 22.0);
    let (rect, _resp) = ui.allocate_exact_size(desired, egui::Sense::hover());
    let painter = ui.painter();
    painter.rect_filled(rect, 0.0, Color32::BLACK);
    painter.rect_stroke(
        rect,
        0.0,
        Stroke::new(1.0, BORDER_SUBTLE),
        egui::StrokeKind::Inside,
    );

    let norm = ((peak_db + 60.0) / 60.0).clamp(0.0, 1.0);
    if norm > 0.01 {
        let fill_w = (rect.width() - 4.0) * norm;
        let fill_rect = Rect::from_min_size(
            egui::pos2(rect.min.x + 2.0, rect.min.y + 2.0),
            Vec2::new(fill_w, rect.height() - 4.0),
        );
        let color = if peak_db > -3.0 {
            COLOR_ALERT
        } else if peak_db > -12.0 {
            COLOR_WARN
        } else {
            COLOR_OK
        };
        painter.rect_filled(fill_rect, 0.0, color);
    }

    let db_text = if peak_db <= -90.0 {
        "-inf".to_string()
    } else {
        format!("{peak_db:+.0}dB")
    };
    painter.text(
        rect.center(),
        egui::Align2::CENTER_CENTER,
        db_text,
        FontId::monospace(12.0),
        Color32::WHITE,
    );
}

fn draw_audio_status_pill(ui: &mut egui::Ui, status: AudioBadgeState) {
    let (label, bg, fg, font_size, tip) = match status {
        AudioBadgeState::Live => (
            "LIVE",
            Color32::BLACK,
            COLOR_OK,
            15.0,
            "Audio packets are arriving normally.",
        ),
        AudioBadgeState::Test => (
            "TEST",
            Color32::BLACK,
            ACCENT_DECK_A,
            15.0,
            "Built-in synthetic test audio signal.",
        ),
        AudioBadgeState::Silence => (
            "SILENCE",
            Color32::from_rgb(28, 22, 0),
            COLOR_WARN,
            15.0,
            "No loopback packets arriving (normal when music is paused).",
        ),
        AudioBadgeState::MicBlocked => (
            "MIC BLOCKED?",
            Color32::from_rgb(150, 40, 0),
            Color32::WHITE,
            14.5,
            "Input device returned access denied or >=2s of exact bit-zero samples.\n\
             Check Windows Settings -> Privacy & security -> Microphone ->\n\
             \"Let desktop apps access your microphone\" (ON).",
        ),
        AudioBadgeState::Switching => (
            "SWITCHING...",
            Color32::BLACK,
            ACCENT_DECK_A,
            14.5,
            "Restarting audio capture off-thread...",
        ),
        AudioBadgeState::DeviceLost => (
            "! DEVICE LOST !",
            COLOR_ALERT,
            Color32::WHITE,
            15.5,
            "Audio endpoint was unplugged or invalidated by Windows. Click Retry or pick another device.",
        ),
    };
    Frame::new()
        .fill(bg)
        .corner_radius(CornerRadius::ZERO)
        .inner_margin(Margin::symmetric(8, 3))
        .stroke(Stroke::new(1.5, fg))
        .show(ui, |ui| {
            ui.label(
                RichText::new(label)
                    .font(FontId::monospace((font_size - 1.5_f32).max(11.0)))
                    .strong()
                    .color(fg),
            )
            .on_hover_text(tip);
        });
}

fn draw_air_badge(ui: &mut egui::Ui, air_state: DeckAirState, deck_accent: Color32) {
    let (bg, fg) = match air_state {
        DeckAirState::OnAir => (deck_accent.gamma_multiply(0.32), deck_accent),
        DeckAirState::Mixed => (Color32::from_rgb(28, 22, 0), COLOR_WARN),
        DeckAirState::Cue => (Color32::BLACK, TEXT_MUTED),
    };
    Frame::new()
        .fill(bg)
        .corner_radius(CornerRadius::ZERO)
        .inner_margin(Margin::symmetric(7, 2))
        .stroke(Stroke::new(1.0, fg))
        .show(ui, |ui| {
            ui.label(
                RichText::new(air_state.label())
                    .font(FontId::monospace(12.5))
                    .strong()
                    .color(fg),
            );
        });
}

#[derive(Clone, Copy)]
struct DeckEqParamNames {
    bass: &'static str,
    mid: &'static str,
    treble: &'static str,
    bass_kill: &'static str,
    mid_kill: &'static str,
    treble_kill: &'static str,
}

#[allow(clippy::too_many_arguments)]
fn draw_deck_column(
    ui: &mut egui::Ui,
    is_deck_a: bool,
    title: &str,
    accent: Color32,
    air_state: DeckAirState,
    snap: &DeckUiSnapshot<'_>,
    playlists: &PlaylistStore,
    hot_banks: &HotBankStore,
    selected_browser_preset: Option<(&str, &str)>,
    deck_card_inner_h: f32,
    bus: &mut ControlBus,
    load_guard: &mut LoadGuardState,
    interact: &mut UiInteractionState,
    level_param: &str,
    prev_target: &str,
    next_target: &str,
    smooth_param: &str,
    test_blank_target: Option<&str>,
    eq_params: DeckEqParamNames,
    shift_held: bool,
    soft_takeover: &SoftTakeoverState,
) -> Rect {
    let border_color = match air_state {
        DeckAirState::OnAir => accent,
        DeckAirState::Mixed => COLOR_WARN.gamma_multiply(0.8),
        DeckAirState::Cue => BORDER_SUBTLE,
    };
    let deck_letter = if is_deck_a { "A" } else { "B" };

    Frame::new()
        .fill(BG_CARD)
        .corner_radius(CornerRadius::ZERO)
        .inner_margin(Margin::same(8))
        .stroke(Stroke::new(1.5, border_color))
        .show(ui, |ui| {
            const CHANNEL_STRIP_W: f32 = 62.0;
            const STRIP_GAP: f32 = 8.0;
            let total_w = ui.available_width().max(260.0);
            let deck_body_w = (total_w - CHANNEL_STRIP_W - STRIP_GAP).max(190.0);

            ui.horizontal_top(|ui| {
                ui.spacing_mut().item_spacing.x = 0.0;

                if !is_deck_a {
                    // Deck B: Traktor vertical channel strip inboard on the LEFT (next to Master).
                    draw_deck_channel_strip(
                        ui,
                        deck_letter,
                        accent,
                        eq_params,
                        level_param,
                        CHANNEL_STRIP_W,
                        deck_card_inner_h,
                        bus,
                        soft_takeover,
                        shift_held,
                    );
                    ui.add_space(STRIP_GAP);
                }

                // Main Deck Body: Header + 16:9 Preview + Preset Name + Transport + Hot Banks.
                ui.allocate_ui_with_layout(
                    Vec2::new(deck_body_w, deck_card_inner_h),
                    Layout::top_down(Align::LEFT),
                    |ui| {
                        let compact = deck_body_w < 380.0;
                        ui.spacing_mut().item_spacing.y = 5.0;

                        ui.horizontal(|ui| {
                            if compact {
                                ui.spacing_mut().item_spacing.x = 4.0;
                            }
                            ui.label(
                                RichText::new(title)
                                    .font(FontId::monospace(if compact { 14.5 } else { 16.0 }))
                                    .strong()
                                    .color(accent),
                            );
                            draw_air_badge(ui, air_state, accent);

                            // Quick live curation right on the deck header: Star Favorite + Add to Playlist.
                            if let Some(rel_path) = snap.preset_rel_path {
                                let is_fav = playlists.is_favorite(rel_path);
                                let fav_btn = if is_fav {
                                    egui::Button::new(
                                        RichText::new("FAV")
                                            .font(FontId::monospace(11.5))
                                            .strong()
                                            .color(Color32::BLACK),
                                    )
                                    .fill(COLOR_WARN)
                                } else {
                                    egui::Button::new(
                                        RichText::new("+Fav")
                                            .font(FontId::monospace(11.5))
                                            .color(TEXT_MUTED),
                                    )
                                };
                                if ui
                                    .add(fav_btn)
                                    .on_hover_text(
                                        "Toggle Favorite for this deck's current preset (playlists.json)",
                                    )
                                    .clicked()
                                {
                                    interact.playlist_actions.push(
                                        PlaylistAction::ToggleFavorite {
                                            rel_path: rel_path.to_string(),
                                            display_name: snap.preset_name.to_string(),
                                        },
                                    );
                                }

                                draw_add_to_playlist_menu(
                                    ui,
                                    rel_path,
                                    snap.preset_name,
                                    playlists,
                                    interact,
                                );
                            }

                            ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                                if compact {
                                    ui.spacing_mut().item_spacing.x = 3.0;
                                }
                                let (ms_color, tag) = if snap.render_ms_avg >= DECK_MS_ALERT {
                                    (COLOR_ALERT, " OVER")
                                } else if snap.render_ms_avg >= DECK_MS_WARN {
                                    (COLOR_WARN, " SLOW")
                                } else {
                                    (TEXT_PRIMARY, "")
                                };
                                ui.label(
                                    RichText::new(format!("{:4.1}ms{tag}", snap.render_ms_avg))
                                        .font(FontId::monospace(if compact { 12.5 } else { 14.5 }))
                                        .strong()
                                        .color(ms_color),
                                )
                                .on_hover_text(
                                    "Deck GPU render time (non-blocking GL_TIME_ELAPSED, rolling avg).\n\
                                     Green/White < 6.0 ms | Yellow 6.0-9.9 ms (SLOW) | Red >= 10.0 ms (OVER BUDGET).",
                                );
                                let slot = if title.ends_with('A') { 'A' } else { 'B' };
                                draw_header_fx_assign_buttons(ui, bus, slot, accent, title);
                            });
                        });

                        // Centered 16:9 Deck Preview (bigger now that horizontal EQ bar moved to channel strip).
                        let preview_max_h = (deck_card_inner_h - 110.0).max(124.0);
                        let preview_h = preview_max_h.min(deck_body_w * 9.0 / 16.0);
                        let preview_w = preview_h * 16.0 / 9.0;
                        let preview_size = Vec2::new(preview_w, preview_h);
                        let side_pad = ((deck_body_w - preview_w) * 0.5).max(0.0);
                        ui.horizontal(|ui| {
                            ui.spacing_mut().item_spacing.x = 0.0;
                            if side_pad > 0.5 {
                                ui.add_space(side_pad);
                            }
                            let img = egui::Image::new((snap.texture_id, preview_size))
                                .uv(Rect::from_min_max(egui::pos2(0.0, 1.0), egui::pos2(1.0, 0.0)));
                            ui.add(img);
                        });

                        ui.horizontal(|ui| {
                            let (badge_bg, badge_fg) = complexity_colors(snap.complexity.tier);
                            Frame::new()
                                .fill(badge_bg)
                                .corner_radius(CornerRadius::ZERO)
                                .inner_margin(Margin::symmetric(6, 2))
                                .show(ui, |ui| {
                                    ui.label(
                                        RichText::new(format!(
                                            "{} ({})",
                                            snap.complexity.tier.label(),
                                            snap.complexity.enabled_shape_instances
                                        ))
                                        .font(FontId::monospace(12.0))
                                        .strong()
                                        .color(badge_fg),
                                    )
                                    .on_hover_text(
                                        "Estimated CPU/draw load (sum of enabled shapecode num_inst).\n\
                                         Light <= 100 | Medium 101-500 | Heavy > 500.\n\
                                         Estimate only, not a guarantee.",
                                    );
                                });

                            let max_name = ((deck_body_w - 112.0) / 7.5).clamp(12.0, 34.0) as usize;
                            let short_name = truncate_chars(snap.preset_name, max_name);
                            ui.label(
                                RichText::new(short_name)
                                    .font(FontId::monospace(13.0))
                                    .color(TEXT_PRIMARY),
                            )
                            .on_hover_text(snap.preset_name);
                        });

                        ui.horizontal(|ui| {
                            if compact {
                                ui.spacing_mut().item_spacing.x = 4.0;
                            }
                            if guarded_load_button(
                                ui,
                                "< Prev",
                                prev_target,
                                air_state,
                                load_guard,
                                "Load previous preset (2-click confirm if ON-AIR/MIXED; Shift = hard cut)",
                            ) {
                                bus.trigger(prev_target, shift_held, true);
                            }
                            if guarded_load_button(
                                ui,
                                "Next >",
                                next_target,
                                air_state,
                                load_guard,
                                "Load next preset (2-click confirm if ON-AIR/MIXED; Shift = hard cut)",
                            ) {
                                bus.trigger(next_target, shift_held, true);
                            }

                            let is_smooth = bus.get_bool(smooth_param);
                            let mode_label = match (is_smooth, compact) {
                                (true, true) => "Smooth",
                                (true, false) => "Smooth 1.5s",
                                (false, true) => "Cut",
                                (false, false) => "Hard Cut",
                            };
                            if ui
                                .button(mode_label)
                                .on_hover_text(
                                    "Default preset transition mode (Smooth 1.5s vs Hard Cut; stored in Control Bus)",
                                )
                                .clicked()
                            {
                                bus.toggle(smooth_param);
                            }

                            if let Some(blank_target) = test_blank_target {
                                let blank_lbl = if compact { "Blank" } else { "Test Blank" };
                                if guarded_load_button(
                                    ui,
                                    blank_lbl,
                                    blank_target,
                                    air_state,
                                    load_guard,
                                    "Load broken-shader preset to test the 2-second blank-deck warning",
                                ) {
                                    bus.trigger(blank_target, false, true);
                                }
                            }

                            ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                                if snap.blank.is_blank_warning {
                                    Frame::new()
                                        .fill(COLOR_ALERT)
                                        .corner_radius(CornerRadius::ZERO)
                                        .inner_margin(Margin::symmetric(5, 2))
                                        .show(ui, |ui| {
                                            ui.label(
                                                RichText::new(format!(
                                                    "! BLANK ({:.0})",
                                                    snap.blank.avg_luma
                                                ))
                                                .font(FontId::monospace(11.0))
                                                .strong()
                                                .color(Color32::WHITE),
                                            )
                                            .on_hover_text(format!(
                                                "Deck output has stayed near-black for {:.1}s (avg luma {:.0}/255).",
                                                snap.blank.dark_seconds, snap.blank.avg_luma
                                            ));
                                        });
                                } else {
                                    let luma_text = if snap.blank.has_sample {
                                        format!("Luma {:.0}", snap.blank.avg_luma)
                                    } else {
                                        "Luma ...".to_string()
                                    };
                                    ui.label(
                                        RichText::new(luma_text)
                                            .font(FontId::monospace(11.0))
                                            .color(TEXT_MUTED),
                                    )
                                    .on_hover_text(
                                        "Async 32x18 PBO average luma (0-255). Alerts if dark for >2 seconds.",
                                    );
                                }
                            });
                        });

                        // Milestone 3 (3D): 4 Hot-Preset Bank Pads (`1`-`4` Deck A, `5`-`8` Deck B).
                        draw_deck_hot_banks_row(
                            ui,
                            is_deck_a,
                            title,
                            accent,
                            air_state,
                            snap,
                            hot_banks,
                            selected_browser_preset,
                            bus,
                            load_guard,
                            interact,
                            shift_held,
                        );
                    },
                );

                if is_deck_a {
                    // Deck A: Traktor vertical channel strip inboard on the RIGHT (next to Master).
                    ui.add_space(STRIP_GAP);
                    draw_deck_channel_strip(
                        ui,
                        deck_letter,
                        accent,
                        eq_params,
                        level_param,
                        CHANNEL_STRIP_W,
                        deck_card_inner_h,
                        bus,
                        soft_takeover,
                        shift_held,
                    );
                }
            });
        })
        .response
        .rect
}

/// Draws the 4 Traktor-style Hot-Preset Bank pads (`[1]-[4]` Deck A, `[5]-[8]` Deck B).
#[allow(clippy::too_many_arguments)]
fn draw_deck_hot_banks_row(
    ui: &mut egui::Ui,
    is_deck_a: bool,
    deck_title: &str,
    accent: Color32,
    air_state: DeckAirState,
    snap: &DeckUiSnapshot<'_>,
    hot_banks: &HotBankStore,
    selected_browser_preset: Option<(&str, &str)>,
    bus: &mut ControlBus,
    load_guard: &mut LoadGuardState,
    interact: &mut UiInteractionState,
    shift_held: bool,
) {
    let pad_w = ((ui.available_width() - 12.0) / HOT_BANK_SLOTS_PER_DECK as f32).max(56.0);
    // Reserve space for `"[1] "` (4) + `"..."` (3) + button horizontal margins so pads never widen the column.
    let avail_chars = ((pad_w - 16.0) / 7.2).floor().max(5.0) as usize;
    let max_name_chars = avail_chars.saturating_sub(7).max(2);

    ui.horizontal(|ui| {
        ui.spacing_mut().item_spacing.x = 4.0;
        for slot in 0..HOT_BANK_SLOTS_PER_DECK {
            let Some(target) = param::hot_bank_target(is_deck_a, slot) else {
                continue;
            };
            let hint = bus.mappings.hint_for_target(target, MappingMode::Trigger);
            let assigned = hot_banks.get(is_deck_a, slot);
            let armed = load_guard.is_armed(target);
            let is_loaded_here = assigned
                .and_then(|a| snap.preset_rel_path.map(|cur| cur == a.rel_path))
                .unwrap_or(false);

            let btn = if armed {
                egui::Button::new(
                    RichText::new("CONFIRM?")
                        .font(FontId::monospace(11.5))
                        .strong()
                        .color(Color32::BLACK),
                )
                .fill(COLOR_WARN)
                .min_size(Vec2::new(pad_w, 22.0))
            } else if let Some(entry) = assigned {
                let short = truncate_chars(&entry.display_name, max_name_chars);
                let label = format!("[{hint}] {short}");
                if is_loaded_here {
                    egui::Button::new(
                        RichText::new(label)
                            .font(FontId::monospace(11.5))
                            .strong()
                            .color(Color32::BLACK),
                    )
                    .fill(accent)
                    .min_size(Vec2::new(pad_w, 22.0))
                } else {
                    egui::Button::new(
                        RichText::new(label)
                            .font(FontId::monospace(11.5))
                            .color(TEXT_PRIMARY),
                    )
                    .fill(accent.gamma_multiply(0.20))
                    .stroke(Stroke::new(1.0, accent.gamma_multiply(0.65)))
                    .min_size(Vec2::new(pad_w, 22.0))
                }
            } else {
                egui::Button::new(
                    RichText::new(format!("[{hint}] +Save"))
                        .font(FontId::monospace(11.5))
                        .color(TEXT_MUTED),
                )
                .min_size(Vec2::new(pad_w, 22.0))
            };

            let hover = if let Some(entry) = assigned {
                format!(
                    "Hot-Preset Bank [{hint}]: {}\n\
                     Left-click or press [{hint}] to load on {deck_title} (respects Load Safety; Shift = hard cut; Ctrl+{hint} = force on-air).\n\
                     Right-click to overwrite or clear.",
                    entry.display_name
                )
            } else {
                format!(
                    "Empty Hot-Preset Bank [{hint}] ({deck_title}).\n\
                     Left-click to save {deck_title}'s current preset here.\n\
                     Right-click to save the selected Browser preset here."
                )
            };

            let resp = ui.add_sized(Vec2::new(pad_w, 22.0), btn).on_hover_text(hover);

            if resp.clicked() {
                if assigned.is_some() {
                    if load_guard.click_load(target, air_state) {
                        bus.trigger(target, shift_held, true);
                    }
                } else if let Some(rel_path) = snap.preset_rel_path {
                    interact.hot_bank_actions.push(HotBankAction::Assign {
                        is_deck_a,
                        slot,
                        rel_path: rel_path.to_string(),
                        display_name: snap.preset_name.to_string(),
                    });
                } else {
                    interact.show_toast("Load a normal library preset before saving to a Hot Bank");
                }
            }

            resp.context_menu(|ui| {
                if let Some(rel_path) = snap.preset_rel_path {
                    let cur_short = truncate_chars(snap.preset_name, 26);
                    if ui
                        .button(format!("Save {deck_title}: {cur_short}"))
                        .clicked()
                    {
                        interact.hot_bank_actions.push(HotBankAction::Assign {
                            is_deck_a,
                            slot,
                            rel_path: rel_path.to_string(),
                            display_name: snap.preset_name.to_string(),
                        });
                        ui.close();
                    }
                }
                if let Some((sel_rel, sel_name)) = selected_browser_preset {
                    let sel_short = truncate_chars(sel_name, 26);
                    if ui
                        .button(format!("Save Browser row: {sel_short}"))
                        .clicked()
                    {
                        interact.hot_bank_actions.push(HotBankAction::Assign {
                            is_deck_a,
                            slot,
                            rel_path: sel_rel.to_string(),
                            display_name: sel_name.to_string(),
                        });
                        ui.close();
                    }
                }
                if assigned.is_some() {
                    ui.separator();
                    if ui.button(format!("Clear pad [{hint}]")).clicked() {
                        interact.hot_bank_actions.push(HotBankAction::Clear { is_deck_a, slot });
                        ui.close();
                    }
                }
            });
        }
    });
}

/// Converts a normalized knob value (`0.0..=1.0`) to a screen-space angle in radians:
/// `0.5` -> `-PI/2` (`12 o'clock`), `0.0` -> `-5*PI/4` (`~7:30`), `1.0` -> `+PI/4` (`~4:30`).
pub(crate) fn knob_norm_to_angle_rad(norm: f32) -> f32 {
    let clamped = norm.clamp(0.0, 1.0);
    -std::f32::consts::FRAC_PI_2 + (clamped - 0.5) * (1.5 * std::f32::consts::PI)
}

/// Applies vertical mouse drag delta (`delta_y`: negative = drag up = increase, positive = drag down = decrease).
pub(crate) fn apply_knob_vertical_drag(current: f32, delta_y: f32, fine: bool) -> f32 {
    let px_full_scale = if fine { 420.0 } else { 140.0 };
    (current - delta_y / px_full_scale).clamp(0.0, 1.0)
}

/// Stage `5A`: Traktor-style vertical mixer channel strip (`HI` -> `MID` -> `LO` circular rotary EQ
/// knobs with round Kill LEDs stacked directly above the vertical Opacity/Level fader).
#[allow(clippy::too_many_arguments)]
fn draw_deck_channel_strip(
    ui: &mut egui::Ui,
    deck_letter: &str,
    accent: Color32,
    eq: DeckEqParamNames,
    level_param: &str,
    strip_w: f32,
    total_h: f32,
    bus: &mut ControlBus,
    soft_takeover: &SoftTakeoverState,
    shift_held: bool,
) {
    let hint_hi = bus
        .mappings
        .hint_for_target(eq.treble_kill, MappingMode::Toggle);
    let hint_mid = bus
        .mappings
        .hint_for_target(eq.mid_kill, MappingMode::Toggle);
    let hint_lo = bus
        .mappings
        .hint_for_target(eq.bass_kill, MappingMode::Toggle);

    Frame::new()
        .fill(Color32::BLACK)
        .stroke(Stroke::new(1.0, BORDER_SUBTLE))
        .corner_radius(CornerRadius::ZERO)
        .inner_margin(Margin::symmetric(3, 4))
        .show(ui, |ui| {
            let inner_w = (strip_w - 8.0).max(46.0);
            let inner_h = (total_h - 10.0).max(220.0);
            let knob_d = (inner_h * 0.105).clamp(26.0, 38.0);
            let label_row_h = 13.0;
            let eq_block_h = knob_d + 2.0 + label_row_h + 3.0;
            let eq_total_h = eq_block_h * 3.0;
            let fader_total_h = (inner_h - eq_total_h - 4.0).max(76.0);

            ui.allocate_ui_with_layout(
                Vec2::new(inner_w, inner_h),
                Layout::top_down(Align::Center),
                |ui| {
                    ui.spacing_mut().item_spacing.y = 0.0;

                    for (short_lbl, hint, val_param, kill_param, band_desc) in [
                        ("HI", &hint_hi, eq.treble, eq.treble_kill, "Treble (>2500 Hz)"),
                        ("MID", &hint_mid, eq.mid, eq.mid_kill, "Mid (250-2500 Hz)"),
                        ("LO", &hint_lo, eq.bass, eq.bass_kill, "Bass (<250 Hz)"),
                    ] {
                        draw_rotary_eq_knob_row(
                            ui,
                            short_lbl,
                            hint,
                            val_param,
                            kill_param,
                            band_desc,
                            accent,
                            inner_w,
                            knob_d,
                            label_row_h,
                            bus,
                            soft_takeover,
                            shift_held,
                        );
                        ui.add_space(3.0);
                    }

                    ui.add_space(2.0);
                    draw_traktor_vertical_fader(
                        ui,
                        deck_letter,
                        accent,
                        level_param,
                        inner_w,
                        fader_total_h,
                        bus,
                        soft_takeover,
                    );
                },
            );
        });
}

/// Draws one circular rotary EQ knob (`12 o'clock` unity, `~7` to `~5 o'clock` sweep, drag up/down,
/// double-click resets to `12 o'clock`) with its label + round Kill LED button directly underneath.
#[allow(clippy::too_many_arguments)]
fn draw_rotary_eq_knob_row(
    ui: &mut egui::Ui,
    label: &str,
    kill_hint: &str,
    val_param: &str,
    kill_param: &str,
    band_desc: &str,
    accent: Color32,
    row_w: f32,
    knob_d: f32,
    label_row_h: f32,
    bus: &mut ControlBus,
    soft_takeover: &SoftTakeoverState,
    shift_held: bool,
) {
    let val = bus.get(val_param);
    let killed = bus.get_bool(kill_param);

    // 1. Circular rotary knob (`Sense::click_and_drag()`).
    let (knob_rect, resp) =
        ui.allocate_exact_size(Vec2::splat(knob_d), egui::Sense::click_and_drag());

    if resp.double_clicked() {
        bus.set(val_param, 0.5);
    } else if resp.dragged() {
        let dy = resp.drag_delta().y;
        if dy.abs() > 0.0 {
            let next = apply_knob_vertical_drag(val, dy, shift_held);
            bus.set(val_param, next);
        }
    }

    let cur_val = bus.get(val_param);
    let center = knob_rect.center();
    let outer_r = knob_d * 0.5 - 1.0;
    let arc_r = outer_r - 1.5;
    let cap_r = outer_r - 4.0;
    let painter = ui.painter();

    // Recessed black outer bezel ring.
    painter.circle_filled(center, outer_r, Color32::BLACK);
    painter.circle_stroke(
        center,
        outer_r,
        Stroke::new(1.0, BORDER_SUBTLE),
    );

    // Bipolar value arc from 12 o'clock (`-PI/2`) to current knob angle.
    let noon = -std::f32::consts::FRAC_PI_2;
    let cur_angle = knob_norm_to_angle_rad(cur_val);
    let is_moved = (cur_val - 0.5).abs() > 0.012;
    let active_color = if killed {
        COLOR_ALERT.gamma_multiply(0.55)
    } else {
        accent
    };
    if is_moved {
        let steps = 20usize;
        let mut pts = Vec::with_capacity(steps + 1);
        for i in 0..=steps {
            let t = i as f32 / steps as f32;
            let a = noon + (cur_angle - noon) * t;
            pts.push(egui::pos2(
                center.x + arc_r * a.cos(),
                center.y + arc_r * a.sin(),
            ));
        }
        painter.add(egui::Shape::line(pts, Stroke::new(2.6, active_color)));
    }

    // Inner matte dark-grey knob cap (brightens subtly on hover/drag).
    let cap_fill = if resp.dragged() {
        Color32::from_rgb(52, 52, 52)
    } else if resp.hovered() {
        Color32::from_rgb(34, 34, 34)
    } else {
        Color32::from_rgb(16, 16, 16)
    };
    painter.circle_filled(center, cap_r, cap_fill);
    painter.circle_stroke(
        center,
        cap_r,
        Stroke::new(1.0, BORDER_STRONG),
    );

    // Crisp radial pointer notch on knob cap (bright accent when turned, light grey at 12 o'clock).
    let notch_col = if is_moved {
        active_color
    } else {
        TEXT_SECONDARY
    };
    let notch_inner = cap_r * 0.28;
    let notch_outer = cap_r - 1.2;
    painter.line_segment(
        [
            egui::pos2(
                center.x + notch_inner * cur_angle.cos(),
                center.y + notch_inner * cur_angle.sin(),
            ),
            egui::pos2(
                center.x + notch_outer * cur_angle.cos(),
                center.y + notch_outer * cur_angle.sin(),
            ),
        ],
        Stroke::new(2.2, notch_col),
    );

    // Soft Takeover (MIDI Pickup) cue: amber outer ring + physical MIDI position dot.
    if let Some(hint) =
        soft_takeover.hint_for_target(val_param, cur_val, Duration::from_secs(3))
    {
        let phys_a = knob_norm_to_angle_rad(hint.physical_norm);
        painter.circle_stroke(center, outer_r + 1.0, Stroke::new(1.4, COLOR_WARN));
        let dot_pos = egui::pos2(
            center.x + arc_r * phys_a.cos(),
            center.y + arc_r * phys_a.sin(),
        );
        painter.circle_filled(dot_pos, 2.8, COLOR_WARN);
    }

    let pct_gain = cur_val * 2.0;
    resp.on_hover_text(format!(
        "{band_desc}: {pct_gain:.2}x{}\n\
         Drag up/down to adjust (Shift = fine) | Double-click to reset to 12 o'clock (1.00x).",
        if killed { " [KILLED]" } else { "" }
    ));

    ui.add_space(2.0);

    // 2. Centered label + small circular Kill LED button right beside it (matching faders.png).
    let (row_rect, _) = ui.allocate_exact_size(Vec2::new(row_w, label_row_h), egui::Sense::hover());
    let text_center_x = row_rect.center().x - 6.0;
    let text_col = if killed { COLOR_ALERT } else { TEXT_MUTED };
    ui.painter().text(
        egui::pos2(text_center_x, row_rect.center().y),
        egui::Align2::CENTER_CENTER,
        label,
        FontId::monospace(10.5),
        text_col,
    );

    let kill_r = 4.5;
    let kill_center = egui::pos2(row_rect.max.x - 7.5, row_rect.center().y);
    let kill_hit = Rect::from_center_size(kill_center, Vec2::splat(13.0));
    let kill_resp = ui
        .interact(kill_hit, ui.scope_id().with(kill_param), egui::Sense::click())
        .on_hover_text(format!("Toggle {band_desc} Kill [{kill_hint}]"));
    if kill_resp.clicked() {
        bus.toggle(kill_param);
    }
    let kill_fill = if killed {
        COLOR_ALERT
    } else if kill_resp.hovered() {
        TEXT_SECONDARY
    } else {
        TEXT_MUTED
    };
    ui.painter()
        .circle_filled(kill_center, kill_r + 1.5, Color32::BLACK);
    ui.painter().circle_filled(kill_center, kill_r, kill_fill);
}

fn guarded_load_button(
    ui: &mut egui::Ui,
    normal_label: &str,
    target_key: &str,
    air_state: DeckAirState,
    load_guard: &mut LoadGuardState,
    hover_text: &str,
) -> bool {
    let armed = load_guard.is_armed(target_key);
    let btn = if armed {
        egui::Button::new(
            RichText::new("CONFIRM?")
                .strong()
                .color(Color32::BLACK),
        )
        .fill(COLOR_WARN)
    } else {
        egui::Button::new(normal_label)
    };
    if ui.add(btn).on_hover_text(hover_text).clicked() {
        load_guard.click_load(target_key, air_state)
    } else {
        false
    }
}

/// Detects primary-button double-clicks inside a slider's rect.
/// Needed in `egui 0.37` because `egui::Slider` allocates `Sense::drag()` without `Sense::CLICK`,
/// so `Response::double_clicked()` alone always returns `false`.
fn slider_double_clicked(ui: &egui::Ui, resp: &egui::Response) -> bool {
    if resp.double_clicked() {
        return true;
    }
    ui.input(|i| {
        i.pointer
            .button_double_clicked(egui::PointerButton::Primary)
            && i.pointer
                .interact_pos()
                .map(|pos| resp.rect.contains(pos))
                .unwrap_or(false)
    })
}

/// Paints an amber outline and a physical-position marker tick on a slider whenever Soft Takeover
/// (MIDI Pickup) is waiting for the physical knob/fader to catch up to the on-screen value.
fn draw_slider_pickup_overlay(
    ui: &egui::Ui,
    resp: &egui::Response,
    soft_takeover: &SoftTakeoverState,
    target: &str,
    current_bus_val: f32,
    range_min: f32,
    range_max: f32,
) {
    let Some(hint) = soft_takeover.hint_for_target(target, current_bus_val, Duration::from_secs(3))
    else {
        return;
    };
    let rect = resp.rect;
    let painter = ui.painter();
    painter.rect_stroke(
        rect.expand(1.0),
        3.0,
        Stroke::new(1.5, COLOR_WARN),
        egui::StrokeKind::Outside,
    );
    let span = (range_max - range_min).max(1e-4);
    let t = ((hint.physical_norm - range_min) / span).clamp(0.0, 1.0);
    let tick_x = rect.min.x + 6.0 + (rect.width() - 12.0).max(1.0) * t;
    painter.line_segment(
        [
            egui::pos2(tick_x, rect.min.y + 1.0),
            egui::pos2(tick_x, rect.max.y - 1.0),
        ],
        Stroke::new(2.5, COLOR_WARN),
    );
}

/// Draws a Traktor-style vertical per-deck visibility/opacity fader (horizontal tick scale,
/// glowing accent groove, wide metallic cap with white center line, `%` readout underneath, and
/// amber Soft Takeover pickup tick). Double-clicking ALWAYS sets 100% and NEVER blacks out.
#[allow(clippy::too_many_arguments)]
fn draw_traktor_vertical_fader(
    ui: &mut egui::Ui,
    deck_letter: &str,
    accent: Color32,
    level_param: &str,
    strip_w: f32,
    total_h: f32,
    bus: &mut ControlBus,
    soft_takeover: &SoftTakeoverState,
) {
    let hint_up = bus.mappings.hint_for_nudge(level_param, true);
    let hint_down = bus.mappings.hint_for_nudge(level_param, false);

    let pct_h = 14.0;
    let track_h = (total_h - pct_h - 2.0).max(58.0);
    let (track_rect, resp) =
        ui.allocate_exact_size(Vec2::new(strip_w, track_h), egui::Sense::click_and_drag());

    const CAP_H: f32 = 10.0;
    const CAP_W: f32 = 30.0;
    let top_y = track_rect.min.y + CAP_H * 0.5 + 2.0;
    let bot_y = track_rect.max.y - CAP_H * 0.5 - 2.0;
    let travel = (bot_y - top_y).max(1.0);

    if resp.double_clicked() {
        // Hard safety invariant: double-click ALWAYS sets 100% and NEVER blacks out a live deck.
        bus.set(level_param, 1.0);
    } else if resp.dragged() || resp.clicked() {
        if let Some(pos) = resp.interact_pointer_pos() {
            let next = ((bot_y - pos.y) / travel).clamp(0.0, 1.0);
            bus.set(level_param, next);
        }
    }

    let cur_level = bus.get(level_param);
    let pct = (cur_level * 100.0).round() as u32;
    let cx = track_rect.center().x;
    let painter = ui.painter();

    // 1. Calibration tick marks (11 steps from 0% to 100%, wider center tick at 50%).
    let tick_col = Color32::from_rgb(74, 74, 74);
    for i in 0..=10 {
        let t = i as f32 / 10.0;
        let y = bot_y - t * travel;
        let half_w = if i == 0 || i == 5 || i == 10 {
            15.0
        } else {
            11.0
        };
        painter.line_segment(
            [egui::pos2(cx - half_w, y), egui::pos2(cx - 4.0, y)],
            Stroke::new(1.0, tick_col),
        );
        painter.line_segment(
            [egui::pos2(cx + 4.0, y), egui::pos2(cx + half_w, y)],
            Stroke::new(1.0, tick_col),
        );
    }

    // 2. Recessed dark center groove + glowing accent fill from bottom (0%) to cap.
    let groove_rect = Rect::from_min_max(egui::pos2(cx - 2.0, top_y), egui::pos2(cx + 2.0, bot_y));
    painter.rect_filled(groove_rect, 0.0, Color32::BLACK);
    let cap_y = bot_y - cur_level * travel;
    if cur_level > 0.005 {
        let fill_rect =
            Rect::from_min_max(egui::pos2(cx - 1.5, cap_y), egui::pos2(cx + 1.5, bot_y));
        painter.rect_filled(fill_rect, 0.0, accent);
    }

    // 3. Wide horizontal metallic DJ fader cap with bright white center stripe (matching faders.png).
    let cap_rect = Rect::from_center_size(egui::pos2(cx, cap_y), Vec2::new(CAP_W, CAP_H));
    let cap_fill = if resp.dragged() {
        Color32::from_rgb(60, 60, 60)
    } else if resp.hovered() {
        Color32::from_rgb(42, 42, 42)
    } else {
        Color32::from_rgb(24, 24, 24)
    };
    painter.rect_filled(cap_rect, 0.0, cap_fill);
    painter.rect_stroke(
        cap_rect,
        0.0,
        Stroke::new(1.0, if resp.dragged() || resp.hovered() { Color32::WHITE } else { BORDER_STRONG }),
        egui::StrokeKind::Inside,
    );
    painter.line_segment(
        [
            egui::pos2(cap_rect.min.x + 2.5, cap_y),
            egui::pos2(cap_rect.max.x - 2.5, cap_y),
        ],
        Stroke::new(1.6, Color32::WHITE),
    );

    // 4. Soft Takeover (MIDI Pickup) horizontal amber tick & outline when waiting to catch.
    draw_vertical_slider_pickup_overlay(ui, &resp, soft_takeover, level_param, cur_level);

    resp.on_hover_text(format!(
        "Deck {deck_letter} Visibility Level: {pct}% (0% = black, 100% = full).\n\
         Double-click to set 100% (never blacks out).\n\
         Keys: [{hint_up}] Up / [{hint_down}] Down (hold to fade smoothly)."
    ));

    let pct_color = if cur_level > CUE_LEVEL_THRESHOLD {
        accent
    } else {
        TEXT_MUTED
    };
    ui.add_space(2.0);
    ui.label(
        RichText::new(format!("{pct:>3}%"))
            .font(FontId::monospace(11.0))
            .strong()
            .color(pct_color),
    );
}

/// Paints an amber outline and a horizontal physical-fader marker tick on a vertical level slider
/// whenever Soft Takeover (MIDI Pickup) is waiting for the physical fader to catch up.
fn draw_vertical_slider_pickup_overlay(
    ui: &egui::Ui,
    resp: &egui::Response,
    soft_takeover: &SoftTakeoverState,
    target: &str,
    current_bus_val: f32,
) {
    let Some(hint) = soft_takeover.hint_for_target(target, current_bus_val, Duration::from_secs(3))
    else {
        return;
    };
    let rect = resp.rect;
    let painter = ui.painter();
    painter.rect_stroke(
        rect.expand(1.0),
        3.0,
        Stroke::new(1.5, COLOR_WARN),
        egui::StrokeKind::Outside,
    );
    let t = hint.physical_norm.clamp(0.0, 1.0);
    // Vertical slider: 0.0 is at bottom (`rect.max.y`), 1.0 is at top (`rect.min.y`).
    let tick_y = rect.max.y - 6.0 - (rect.height() - 12.0).max(1.0) * t;
    painter.line_segment(
        [
            egui::pos2(rect.min.x + 1.0, tick_y),
            egui::pos2(rect.max.x - 1.0, tick_y),
        ],
        Stroke::new(2.5, COLOR_WARN),
    );
}

/// Live Center Column: Master Preview + 5 Blend Modes + Solo/Both Quick Cuts + Blackout + Beat Pulse/Tap Tempo.
#[allow(clippy::too_many_arguments)]
fn draw_master_mixer_column(
    ui: &mut egui::Ui,
    master_tex_id: TextureId,
    blackout_alpha: f32,
    beat_bpm: Option<f64>,
    beat_flash: f32,
    preview_h_from_stage: f32,
    bus: &mut ControlBus,
    interact: &mut UiInteractionState,
    soft_takeover: &SoftTakeoverState,
) -> Rect {
    let level_a = bus.get(param::DECK_A_LEVEL);
    let level_b = bus.get(param::DECK_B_LEVEL);
    let both_dark = level_a <= CUE_LEVEL_THRESHOLD && level_b <= CUE_LEVEL_THRESHOLD;
    let blackout_target = bus.get_bool(param::MASTER_BLACKOUT);
    let is_darkening = blackout_target || blackout_alpha > 0.01;
    let border_color = if blackout_target {
        COLOR_ALERT
    } else if both_dark {
        COLOR_WARN.gamma_multiply(0.6)
    } else {
        COLOR_OK.gamma_multiply(0.65)
    };

    // Read dynamic key hints from `bus.mappings` so remaps reflect on-screen immediately.
    let hint_blend = bus
        .mappings
        .hint_for_target(param::MIXER_BLEND_MODE, MappingMode::Cycle);
    let hint_solo_a = bus
        .mappings
        .hint_for_target(param::MIXER_SOLO_A, MappingMode::Trigger);
    let hint_both = bus
        .mappings
        .hint_for_target(param::MIXER_BOTH_FULL, MappingMode::Trigger);
    let hint_solo_b = bus
        .mappings
        .hint_for_target(param::MIXER_SOLO_B, MappingMode::Trigger);
    let hint_blackout = bus
        .mappings
        .hint_for_target(param::MASTER_BLACKOUT, MappingMode::Toggle);

    Frame::new()
        .fill(BG_CARD)
        .corner_radius(CornerRadius::ZERO)
        .inner_margin(Margin::same(8))
        .stroke(Stroke::new(1.5, border_color))
        .show(ui, |ui| {
            ui.horizontal(|ui| {
                ui.label(
                    RichText::new("MASTER OUTPUT")
                        .font(FontId::monospace(17.5))
                        .strong()
                        .color(TEXT_PRIMARY),
                );
                ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                    let (pill_text, pill_bg, pill_fg, pill_tip) = if blackout_target {
                        (
                            "BLACKOUT",
                            COLOR_ALERT,
                            Color32::WHITE,
                            "Emergency Blackout is ON (deck levels preserved underneath)",
                        )
                    } else if is_darkening {
                        (
                            "FADING...",
                            Color32::from_rgb(36, 12, 0),
                            COLOR_WARN,
                            "Emergency Blackout smooth 0.4s fade in progress",
                        )
                    } else if both_dark {
                        (
                            "DARK",
                            Color32::from_rgb(28, 22, 0),
                            COLOR_WARN,
                            "Both Deck A and Deck B levels are at or below 5% (Blackout is OFF)",
                        )
                    } else {
                        (
                            "LIVE",
                            Color32::BLACK,
                            COLOR_OK,
                            "Master Output is live",
                        )
                    };
                    Frame::new()
                        .fill(pill_bg)
                        .corner_radius(CornerRadius::ZERO)
                        .inner_margin(Margin::symmetric(8, 2))
                        .stroke(Stroke::new(1.0, pill_fg))
                        .show(ui, |ui| {
                            ui.label(
                                RichText::new(pill_text)
                                    .font(FontId::monospace(12.5))
                                    .strong()
                                    .color(pill_fg),
                            )
                            .on_hover_text(pill_tip);
                        });
                    draw_header_fx_assign_buttons(ui, bus, 'M', COLOR_OK, "Master Output");
                });
            });

            let col_inner_w = ui.available_width().max(160.0);
            let preview_h = preview_h_from_stage.min(col_inner_w * 9.0 / 16.0);
            let preview_w = preview_h * 16.0 / 9.0;
            let preview_size = Vec2::new(preview_w, preview_h);

            ui.vertical_centered(|ui| {
                let img = egui::Image::new((master_tex_id, preview_size))
                    .uv(Rect::from_min_max(egui::pos2(0.0, 1.0), egui::pos2(1.0, 0.0)));
                ui.add(img);
            });

            let mode_idx = bus.get_discrete_index(param::MIXER_BLEND_MODE, BLEND_MODE_COUNT);
            let current_mode = BlendMode::from_index(mode_idx);
            ui.horizontal(|ui| {
                ui.label(
                    RichText::new(format!("Blend [{hint_blend}]:"))
                        .font(FontId::monospace(13.0))
                        .color(TEXT_MUTED),
                );
                egui::ComboBox::from_id_salt("master_blend_mode")
                    .selected_text(RichText::new(current_mode.label()).strong())
                    .width(126.0)
                    .show_ui(ui, |ui| {
                        for mode in BlendMode::ALL {
                            let selected = mode == current_mode;
                            if ui
                                .selectable_label(selected, mode.label())
                                .on_hover_text(mode.description())
                                .clicked()
                            {
                                let norm = mode.as_index() as f32 / (BLEND_MODE_COUNT - 1) as f32;
                                bus.set(param::MIXER_BLEND_MODE, norm);
                            }
                        }
                    });

                let pct_a = (level_a * 100.0).round() as u32;
                let pct_b = (level_b * 100.0).round() as u32;
                ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                    ui.label(
                        RichText::new(format!("A {pct_a:>3}% | B {pct_b:>3}%"))
                            .font(FontId::monospace(12.5))
                            .color(TEXT_MUTED),
                    );
                });
            });

            ui.horizontal(|ui| {
                ui.spacing_mut().item_spacing.x = 5.0;
                if ui
                    .button(format!("Solo A [{hint_solo_a}]"))
                    .on_hover_text("Instant cut: Deck A 100%, Deck B 0%")
                    .clicked()
                {
                    bus.trigger(param::MIXER_SOLO_A, false, false);
                }
                if ui
                    .button(format!("Both [{hint_both}]"))
                    .on_hover_text("Set both Deck A and Deck B to 100%")
                    .clicked()
                {
                    bus.trigger(param::MIXER_BOTH_FULL, false, false);
                }
                if ui
                    .button(format!("Solo B [{hint_solo_b}]"))
                    .on_hover_text("Instant cut: Deck A 0%, Deck B 100%")
                    .clicked()
                {
                    bus.trigger(param::MIXER_SOLO_B, false, false);
                }

                ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                    let blk_label = if blackout_target {
                        format!("BLACKOUT ON [{hint_blackout}]")
                    } else {
                        format!("BLACKOUT [{hint_blackout}]")
                    };
                    let blk_btn = if blackout_target {
                        egui::Button::new(RichText::new(blk_label).strong().color(Color32::WHITE))
                            .fill(COLOR_ALERT)
                    } else {
                        egui::Button::new(
                            RichText::new(blk_label)
                                .strong()
                                .color(COLOR_ALERT),
                        )
                        .fill(Color32::from_rgb(34, 0, 0))
                    };
                    if ui
                        .add(blk_btn)
                        .on_hover_text("Emergency Blackout: smooth 0.4s fade-to-black on Master")
                        .clicked()
                    {
                        bus.toggle(param::MASTER_BLACKOUT);
                    }
                });
            });

            // Milestone 3 (3B): Manual Beat Pulse (`Space`) & Tap Tempo (`T`) row.
            let hint_beat = bus
                .mappings
                .hint_for_target(param::MASTER_BEAT_PULSE, MappingMode::Trigger);
            let hint_tap = bus
                .mappings
                .hint_for_target(param::MASTER_TAP_TEMPO, MappingMode::Trigger);
            let auto_on = bus.get_bool(param::MASTER_BEAT_AUTO);

            ui.horizontal(|ui| {
                ui.spacing_mut().item_spacing.x = 5.0;
                let beat_label = format!("BEAT [{hint_beat}]");
                let beat_btn = if beat_flash > 0.15 {
                    egui::Button::new(RichText::new(beat_label).strong().color(Color32::BLACK))
                        .fill(ACCENT_DECK_A)
                } else {
                    egui::Button::new(RichText::new(beat_label).strong().color(ACCENT_DECK_A))
                        .fill(Color32::BLACK)
                };
                if ui
                    .add(beat_btn)
                    .on_hover_text(
                        "Inject a damped 70 Hz visual bass pulse into both decks (speakers unchanged).",
                    )
                    .clicked()
                {
                    bus.trigger(param::MASTER_BEAT_PULSE, false, false);
                }

                if ui
                    .button(format!("TAP [{hint_tap}]"))
                    .on_hover_text("Tap 2+ times in rhythm to set BPM and align Auto-Pulse phase")
                    .clicked()
                {
                    bus.trigger(param::MASTER_TAP_TEMPO, false, false);
                }

                let bpm_text = match beat_bpm {
                    Some(bpm) => format!("{bpm:5.1} BPM"),
                    None => "  --- BPM".to_string(),
                };
                Frame::new()
                    .fill(BG_CARD)
                    .stroke(Stroke::new(1.0, BORDER_SUBTLE))
                    .corner_radius(CornerRadius::ZERO)
                    .inner_margin(Margin::symmetric(6, 2))
                    .show(ui, |ui| {
                        ui.label(
                            RichText::new(bpm_text)
                                .font(FontId::monospace(12.0))
                                .strong()
                                .color(if beat_bpm.is_some() {
                                    COLOR_WARN
                                } else {
                                    TEXT_MUTED
                                }),
                        );
                    });

                if beat_bpm.is_some()
                    && ui
                        .button("x")
                        .on_hover_text("Clear tapped BPM and stop Auto-Pulse")
                        .clicked()
                {
                    interact.request_clear_tempo = true;
                }

                let auto_btn = if auto_on && beat_bpm.is_some() {
                    egui::Button::new(RichText::new("AUTO").strong().color(Color32::BLACK))
                        .fill(COLOR_OK)
                } else if auto_on {
                    egui::Button::new(RichText::new("AUTO").strong().color(Color32::BLACK))
                        .fill(COLOR_WARN)
                } else {
                    egui::Button::new("AUTO")
                };
                if ui
                    .add(auto_btn)
                    .on_hover_text(
                        "Automatically fire visual beat pulses on your tapped BPM beat grid",
                    )
                    .clicked()
                {
                    bus.toggle(param::MASTER_BEAT_AUTO);
                }

                let mut strength = bus.get(param::MASTER_BEAT_STRENGTH);
                let strength_w = (ui.available_width() - 6.0).clamp(36.0, 88.0);
                ui.spacing_mut().slider_width = strength_w;
                let s_resp = ui
                    .add(egui::Slider::new(&mut strength, 0.1..=1.0).show_value(false))
                    .on_hover_text(format!(
                        "Beat pulse strength: {:.0}% (double-click to reset to 75%)",
                        strength * 100.0
                    ));
                draw_slider_pickup_overlay(
                    ui,
                    &s_resp,
                    soft_takeover,
                    param::MASTER_BEAT_STRENGTH,
                    strength,
                    0.1,
                    1.0,
                );
                if slider_double_clicked(ui, &s_resp) {
                    bus.set(param::MASTER_BEAT_STRENGTH, 0.75);
                } else if s_resp.changed() {
                    bus.set(param::MASTER_BEAT_STRENGTH, strength);
                }
            });
        })
        .response
        .rect
}

#[allow(clippy::too_many_arguments)]
fn draw_browser_panel(
    ui: &mut egui::Ui,
    state: &ConsoleUiState<'_>,
    air_a: DeckAirState,
    air_b: DeckAirState,
    shift_held: bool,
    bus: &mut ControlBus,
    load_guard: &mut LoadGuardState,
    interact: &mut UiInteractionState,
    thumbs: &mut ThumbnailUiCache,
) {
    let total_presets = state.all_presets.len();
    let filtered_len = state.filtered_indices.len();
    let fav_count = state.playlists.favorite_count();
    let scene_count = state.playlists.scene_count();
    let active_playlist_name: Option<String> = match &interact.collection_filter {
        CollectionFilter::Playlist(name) => Some(name.clone()),
        _ => None,
    };

    // Expire 2-click Scene delete arming after 3 seconds.
    if let Some((_, t)) = interact.armed_delete_scene {
        if t.elapsed() >= LOAD_CONFIRM_WINDOW {
            interact.armed_delete_scene = None;
        }
    }

    // Header row: title + collection views (All / Favorites / Scenes / Playlists / Manage Lists / + Save Scene) + scan count.
    ui.horizontal(|ui| {
        ui.label(
            RichText::new("PRESET BROWSER")
                .font(FontId::monospace(16.0))
                .strong()
                .color(TEXT_PRIMARY),
        );
        ui.separator();

        // Collection tabs: All | Favorites (N) | Scenes (N) | Playlist selector | Manage Lists | + Save Scene
        let is_all = interact.collection_filter == CollectionFilter::All;
        let all_btn = if is_all {
            egui::Button::new(RichText::new("All").strong().color(Color32::BLACK))
                .fill(ACCENT_DECK_A)
        } else {
            egui::Button::new("All")
        };
        if ui.add(all_btn).clicked() {
            interact.collection_filter = CollectionFilter::All;
        }

        let is_favs = interact.collection_filter == CollectionFilter::Favorites;
        let fav_label = format!("Favorites ({fav_count})");
        let fav_btn = if is_favs {
            egui::Button::new(RichText::new(fav_label).strong().color(Color32::BLACK))
                .fill(COLOR_WARN)
        } else {
            egui::Button::new(fav_label)
        };
        if ui
            .add(fav_btn)
            .on_hover_text("Show only starred Favorite presets")
            .clicked()
        {
            interact.collection_filter = CollectionFilter::Favorites;
        }

        let is_scenes = interact.collection_filter == CollectionFilter::Scenes;
        let scenes_label = format!("Scenes ({scene_count})");
        let scenes_btn = if is_scenes {
            egui::Button::new(RichText::new(scenes_label).strong().color(Color32::BLACK))
                .fill(ACCENT_DECK_A)
        } else {
            egui::Button::new(scenes_label)
        };
        if ui
            .add(scenes_btn)
            .on_hover_text("Show saved Deck A + Deck B Scenes (matched pairs saved in playlists.json)")
            .clicked()
        {
            interact.collection_filter = CollectionFilter::Scenes;
        }

        let list_combo_label = match &interact.collection_filter {
            CollectionFilter::Playlist(name) => format!("List: {}", truncate_chars(name, 16)),
            _ => format!("Playlists ({})", state.playlists.playlists().len()),
        };
        let list_combo_color = if active_playlist_name.is_some() {
            ACCENT_DECK_A
        } else {
            TEXT_PRIMARY
        };
        egui::ComboBox::from_id_salt("browser_playlist_filter")
            .selected_text(RichText::new(list_combo_label).strong().color(list_combo_color))
            .width(150.0)
            .show_ui(ui, |ui| {
                if ui
                    .selectable_label(is_all, "All Presets")
                    .clicked()
                {
                    interact.collection_filter = CollectionFilter::All;
                }
                if ui
                    .selectable_label(is_favs, format!("Favorites ({fav_count})"))
                    .clicked()
                {
                    interact.collection_filter = CollectionFilter::Favorites;
                }
                if ui
                    .selectable_label(is_scenes, format!("Scenes ({scene_count})"))
                    .clicked()
                {
                    interact.collection_filter = CollectionFilter::Scenes;
                }
                if !state.playlists.playlists().is_empty() {
                    ui.separator();
                    for pl in state.playlists.playlists() {
                        let sel = active_playlist_name.as_deref() == Some(pl.name.as_str());
                        if ui
                            .selectable_label(sel, format!("{} ({})", pl.name, pl.presets.len()))
                            .clicked()
                        {
                            interact.collection_filter = CollectionFilter::Playlist(pl.name.clone());
                        }
                    }
                }
                ui.separator();
                if ui.button("+ Create / Manage Lists...").clicked() {
                    interact.playlists_modal_open = true;
                    interact.pending_add_on_create = None;
                }
            });

        let manage_btn = if interact.playlists_modal_open {
            egui::Button::new(RichText::new("Lists").strong().color(Color32::BLACK))
                .fill(ACCENT_DECK_A)
        } else {
            egui::Button::new("Lists")
        };
        if ui
            .add(manage_btn)
            .on_hover_text("Create, rename, or delete curated playlists (saved to playlists.json)")
            .clicked()
        {
            interact.playlists_modal_open = !interact.playlists_modal_open;
            interact.pending_add_on_create = None;
        }

        let save_scene_btn = if interact.save_scene_modal_open {
            egui::Button::new(RichText::new("+ Save Scene").strong().color(Color32::BLACK))
                .fill(ACCENT_DECK_A)
        } else {
            egui::Button::new(RichText::new("+ Save Scene").strong().color(ACCENT_DECK_A))
                .stroke(Stroke::new(1.0, ACCENT_DECK_A))
        };
        if ui
            .add(save_scene_btn)
            .on_hover_text("Save the current Deck A + Deck B pair as a reusable Scene (saved to playlists.json)")
            .clicked()
        {
            if interact.save_scene_modal_open {
                interact.save_scene_modal_open = false;
            } else {
                interact.save_scene_modal_open = true;
                interact.save_scene_name.clear();
                interact.save_scene_inc_blend = false;
                interact.save_scene_inc_levels = false;
                interact.save_scene_inc_fx1 = false;
                interact.save_scene_inc_fx2 = false;
                interact.save_scene_playlists = match &interact.collection_filter {
                    CollectionFilter::Playlist(pl) => vec![pl.clone()],
                    _ => Vec::new(),
                };
                interact.save_scene_feedback = None;
            }
        }

        ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
            let rescan_enabled = !state.scan_status.scanning;
            if ui
                .add_enabled(rescan_enabled, egui::Button::new("Rescan"))
                .on_hover_text("Re-scan presets\\ on a background thread and refresh preset_cache.json")
                .clicked()
            {
                interact.request_rescan = true;
            }

            if state.scan_status.scanning {
                let text = if state.scan_status.total > 0 {
                    format!(
                        "Scanning {}/{}...",
                        state.scan_status.scanned, state.scan_status.total
                    )
                } else {
                    "Scanning presets...".to_string()
                };
                Frame::new()
                    .fill(Color32::from_rgb(28, 22, 0))
                    .corner_radius(CornerRadius::ZERO)
                    .inner_margin(Margin::symmetric(8, 2))
                    .stroke(Stroke::new(1.0, COLOR_WARN))
                    .show(ui, |ui| {
                        ui.label(
                            RichText::new(text)
                                .font(FontId::monospace(12.5))
                                .strong()
                                .color(COLOR_WARN),
                        );
                    });
            } else {
                let summary_text = if is_scenes {
                    let matching = state
                        .playlists
                        .scenes()
                        .iter()
                        .filter(|s| s.matches_search(&interact.search_query))
                        .count();
                    format!("Scenes: {matching} / {scene_count}")
                } else {
                    format!("Showing {filtered_len} / {total_presets}")
                };
                let hover_detail = format!(
                    "Library scan complete in {:.1} ms (provisional, laptop-limited)\n\
                     Cache hits: {} | Newly parsed: {}\n\
                     Cache file: preset_cache.json | Playlists & Scenes: playlists.json",
                    state.scan_status.elapsed_ms,
                    state.scan_status.cache_hits,
                    state.scan_status.parsed
                );
                Frame::new()
                    .fill(BG_CARD)
                    .corner_radius(CornerRadius::ZERO)
                    .inner_margin(Margin::symmetric(8, 2))
                    .stroke(Stroke::new(1.0, BORDER_SUBTLE))
                    .show(ui, |ui| {
                        ui.label(
                            RichText::new(summary_text)
                                .font(FontId::monospace(12.5))
                                .strong()
                                .color(ACCENT_DECK_A),
                        )
                        .on_hover_text(hover_detail);
                    });
            }
        });
    });

    // Filter toolbar: live Search box + Weight pills + Folder dropdown + Show Hidden + Reset Filters.
    ui.horizontal(|ui| {
        ui.label("Search [/]:");

        let border_stroke = if interact.search_focused {
            Stroke::new(2.0, ACCENT_DECK_A)
        } else {
            Stroke::new(1.0, BORDER_SUBTLE)
        };
        Frame::new()
            .stroke(border_stroke)
            .corner_radius(CornerRadius::ZERO)
            .inner_margin(Margin::same(1))
            .show(ui, |ui| {
                let search_id = ui.make_persistent_id("preset_search_box");
                let resp = ui.add(
                    egui::TextEdit::singleline(&mut interact.search_query)
                        .id(search_id)
                        .desired_width(200.0)
                        .hint_text("Type name or folder (e.g. fractal)..."),
                );
                if interact.request_focus_search {
                    resp.request_focus();
                    interact.request_focus_search = false;
                }
                if interact.request_blur_search {
                    resp.surrender_focus();
                    interact.request_blur_search = false;
                }
                interact.search_focused = resp.has_focus();
            });

        if !interact.search_query.is_empty() && ui.button("Clear").clicked() {
            interact.search_query.clear();
        }

        ui.separator();
        ui.label(
            RichText::new("Weight:")
                .color(TEXT_MUTED)
                .font(FontId::monospace(13.0)),
        )
        .on_hover_text("Filter by estimated CPU/draw load (enabled shape instances; estimate only).");

        for (filter_opt, active_bg, active_fg) in [
            (WeightFilter::All, ACCENT_DECK_A, Color32::BLACK),
            (WeightFilter::Light, COLOR_OK, Color32::BLACK),
            (WeightFilter::Medium, COLOR_WARN, Color32::BLACK),
            (WeightFilter::Heavy, COLOR_ALERT, Color32::WHITE),
        ] {
            let is_active = interact.weight_filter == filter_opt;
            let btn = if is_active {
                egui::Button::new(
                    RichText::new(filter_opt.label())
                        .strong()
                        .color(active_fg),
                )
                .fill(active_bg)
            } else {
                egui::Button::new(filter_opt.label())
            };
            if ui.add(btn).clicked() {
                interact.weight_filter = filter_opt;
            }
        }

        ui.separator();
        ui.label(
            RichText::new("Folder:")
                .color(TEXT_MUTED)
                .font(FontId::monospace(13.0)),
        );
        let selected_folder_text = interact
            .folder_filter
            .as_deref()
            .unwrap_or("All Folders");
        egui::ComboBox::from_id_salt("browser_folder_filter")
            .selected_text(RichText::new(truncate_chars(selected_folder_text, 20)).strong())
            .width(165.0)
            .show_ui(ui, |ui| {
                if ui
                    .selectable_label(interact.folder_filter.is_none(), "All Folders")
                    .clicked()
                {
                    interact.folder_filter = None;
                }
                for folder in state.folders {
                    let is_sel = interact.folder_filter.as_deref() == Some(folder.as_str());
                    if ui.selectable_label(is_sel, folder).clicked() {
                        interact.folder_filter = Some(folder.clone());
                    }
                }
            });

        let hidden_cnt = state.playlists.hidden_count();
        let hidden_lbl = format!("Show Hidden ({hidden_cnt})");
        let hidden_btn = if interact.show_hidden {
            egui::Button::new(RichText::new(hidden_lbl).strong().color(Color32::BLACK))
                .fill(COLOR_WARN)
        } else {
            egui::Button::new(RichText::new(hidden_lbl).color(TEXT_MUTED))
        };
        if ui
            .add(hidden_btn)
            .on_hover_text(
                "Reveal manually hidden presets so you can inspect or Unhide them (saved in playlists.json)",
            )
            .clicked()
        {
            interact.show_hidden = !interact.show_hidden;
        }

        let has_any_filter = !interact.search_query.is_empty()
            || interact.weight_filter != WeightFilter::All
            || interact.folder_filter.is_some()
            || interact.collection_filter != CollectionFilter::All
            || interact.show_hidden;
        if has_any_filter && ui.button("Reset Filters").clicked() {
            interact.search_query.clear();
            interact.weight_filter = WeightFilter::All;
            interact.folder_filter = None;
            interact.collection_filter = CollectionFilter::All;
            interact.show_hidden = false;
        }
    });

    ui.separator();

    let scroll_to = interact.scroll_to_selected;
    interact.scroll_to_selected = false;

    // Dedicated Scenes collection view: render saved Deck A + Deck B Scene rows directly.
    if interact.collection_filter == CollectionFilter::Scenes {
        let matching_scenes: Vec<(usize, &SceneEntry)> = state
            .playlists
            .scenes()
            .iter()
            .enumerate()
            .filter(|(_, s)| s.matches_search(&interact.search_query))
            .collect();

        if matching_scenes.is_empty() {
            ui.add_space(16.0);
            ui.vertical_centered(|ui| {
                let msg = if state.playlists.scene_count() == 0 {
                    "No Scenes saved yet. Click `+ Save Scene` above to store your current Deck A + Deck B pair."
                } else {
                    "No Scenes match the current search query."
                };
                ui.label(
                    RichText::new(msg)
                        .font(FontId::monospace(14.0))
                        .color(TEXT_MUTED),
                );
                ui.add_space(6.0);
                if state.playlists.scene_count() == 0 {
                    if ui.button("+ Save Current Decks as Scene").clicked() {
                        interact.save_scene_modal_open = true;
                        interact.save_scene_name.clear();
                        interact.save_scene_inc_blend = false;
                        interact.save_scene_inc_levels = false;
                        interact.save_scene_inc_fx1 = false;
                        interact.save_scene_inc_fx2 = false;
                        interact.save_scene_playlists.clear();
                        interact.save_scene_feedback = None;
                    }
                } else if ui.button("Clear Search").clicked() {
                    interact.search_query.clear();
                }
            });
            return;
        }

        if interact.selected_scene_idx >= matching_scenes.len() {
            interact.selected_scene_idx = matching_scenes.len() - 1;
        }

        ScrollArea::vertical()
            .id_salt("scenes_browser_scroll")
            .auto_shrink([false, false])
            .show(ui, |ui| {
                for (vis_idx, (orig_idx, scene)) in matching_scenes.iter().enumerate() {
                    let is_selected = vis_idx == interact.selected_scene_idx;
                    let clicked = draw_scene_row(
                        ui,
                        *orig_idx,
                        vis_idx,
                        scene,
                        is_selected,
                        state.playlists,
                        interact,
                    );
                    if clicked {
                        interact.selected_scene_idx = vis_idx;
                    }
                }
            });
        return;
    }

    // If viewing a custom playlist, also show any Scenes tagged into that playlist above the preset list.
    let playlist_scenes: Vec<(usize, &SceneEntry)> = if let Some(ref pl_name) = active_playlist_name
    {
        state
            .playlists
            .scenes()
            .iter()
            .enumerate()
            .filter(|(_, s)| s.in_playlist(pl_name) && s.matches_search(&interact.search_query))
            .collect()
    } else {
        Vec::new()
    };

    if !playlist_scenes.is_empty() {
        let cap_h = (playlist_scenes.len().min(3) as f32 * 38.0).max(38.0);
        ScrollArea::vertical()
            .id_salt("playlist_tagged_scenes_scroll")
            .max_height(cap_h)
            .auto_shrink([false, true])
            .show(ui, |ui| {
                for (vis_idx, (orig_idx, scene)) in playlist_scenes.iter().enumerate() {
                    draw_scene_row(
                        ui,
                        *orig_idx,
                        vis_idx,
                        scene,
                        false,
                        state.playlists,
                        interact,
                    );
                }
            });
        if filtered_len > 0 {
            ui.separator();
        } else {
            return;
        }
    }

    if filtered_len == 0 {
        ui.add_space(16.0);
        ui.vertical_centered(|ui| {
            let empty_msg = match &interact.collection_filter {
                CollectionFilter::Favorites => {
                    "No Favorites match yet. Click `*` on any row (or `+Fav` on Deck A / Deck B) to star presets."
                }
                CollectionFilter::Playlist(_) => {
                    "This playlist is empty (or filtered out). Click `+List` on any preset, Scene, or Deck header to add items."
                }
                CollectionFilter::Scenes => "No Scenes match.",
                CollectionFilter::All => {
                    "No presets match the current search / weight / folder filter."
                }
            };
            ui.label(
                RichText::new(empty_msg)
                    .font(FontId::monospace(14.0))
                    .color(TEXT_MUTED),
            );
            ui.add_space(6.0);
            if ui.button("Show All Presets").clicked() {
                interact.search_query.clear();
                interact.weight_filter = WeightFilter::All;
                interact.folder_filter = None;
                interact.collection_filter = CollectionFilter::All;
            }
        });
        return;
    }

    // Virtualized scroll list (`show_rows`): renders ONLY visible rows (O(1) for 300 or 10,000 presets).
    // Disable drag-to-scroll on the list body so vertical mouse drags cleanly pick up preset rows
    // (mouse wheel and scrollbar dragging continue to scroll normally).
    let row_height = 34.0;
    ScrollArea::vertical()
        .id_salt("preset_browser_scroll")
        .scroll_source(egui::scroll_area::ScrollSource {
            scroll_bar: true,
            drag: egui::scroll_area::DragScroll::Never,
            mouse_wheel: true,
        })
        .auto_shrink([false, false])
        .show_rows(ui, row_height, filtered_len, |ui, row_range| {
            let row_stride = row_height + ui.spacing().item_spacing.y;
            if scroll_to {
                let sel = interact.selected_preset_idx.min(filtered_len - 1);
                let list_top_y = ui.cursor().top() - (row_range.start as f32 * row_stride);
                let target_y = list_top_y + (sel as f32 * row_stride);
                let target_rect = Rect::from_min_size(
                    egui::pos2(ui.cursor().left(), target_y),
                    Vec2::new(ui.available_width().max(10.0), row_height),
                );
                ui.scroll_to_rect(target_rect, None);
            }

            for vis_idx in row_range {
                let entry_idx = state.filtered_indices[vis_idx];
                let row = &state.all_presets[entry_idx];
                let is_selected = vis_idx == interact.selected_preset_idx;
                let on_deck_a = row.path == state.deck_a.preset_path;
                let on_deck_b = row.path == state.deck_b.preset_path;
                let is_fav = state.playlists.is_favorite(&row.rel_path);

                let is_being_dragged = interact
                    .dragging_preset
                    .as_ref()
                    .is_some_and(|d| d.active && d.rel_path == row.rel_path);
                let row_bg = if is_being_dragged {
                    BG_SURFACE_HOVER
                } else if is_selected {
                    BG_SURFACE_HOVER
                } else if vis_idx % 2 == 0 {
                    BG_CARD
                } else {
                    BG_ROW_ALT
                };
                let row_stroke = if is_being_dragged {
                    Stroke::new(1.0, COLOR_WARN)
                } else if is_selected {
                    Stroke::new(1.0, Color32::WHITE)
                } else {
                    Stroke::new(1.0, Color32::from_rgb(20, 20, 20))
                };

                let row_w = ui.available_width().max(200.0);
                let mut row_bg_resp: Option<egui::Response> = None;
                let mut row_button_down = false;
                let _frame_resp = ui.allocate_ui_with_layout(
                    Vec2::new(row_w, row_height),
                    Layout::left_to_right(Align::Center),
                    |ui| {
                        // Disable text selection on labels inside the row so clicking & dragging
                        // on the preset name, weight badge, or folder passes straight to row drag.
                        ui.style_mut().interaction.selectable_labels = false;

                        // Register row click + drag BEFORE child buttons so child buttons (`*`,
                        // `Load A`, `Load B`, `Hide`, `+List`) keep top hit-test priority.
                        let row_rect = Rect::from_min_size(ui.cursor().min, Vec2::new(row_w, row_height));
                        let drag_resp = ui.interact(
                            row_rect,
                            ui.make_persistent_id(("preset_row_drag", entry_idx)),
                            egui::Sense::click_and_drag(),
                        );
                        row_bg_resp = Some(drag_resp);

                        Frame::new()
                            .fill(row_bg)
                            .stroke(row_stroke)
                            .corner_radius(CornerRadius::ZERO)
                            .inner_margin(Margin::symmetric(8, 3))
                            .show(ui, |ui| {
                                ui.set_min_width((row_w - 18.0).max(160.0));
                                ui.set_min_height((row_height - 8.0).max(20.0));
                                ui.horizontal_centered(|ui| {
                                    let marker = if is_selected { ">" } else { " " };
                                    ui.label(
                                        RichText::new(marker)
                                            .font(FontId::monospace(14.0))
                                            .strong()
                                            .color(Color32::WHITE),
                                    );

                                    // One-click Favorite star toggle (guaranteed crisp ASCII `*`).
                                    let star_btn = if is_fav {
                                        egui::Button::new(
                                            RichText::new("*")
                                                .font(FontId::monospace(15.0))
                                                .strong()
                                                .color(Color32::BLACK),
                                        )
                                        .fill(COLOR_WARN)
                                        .min_size(Vec2::new(24.0, 22.0))
                                    } else {
                                        egui::Button::new(
                                            RichText::new("*")
                                                .font(FontId::monospace(14.0))
                                                .color(TEXT_MUTED),
                                        )
                                        .min_size(Vec2::new(24.0, 22.0))
                                    };
                                    let star_tip = if is_fav {
                                        "Remove from Favorites (Undo button appears in Status Strip)"
                                    } else {
                                        "Add to Favorites (saved to playlists.json)"
                                    };
                                    let star_resp = ui.add(star_btn).on_hover_text(star_tip);
                                    if star_resp.is_pointer_button_down_on() {
                                        row_button_down = true;
                                    }
                                    if star_resp.clicked() {
                                        interact.playlist_actions.push(
                                            PlaylistAction::ToggleFavorite {
                                                rel_path: row.rel_path.clone(),
                                                display_name: row.display_name.clone(),
                                            },
                                        );
                                    }

                                    // Stage 5C: Compact 48x27 (16:9) cached preview thumbnail inside
                                    // the 34 pt row (lazy off-thread decode, bounded <=256 GPU LRU).
                                    let thumb_tex = thumbs.get_or_request(&row.rel_path);
                                    let drag_active = interact
                                        .dragging_preset
                                        .as_ref()
                                        .is_some_and(|d| d.active);
                                    let thumb_border = if on_deck_a {
                                        ACCENT_DECK_A
                                    } else if on_deck_b {
                                        ACCENT_DECK_B
                                    } else {
                                        BORDER_SUBTLE
                                    };
                                    let (thumb_rect, thumb_resp) = ui.allocate_exact_size(
                                        Vec2::new(48.0, 27.0),
                                        egui::Sense::hover(),
                                    );
                                    if let Some(tex_id) = thumb_tex {
                                        egui::Image::new((tex_id, thumb_rect.size()))
                                            .corner_radius(CornerRadius::ZERO)
                                            .paint_at(ui, thumb_rect);
                                    } else {
                                        ui.painter().rect_filled(
                                            thumb_rect,
                                            2.0,
                                            Color32::BLACK,
                                        );
                                        ui.painter().text(
                                            thumb_rect.center(),
                                            egui::Align2::CENTER_CENTER,
                                            "---",
                                            FontId::monospace(9.5),
                                            Color32::from_rgb(76, 76, 76),
                                        );
                                    }
                                    ui.painter().rect_stroke(
                                        thumb_rect,
                                        2.0,
                                        Stroke::new(1.0, thumb_border),
                                        egui::StrokeKind::Inside,
                                    );
                                    if !drag_active {
                                        attach_preset_thumb_hover(
                                            thumb_resp,
                                            thumb_tex,
                                            &row.display_name,
                                            &row.folder,
                                        );
                                    }

                                    let (badge_bg, badge_fg) =
                                        complexity_colors(row.complexity.tier);
                                    Frame::new()
                                        .fill(badge_bg)
                                        .corner_radius(CornerRadius::ZERO)
                                        .inner_margin(Margin::symmetric(6, 1))
                                        .show(ui, |ui| {
                                            ui.label(
                                                RichText::new(format!(
                                                    "{:<6} {:>4}",
                                                    row.complexity.tier.label(),
                                                    row.complexity.enabled_shape_instances
                                                ))
                                                .font(FontId::monospace(12.0))
                                                .strong()
                                                .color(badge_fg),
                                            )
                                            .on_hover_text(
                                                "Estimated CPU/draw load (enabled shape instances; estimate only).",
                                            );
                                        });

                                    if on_deck_a {
                                        Frame::new()
                                            .fill(ACCENT_DECK_A.gamma_multiply(0.28))
                                            .stroke(Stroke::new(1.0, ACCENT_DECK_A))
                                            .corner_radius(CornerRadius::ZERO)
                                            .inner_margin(Margin::symmetric(4, 1))
                                            .show(ui, |ui| {
                                                ui.label(
                                                    RichText::new("A")
                                                        .font(FontId::monospace(11.5))
                                                        .strong()
                                                        .color(ACCENT_DECK_A),
                                                );
                                            });
                                    }
                                    if on_deck_b {
                                        Frame::new()
                                            .fill(ACCENT_DECK_B.gamma_multiply(0.28))
                                            .stroke(Stroke::new(1.0, ACCENT_DECK_B))
                                            .corner_radius(CornerRadius::ZERO)
                                            .inner_margin(Margin::symmetric(4, 1))
                                            .show(ui, |ui| {
                                                ui.label(
                                                    RichText::new("B")
                                                        .font(FontId::monospace(11.5))
                                                        .strong()
                                                        .color(ACCENT_DECK_B),
                                                );
                                            });
                                    }

                                    let is_hidden = state.playlists.is_hidden(&row.rel_path);
                                    if is_hidden {
                                        Frame::new()
                                            .fill(Color32::from_rgb(28, 22, 0))
                                            .stroke(Stroke::new(1.0, COLOR_WARN))
                                            .corner_radius(CornerRadius::ZERO)
                                            .inner_margin(Margin::symmetric(4, 1))
                                            .show(ui, |ui| {
                                                ui.label(
                                                    RichText::new("HIDDEN")
                                                        .font(FontId::monospace(10.5))
                                                        .strong()
                                                        .color(COLOR_WARN),
                                                );
                                            });
                                    }

                                    let name_max = if active_playlist_name.is_some() { 32 } else { 38 };
                                    let name_short = truncate_chars(&row.display_name, name_max);
                                    let name_resp = ui.label(
                                        RichText::new(name_short)
                                            .font(FontId::monospace(13.5))
                                            .strong()
                                            .color(if is_hidden { TEXT_MUTED } else { TEXT_PRIMARY }),
                                    );
                                    if !drag_active {
                                        attach_preset_thumb_hover(
                                            name_resp,
                                            thumb_tex,
                                            &row.display_name,
                                            &row.folder,
                                        );
                                    }

                                    let rtl_resp = ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                                        let btn_cluster_start_x = ui.cursor().max.x;
                                        let key_b = format!("row_load_b_{entry_idx}");
                                        if guarded_load_button(
                                            ui,
                                            "Load B",
                                            &key_b,
                                            air_b,
                                            load_guard,
                                            "Load preset into Deck B (2-click confirm if ON-AIR/MIXED; Shift+Click = hard cut)",
                                        ) {
                                            interact.selected_preset_idx = vis_idx;
                                            bus.trigger(
                                                param::DECK_B_LOAD_SELECTED,
                                                shift_held,
                                                true,
                                            );
                                        }

                                        let key_a = format!("row_load_a_{entry_idx}");
                                        if guarded_load_button(
                                            ui,
                                            "Load A",
                                            &key_a,
                                            air_a,
                                            load_guard,
                                            "Load preset into Deck A (2-click confirm if ON-AIR/MIXED; Shift+Click = hard cut)",
                                        ) {
                                            interact.selected_preset_idx = vis_idx;
                                            bus.trigger(
                                                param::DECK_A_LOAD_SELECTED,
                                                shift_held,
                                                true,
                                            );
                                        }

                                        // When viewing a custom playlist, allow quick Up/Down reorder & Remove.
                                        if let Some(ref pl_name) = active_playlist_name {
                                            if ui
                                                .button("x")
                                                .on_hover_text("Remove from this playlist")
                                                .clicked()
                                            {
                                                interact.playlist_actions.push(
                                                    PlaylistAction::RemoveFromPlaylist {
                                                        playlist_name: pl_name.clone(),
                                                        rel_path: row.rel_path.clone(),
                                                    },
                                                );
                                            }
                                            if ui
                                                .button("v")
                                                .on_hover_text("Move down in playlist order")
                                                .clicked()
                                            {
                                                interact.playlist_actions.push(
                                                    PlaylistAction::MoveInPlaylist {
                                                        playlist_name: pl_name.clone(),
                                                        rel_path: row.rel_path.clone(),
                                                        delta: 1,
                                                    },
                                                );
                                            }
                                            if ui
                                                .button("^")
                                                .on_hover_text("Move up in playlist order")
                                                .clicked()
                                            {
                                                interact.playlist_actions.push(
                                                    PlaylistAction::MoveInPlaylist {
                                                        playlist_name: pl_name.clone(),
                                                        rel_path: row.rel_path.clone(),
                                                        delta: -1,
                                                    },
                                                );
                                            }
                                        }

                                        if is_hidden {
                                            let unhide_btn = egui::Button::new(
                                                RichText::new("Unhide")
                                                    .font(FontId::monospace(12.0))
                                                    .strong()
                                                    .color(Color32::BLACK),
                                            )
                                            .fill(COLOR_OK);
                                            if ui
                                                .add(unhide_btn)
                                                .on_hover_text("Restore this preset to normal browser views")
                                                .clicked()
                                            {
                                                interact.playlist_actions.push(
                                                    PlaylistAction::UnhidePreset {
                                                        rel_path: row.rel_path.clone(),
                                                        display_name: row.display_name.clone(),
                                                    },
                                                );
                                            }
                                        } else if ui
                                            .add(egui::Button::new(
                                                RichText::new("Hide")
                                                    .font(FontId::monospace(11.5))
                                                    .color(TEXT_MUTED),
                                            ))
                                            .on_hover_text(
                                                "Hide this preset from the browser (manual only; reversible via Show Hidden or Undo)",
                                            )
                                            .clicked()
                                        {
                                            interact.playlist_actions.push(
                                                PlaylistAction::HidePreset {
                                                    rel_path: row.rel_path.clone(),
                                                    display_name: row.display_name.clone(),
                                                },
                                            );
                                        }

                                        ui.push_id(entry_idx, |ui| {
                                            draw_add_to_playlist_menu(
                                                ui,
                                                &row.rel_path,
                                                &row.display_name,
                                                state.playlists,
                                                interact,
                                            );
                                        });

                                        let btn_cluster_left_x = ui.cursor().max.x;
                                        let btn_cluster_rect = Rect::from_min_max(
                                            egui::pos2(btn_cluster_left_x, ui.min_rect().min.y),
                                            egui::pos2(btn_cluster_start_x, ui.min_rect().max.y),
                                        );

                                        ui.label(
                                            RichText::new(truncate_chars(&row.folder, 20))
                                                .font(FontId::monospace(12.0))
                                                .color(TEXT_MUTED),
                                        )
                                        .on_hover_text(&row.folder);
                                        btn_cluster_rect
                                    });
                                    if let Some(pos) = ui.input(|i| i.pointer.press_origin().or_else(|| i.pointer.interact_pos())) {
                                        if rtl_resp.inner.contains(pos) {
                                            row_button_down = true;
                                        }
                                    }
                                });
                            });
                    },
                );

                if let Some(resp) = row_bg_resp {
                    if resp.clicked() && !row_button_down {
                        interact.selected_preset_idx = vis_idx;
                    }
                    if !row_button_down
                        && interact.dragging_preset.is_none()
                        && !interact.any_modal_open()
                        && resp.is_pointer_button_down_on()
                        && ui.input(|i| i.pointer.primary_down())
                    {
                        if let Some(origin) = ui.input(|i| {
                            i.pointer
                                .press_origin()
                                .or_else(|| i.pointer.interact_pos())
                        }) {
                            interact.selected_preset_idx = vis_idx;
                            interact.dragging_preset = Some(PresetDragState {
                                rel_path: row.rel_path.clone(),
                                display_name: row.display_name.clone(),
                                origin,
                                last_pos: origin,
                                active: false,
                            });
                        }
                    }
                }
            }
        });
}

/// Renders one matched Deck A + Deck B Scene row with a bold cyan `SCENE` badge and safe `Recall` button.
fn draw_scene_row(
    ui: &mut egui::Ui,
    scene_idx: usize,
    vis_idx: usize,
    scene: &SceneEntry,
    is_selected: bool,
    playlists: &PlaylistStore,
    interact: &mut UiInteractionState,
) -> bool {
    let row_height = 34.0;
    let row_bg = if is_selected {
        BG_SURFACE_HOVER
    } else if vis_idx % 2 == 0 {
        BG_CARD
    } else {
        BG_ROW_ALT
    };
    let row_stroke = if is_selected {
        Stroke::new(1.5, ACCENT_DECK_A)
    } else {
        Stroke::NONE
    };
    let row_w = ui.available_width().max(200.0);
    let frame_resp = ui.allocate_ui_with_layout(
        Vec2::new(row_w, row_height),
        Layout::left_to_right(Align::Center),
        |ui| {
            Frame::new()
                .fill(row_bg)
                .stroke(row_stroke)
                .corner_radius(CornerRadius::ZERO)
                .inner_margin(Margin::symmetric(8, 3))
                .show(ui, |ui| {
                    ui.set_min_width((row_w - 18.0).max(160.0));
                    ui.set_min_height((row_height - 8.0).max(20.0));
                    ui.horizontal_centered(|ui| {
                        let marker = if is_selected { ">" } else { " " };
                        ui.label(
                            RichText::new(marker)
                                .font(FontId::monospace(15.0))
                                .strong()
                                .color(ACCENT_DECK_A),
                        );

                        // Bold cyan SCENE badge clearly distinguishes Scenes from single presets.
                        Frame::new()
                            .fill(BG_SURFACE_HOVER)
                            .stroke(Stroke::new(1.0, ACCENT_DECK_A))
                            .corner_radius(CornerRadius::ZERO)
                            .inner_margin(Margin::symmetric(6, 1))
                            .show(ui, |ui| {
                                ui.label(
                                    RichText::new("SCENE")
                                        .font(FontId::monospace(11.5))
                                        .strong()
                                        .color(ACCENT_DECK_A),
                                );
                            });

                        ui.label(
                            RichText::new(truncate_chars(&scene.name, 24))
                                .font(FontId::monospace(13.5))
                                .strong()
                                .color(TEXT_PRIMARY),
                        )
                        .on_hover_text(&scene.name);

                        ui.label(
                            RichText::new("A:")
                                .font(FontId::monospace(12.5))
                                .strong()
                                .color(ACCENT_DECK_A),
                        );
                        ui.label(
                            RichText::new(truncate_chars(&scene.deck_a_name, 20))
                                .font(FontId::monospace(12.0))
                                .color(TEXT_MUTED),
                        )
                        .on_hover_text(&scene.deck_a_rel_path);

                        ui.label(
                            RichText::new("+ B:")
                                .font(FontId::monospace(12.5))
                                .strong()
                                .color(ACCENT_DECK_B),
                        );
                        ui.label(
                            RichText::new(truncate_chars(&scene.deck_b_name, 20))
                                .font(FontId::monospace(12.0))
                                .color(TEXT_MUTED),
                        )
                        .on_hover_text(&scene.deck_b_rel_path);

                        // Optional audience-visible chips (only shown when saved on this Scene).
                        if let Some(bm) = scene.blend_mode {
                            let lbl = BlendMode::from_index(bm as usize).label();
                            Frame::new()
                                .fill(BG_SURFACE_HOVER)
                                .corner_radius(CornerRadius::ZERO)
                                .inner_margin(Margin::symmetric(5, 1))
                                .show(ui, |ui| {
                                    ui.label(
                                        RichText::new(lbl)
                                            .font(FontId::monospace(11.0))
                                            .color(TEXT_PRIMARY),
                                    );
                                });
                        }
                        if let Some(lvls) = scene.deck_levels {
                            Frame::new()
                                .fill(BG_SURFACE_HOVER)
                                .corner_radius(CornerRadius::ZERO)
                                .inner_margin(Margin::symmetric(5, 1))
                                .show(ui, |ui| {
                                    ui.label(
                                        RichText::new(format!(
                                            "{:.0}/{:.0}%",
                                            lvls[0] * 100.0,
                                            lvls[1] * 100.0
                                        ))
                                        .font(FontId::monospace(11.0))
                                        .color(COLOR_WARN),
                                    );
                                });
                        }
                        if scene.fx1_route.is_some() {
                            Frame::new()
                                .fill(BG_SURFACE_HOVER)
                                .corner_radius(CornerRadius::ZERO)
                                .inner_margin(Margin::symmetric(4, 1))
                                .show(ui, |ui| {
                                    ui.label(
                                        RichText::new("FX1")
                                            .font(FontId::monospace(11.0))
                                            .color(ACCENT_DECK_A),
                                    );
                                });
                        }
                        if scene.fx2_route.is_some() {
                            Frame::new()
                                .fill(BG_SURFACE_HOVER)
                                .corner_radius(CornerRadius::ZERO)
                                .inner_margin(Margin::symmetric(4, 1))
                                .show(ui, |ui| {
                                    ui.label(
                                        RichText::new("FX2")
                                            .font(FontId::monospace(11.0))
                                            .color(ACCENT_DECK_B),
                                    );
                                });
                        }

                        ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                            // 2-click Delete confirmation.
                            let armed = interact
                                .armed_delete_scene
                                .map(|(i, _)| i == scene_idx)
                                .unwrap_or(false);
                            let del_btn = if armed {
                                egui::Button::new(
                                    RichText::new("CONFIRM?").strong().color(Color32::BLACK),
                                )
                                .fill(COLOR_WARN)
                            } else {
                                egui::Button::new("Del")
                            };
                            if ui
                                .add(del_btn)
                                .on_hover_text("Delete this Scene from playlists.json (2-click confirm)")
                                .clicked()
                            {
                                if armed {
                                    interact.armed_delete_scene = None;
                                    interact.scene_actions.push(SceneAction::Delete(scene_idx));
                                } else {
                                    interact.armed_delete_scene =
                                        Some((scene_idx, Instant::now()));
                                }
                            }

                            // Tag Scene into playlists.
                            ui.push_id(("scene_pl_menu", scene_idx), |ui| {
                                let count = scene.playlist_names.len();
                                let lbl = if count > 0 {
                                    RichText::new(format!("List({count})"))
                                        .font(FontId::monospace(12.0))
                                        .strong()
                                        .color(ACCENT_DECK_A)
                                } else {
                                    RichText::new("+List")
                                        .font(FontId::monospace(12.0))
                                        .color(TEXT_MUTED)
                                };
                                ui.menu_button(lbl, |ui| {
                                    ui.label(
                                        RichText::new(format!("Tag Scene: {}", scene.name))
                                            .strong()
                                            .color(TEXT_PRIMARY),
                                    );
                                    ui.separator();
                                    if playlists.playlists().is_empty() {
                                        ui.label(
                                            RichText::new("No playlists yet. Click Lists to create one.")
                                                .color(TEXT_MUTED),
                                        );
                                    } else {
                                        for pl in playlists.playlists() {
                                            let mut member = scene.in_playlist(&pl.name);
                                            if ui.checkbox(&mut member, &pl.name).clicked() {
                                                interact.scene_actions.push(
                                                    SceneAction::ToggleInPlaylist {
                                                        scene_idx,
                                                        playlist_name: pl.name.clone(),
                                                    },
                                                );
                                            }
                                        }
                                    }
                                });
                            });

                            let recall_btn = egui::Button::new(
                                RichText::new("Recall").strong().color(Color32::BLACK),
                            )
                            .fill(ACCENT_DECK_A);
                            if ui
                                .add(recall_btn)
                                .on_hover_text(
                                    "Safe Scene recall: CUE deck(s) load now; ON-AIR/MIXED deck(s) and mixer options wait for Commit (Ctrl+Enter)",
                                )
                                .clicked()
                            {
                                interact.scene_actions.push(SceneAction::Recall(scene_idx));
                            }
                        });
                    });
                });
        },
    );
    frame_resp.response.interact(egui::Sense::click()).clicked()
}

/// Save Scene modal (`playlists.json`, Section 14) — pauses live performance keys; all options default OFF.
fn draw_save_scene_modal(
    ctx: &egui::Context,
    state: &ConsoleUiState<'_>,
    bus: &ControlBus,
    interact: &mut UiInteractionState,
) {
    let mut open = interact.save_scene_modal_open;
    let mut close_requested = false;
    let deck_a_is_test = state.deck_a.preset_rel_path.is_none();

    let cur_blend = BlendMode::from_index(
        bus.get_discrete_index(param::MIXER_BLEND_MODE, BLEND_MODE_COUNT),
    );
    let cur_a_pct = (bus.get(param::DECK_A_LEVEL) * 100.0).round() as u32;
    let cur_b_pct = (bus.get(param::DECK_B_LEVEL) * 100.0).round() as u32;
    let fx1_str = format_fx_route_label(
        bus.get_bool(param::MASTER_FX1_ROUTE_A),
        bus.get_bool(param::MASTER_FX1_ROUTE_B),
        bus.get_bool(param::MASTER_FX1_ROUTE_MASTER),
    );
    let fx2_str = format_fx_route_label(
        bus.get_bool(param::MASTER_FX2_ROUTE_A),
        bus.get_bool(param::MASTER_FX2_ROUTE_B),
        bus.get_bool(param::MASTER_FX2_ROUTE_MASTER),
    );

    egui::Window::new("Save Scene (playlists.json)")
        .open(&mut open)
        .collapsible(false)
        .resizable(false)
        .default_width(520.0)
        .show(ctx, |ui| {
            ui.label(
                RichText::new(
                    "Performance keys are paused while this window is open (Esc closes). A Scene always saves Deck A + Deck B; optional mixer settings start OFF.",
                )
                .font(FontId::monospace(12.5))
                .color(TEXT_MUTED),
            );
            ui.separator();

            // Always-saved Deck A + Deck B summary.
            Frame::new()
                .fill(BG_CARD)
                .corner_radius(CornerRadius::ZERO)
                .inner_margin(Margin::symmetric(10, 6))
                .stroke(Stroke::new(1.0, BORDER_SUBTLE))
                .show(ui, |ui| {
                    ui.horizontal(|ui| {
                        ui.label(
                            RichText::new("Deck A:")
                                .font(FontId::monospace(13.0))
                                .strong()
                                .color(ACCENT_DECK_A),
                        );
                        ui.label(
                            RichText::new(truncate_chars(state.deck_a.preset_name, 52))
                                .strong()
                                .color(TEXT_PRIMARY),
                        );
                    });
                    ui.horizontal(|ui| {
                        ui.label(
                            RichText::new("Deck B:")
                                .font(FontId::monospace(13.0))
                                .strong()
                                .color(ACCENT_DECK_B),
                        );
                        ui.label(
                            RichText::new(truncate_chars(state.deck_b.preset_name, 52))
                                .strong()
                                .color(TEXT_PRIMARY),
                        );
                    });
                });

            if deck_a_is_test {
                ui.add_space(4.0);
                ui.label(
                    RichText::new(
                        "Deck A is running the blank-shader test file. Load a real library preset on Deck A before saving a Scene.",
                    )
                    .strong()
                    .color(COLOR_ALERT),
                );
            }

            ui.add_space(6.0);
            let mut enter_submit = false;
            ui.horizontal(|ui| {
                ui.label(RichText::new("Scene name:").strong());
                let resp = ui.add(
                    egui::TextEdit::singleline(&mut interact.save_scene_name)
                        .desired_width(340.0)
                        .hint_text("e.g. Warm Glow + Fractal Drop"),
                );
                if resp.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter)) {
                    enter_submit = true;
                }
            });

            ui.add_space(6.0);
            ui.label(
                RichText::new("Optional audience-visible settings (all OFF by default):")
                    .font(FontId::monospace(12.5))
                    .strong()
                    .color(TEXT_MUTED),
            );
            ui.checkbox(
                &mut interact.save_scene_inc_blend,
                format!("Save blend mode (current: {})", cur_blend.label()),
            );
            ui.checkbox(
                &mut interact.save_scene_inc_levels,
                format!(
                    "Save deck levels (current: A {cur_a_pct}% / B {cur_b_pct}% — glides smoothly over 1.5 s)"
                ),
            );
            ui.checkbox(
                &mut interact.save_scene_inc_fx1,
                format!("Save FX1 routing (current: {fx1_str})"),
            );
            ui.checkbox(
                &mut interact.save_scene_inc_fx2,
                format!("Save FX2 routing (current: {fx2_str})"),
            );

            if !state.playlists.playlists().is_empty() {
                ui.add_space(4.0);
                ui.label(
                    RichText::new("Also show this Scene inside playlists (optional):")
                        .font(FontId::monospace(12.5))
                        .color(TEXT_MUTED),
                );
                ui.horizontal_wrapped(|ui| {
                    for pl in state.playlists.playlists() {
                        let mut ticked = interact
                            .save_scene_playlists
                            .iter()
                            .any(|p| p.eq_ignore_ascii_case(&pl.name));
                        if ui.checkbox(&mut ticked, &pl.name).clicked() {
                            if ticked {
                                interact.save_scene_playlists.push(pl.name.clone());
                            } else {
                                interact
                                    .save_scene_playlists
                                    .retain(|p| !p.eq_ignore_ascii_case(&pl.name));
                            }
                        }
                    }
                });
            }

            if let Some(ref msg) = interact.save_scene_feedback {
                ui.add_space(4.0);
                ui.label(
                    RichText::new(msg)
                        .font(FontId::monospace(12.5))
                        .strong()
                        .color(COLOR_WARN),
                );
            }

            ui.separator();
            ui.horizontal(|ui| {
                let can_save = !deck_a_is_test && !interact.save_scene_name.trim().is_empty();
                let save_btn = egui::Button::new(
                    RichText::new("Save Scene").strong().color(Color32::BLACK),
                )
                .fill(ACCENT_DECK_A);
                let clicked_save = ui.add_enabled(can_save, save_btn).clicked();
                if (clicked_save || (enter_submit && can_save)) && !deck_a_is_test {
                    interact.scene_actions.push(SceneAction::Save {
                        name: interact.save_scene_name.trim().to_string(),
                        include_blend: interact.save_scene_inc_blend,
                        include_levels: interact.save_scene_inc_levels,
                        include_fx1: interact.save_scene_inc_fx1,
                        include_fx2: interact.save_scene_inc_fx2,
                        playlist_names: interact.save_scene_playlists.clone(),
                    });
                }
                if ui.button("Cancel").clicked() {
                    close_requested = true;
                }
            });
        });

    if close_requested {
        open = false;
    }
    interact.save_scene_modal_open = open;
}

fn format_fx_route_label(a: bool, b: bool, m: bool) -> String {
    let mut parts = Vec::new();
    if a {
        parts.push("A");
    }
    if b {
        parts.push("B");
    }
    if m {
        parts.push("M");
    }
    if parts.is_empty() {
        "OFF".to_string()
    } else {
        format!("[{}]", parts.join("]["))
    }
}

/// Zero-layout-shift floating Pending Scene banner anchored cleanly above the 28 pt Status Strip.
/// Stays armed until explicit `Commit` (`Ctrl+Enter`), `Cancel` (`Esc`), or manual load of a queued deck.
fn draw_pending_scene_overlay(
    ctx: &egui::Context,
    pending: &PendingSceneSummary,
    interact: &mut UiInteractionState,
) {
    let mut parts: Vec<String> = Vec::new();
    if pending.queue_a {
        parts.push(format!("Deck A ({})", truncate_chars(&pending.deck_a_name, 18)));
    }
    if pending.queue_b {
        parts.push(format!("Deck B ({})", truncate_chars(&pending.deck_b_name, 18)));
    }
    if pending.queue_options {
        let mut opts = Vec::new();
        if pending.has_blend {
            opts.push("Blend");
        }
        if pending.has_levels {
            opts.push("Levels");
        }
        if pending.has_fx1 {
            opts.push("FX1");
        }
        if pending.has_fx2 {
            opts.push("FX2");
        }
        if !opts.is_empty() {
            parts.push(opts.join("+"));
        }
    }
    let summary = parts.join(" + ");

    egui::Area::new(egui::Id::unique("pending_scene_overlay"))
        .order(egui::Order::Foreground)
        .anchor(egui::Align2::CENTER_BOTTOM, Vec2::new(0.0, -34.0))
        .show(ctx, |ui| {
            Frame::new()
                .fill(Color32::BLACK)
                .stroke(Stroke::new(2.0, ACCENT_DECK_A))
                .corner_radius(CornerRadius::ZERO)
                .inner_margin(Margin::symmetric(12, 6))
                .show(ui, |ui| {
                    ui.horizontal(|ui| {
                        Frame::new()
                            .fill(ACCENT_DECK_A)
                            .corner_radius(CornerRadius::ZERO)
                            .inner_margin(Margin::symmetric(6, 2))
                            .show(ui, |ui| {
                                ui.label(
                                    RichText::new("PENDING SCENE")
                                        .font(FontId::monospace(12.0))
                                        .strong()
                                        .color(Color32::BLACK),
                                );
                            });

                        ui.label(
                            RichText::new(format!(
                                "\"{}\": queued {summary}",
                                truncate_chars(&pending.scene_name, 26)
                            ))
                            .font(FontId::monospace(13.0))
                            .strong()
                            .color(TEXT_PRIMARY),
                        );

                        let commit_btn = egui::Button::new(
                            RichText::new("Commit [Ctrl+Enter]")
                                .strong()
                                .color(Color32::BLACK),
                        )
                        .fill(COLOR_OK);
                        if ui
                            .add(commit_btn)
                            .on_hover_text(
                                "Confirm Load Safety and apply all queued Scene deck(s) and mixer options now",
                            )
                            .clicked()
                        {
                            interact.scene_actions.push(SceneAction::CommitPending);
                        }

                        if ui
                            .button("Cancel [Esc]")
                            .on_hover_text("Disarm pending Scene without changing on-air decks")
                            .clicked()
                        {
                            interact.scene_actions.push(SceneAction::CancelPending);
                        }
                    });
                });
        });
}

/// Compact dropdown menu (`+List` / `List(N)`) letting the user toggle a preset across any playlist.
fn draw_add_to_playlist_menu(
    ui: &mut egui::Ui,
    rel_path: &str,
    display_name: &str,
    playlists: &PlaylistStore,
    interact: &mut UiInteractionState,
) {
    let count = playlists.playlist_membership_count(rel_path);
    let btn_label = if count > 0 {
        RichText::new(format!("List({count})"))
            .font(FontId::monospace(12.0))
            .strong()
            .color(ACCENT_DECK_A)
    } else {
        RichText::new("+List")
            .font(FontId::monospace(12.0))
            .color(TEXT_MUTED)
    };
    ui.menu_button(btn_label, |ui| {
        ui.label(
            RichText::new(truncate_chars(display_name, 34))
                .strong()
                .color(TEXT_PRIMARY),
        );
        ui.separator();
        if playlists.playlists().is_empty() {
            ui.label(
                RichText::new("No playlists yet.")
                    .color(TEXT_MUTED)
                    .font(FontId::monospace(12.0)),
            );
        } else {
            for pl in playlists.playlists() {
                let mut member = playlists.playlist_contains(&pl.name, rel_path);
                if ui
                    .checkbox(&mut member, format!("{} ({})", pl.name, pl.presets.len()))
                    .clicked()
                {
                    interact
                        .playlist_actions
                        .push(PlaylistAction::ToggleInPlaylist {
                            playlist_name: pl.name.clone(),
                            rel_path: rel_path.to_string(),
                            display_name: display_name.to_string(),
                        });
                }
            }
        }
        ui.separator();
        if ui.button("+ New Playlist with this preset...").clicked() {
            interact.playlists_modal_open = true;
            interact.pending_add_on_create = Some((rel_path.to_string(), display_name.to_string()));
            ui.close();
        }
        ui.separator();
        if playlists.is_hidden(rel_path) {
            if ui
                .button(RichText::new("Unhide this preset").strong().color(COLOR_OK))
                .clicked()
            {
                interact.playlist_actions.push(PlaylistAction::UnhidePreset {
                    rel_path: rel_path.to_string(),
                    display_name: display_name.to_string(),
                });
                ui.close();
            }
        } else if ui
            .button(RichText::new("Hide this preset").color(COLOR_WARN))
            .on_hover_text(
                "Hide from browser views (manual only; never deletes the file; reversible via Show Hidden or Undo)",
            )
            .clicked()
        {
            interact.playlist_actions.push(PlaylistAction::HidePreset {
                rel_path: rel_path.to_string(),
                display_name: display_name.to_string(),
            });
            ui.close();
        }
    });
}

fn draw_playlists_modal(
    ctx: &egui::Context,
    playlists: &PlaylistStore,
    interact: &mut UiInteractionState,
) {
    // Expire 2-click delete confirmation after 3 seconds.
    if let Some((_, t)) = interact.armed_delete_playlist {
        if t.elapsed() >= LOAD_CONFIRM_WINDOW {
            interact.armed_delete_playlist = None;
        }
    }

    let mut open = interact.playlists_modal_open;
    let mut close_requested = false;
    egui::Window::new("Curated Playlists (playlists.json)")
        .open(&mut open)
        .collapsible(false)
        .resizable(true)
        .default_width(600.0)
        .default_height(430.0)
        .show(ctx, |ui| {
            ui.label(
                RichText::new(
                    "Performance keys are paused while this window is open (Esc closes). Create setlists like Traktor crates and step through them with < Prev / Next >.",
                )
                .font(FontId::monospace(12.5))
                .color(TEXT_MUTED),
            );
            ui.separator();

            let pending_label = interact
                .pending_add_on_create
                .as_ref()
                .map(|(_, n)| n.clone());
            if let Some(pending_name) = pending_label {
                ui.horizontal(|ui| {
                    ui.label(
                        RichText::new(format!(
                            "New playlist will include: {}",
                            truncate_chars(&pending_name, 48)
                        ))
                        .font(FontId::monospace(12.5))
                        .strong()
                        .color(ACCENT_DECK_A),
                    );
                    if ui.button("Clear").clicked() {
                        interact.pending_add_on_create = None;
                    }
                });
            }

            ui.horizontal(|ui| {
                ui.label("New playlist:");
                let resp = ui.add(
                    egui::TextEdit::singleline(&mut interact.new_playlist_name)
                        .desired_width(260.0)
                        .hint_text("e.g. Techno Warmup, Peak Drop..."),
                );
                let submit = ui.button("Create").clicked()
                    || (resp.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter)));
                if submit && !interact.new_playlist_name.trim().is_empty() {
                    let name = interact.new_playlist_name.trim().to_string();
                    let also_add = interact.pending_add_on_create.take();
                    interact.new_playlist_name.clear();
                    interact
                        .playlist_actions
                        .push(PlaylistAction::CreatePlaylist { name, also_add });
                }
            });

            ui.separator();
            ui.label(
                RichText::new(format!(
                    "Saved Playlists ({})  |  Favorites: {}",
                    playlists.playlists().len(),
                    playlists.favorite_count()
                ))
                .font(FontId::monospace(13.0))
                .color(TEXT_MUTED),
            );

            ScrollArea::vertical()
                .max_height(250.0)
                .auto_shrink([false, false])
                .show(ui, |ui| {
                    if playlists.playlists().is_empty() {
                        ui.add_space(12.0);
                        ui.label(
                            RichText::new("No custom playlists yet. Type a name above and click Create.")
                                .color(TEXT_MUTED),
                        );
                    }
                    for (idx, pl) in playlists.playlists().iter().enumerate() {
                        let row_bg = if idx % 2 == 0 {
                            BG_CARD
                        } else {
                            BG_ROW_ALT
                        };
                        Frame::new()
                            .fill(row_bg)
                            .inner_margin(Margin::symmetric(8, 5))
                            .show(ui, |ui| {
                                ui.horizontal(|ui| {
                                    if interact.renaming_playlist_idx == Some(idx) {
                                        let r = ui.add(
                                            egui::TextEdit::singleline(
                                                &mut interact.rename_playlist_draft,
                                            )
                                            .desired_width(220.0),
                                        );
                                        let save = ui.button("Save").clicked()
                                            || (r.lost_focus()
                                                && ui.input(|i| i.key_pressed(egui::Key::Enter)));
                                        if save {
                                            let new_name =
                                                interact.rename_playlist_draft.trim().to_string();
                                            interact.renaming_playlist_idx = None;
                                            interact.playlist_actions.push(
                                                PlaylistAction::RenamePlaylist { idx, new_name },
                                            );
                                        }
                                        if ui.button("Cancel").clicked() {
                                            interact.renaming_playlist_idx = None;
                                        }
                                    } else {
                                        ui.label(
                                            RichText::new(&pl.name)
                                                .font(FontId::monospace(14.0))
                                                .strong()
                                                .color(TEXT_PRIMARY),
                                        );
                                        ui.label(
                                            RichText::new(format!("({} presets)", pl.presets.len()))
                                                .font(FontId::monospace(12.5))
                                                .color(TEXT_MUTED),
                                        );

                                        ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                                            let armed = interact
                                                .armed_delete_playlist
                                                .map(|(i, _)| i == idx)
                                                .unwrap_or(false);
                                            let del_btn = if armed {
                                                egui::Button::new(
                                                    RichText::new("CONFIRM?")
                                                        .strong()
                                                        .color(Color32::BLACK),
                                                )
                                                .fill(COLOR_WARN)
                                            } else {
                                                egui::Button::new("Delete")
                                            };
                                            if ui.add(del_btn).clicked() {
                                                if armed {
                                                    interact.armed_delete_playlist = None;
                                                    interact.playlist_actions.push(
                                                        PlaylistAction::DeletePlaylist { idx },
                                                    );
                                                } else {
                                                    interact.armed_delete_playlist =
                                                        Some((idx, Instant::now()));
                                                }
                                            }

                                            if ui.button("Rename").clicked() {
                                                interact.renaming_playlist_idx = Some(idx);
                                                interact.rename_playlist_draft = pl.name.clone();
                                            }

                                            if ui.button("Open").clicked() {
                                                interact.collection_filter =
                                                    CollectionFilter::Playlist(pl.name.clone());
                                                close_requested = true;
                                            }
                                        });
                                    }
                                });
                            });
                    }
                });

            if let Some(ref msg) = interact.playlist_modal_feedback {
                ui.separator();
                ui.label(
                    RichText::new(msg)
                        .font(FontId::monospace(12.5))
                        .color(COLOR_WARN),
                );
            }
        });

    if close_requested {
        open = false;
    }
    interact.playlists_modal_open = open;
    if !open {
        interact.renaming_playlist_idx = None;
        interact.armed_delete_playlist = None;
    }
}

fn draw_keys_modal(
    ctx: &egui::Context,
    state: &ConsoleUiState<'_>,
    bus: &ControlBus,
    interact: &mut UiInteractionState,
) {
    let mut open = interact.keys_modal_open;
    egui::Window::new("Keys & MIDI Mappings (mappings.json)")
        .open(&mut open)
        .collapsible(false)
        .resizable(true)
        .default_width(720.0)
        .default_height(500.0)
        .show(ctx, |ui| {
            // Top tab bar: Keyboard vs MIDI Learn.
            ui.horizontal(|ui| {
                let kb_active = interact.mappings_tab == MappingsModalTab::Keyboard;
                let midi_active = interact.mappings_tab == MappingsModalTab::Midi;
                let kb_btn = if kb_active {
                    egui::Button::new(
                        RichText::new(format!("Keyboard ({})", bus.mappings.keyboard.len()))
                            .strong()
                            .color(Color32::BLACK),
                    )
                    .fill(ACCENT_DECK_A)
                } else {
                    egui::Button::new(format!("Keyboard ({})", bus.mappings.keyboard.len()))
                };
                if ui.add(kb_btn).clicked() {
                    interact.mappings_tab = MappingsModalTab::Keyboard;
                    interact.midi_learning_idx = None;
                }

                let midi_btn = if midi_active {
                    egui::Button::new(
                        RichText::new(format!("MIDI Learn ({})", bus.mappings.midi.len()))
                            .strong()
                            .color(Color32::BLACK),
                    )
                    .fill(COLOR_OK)
                } else {
                    egui::Button::new(format!("MIDI Learn ({})", bus.mappings.midi.len()))
                };
                if ui.add(midi_btn).clicked() {
                    interact.mappings_tab = MappingsModalTab::Midi;
                    interact.remapping_idx = None;
                }

                ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                    let last_seen_txt = match (state.midi_last_seen_channel, state.midi_last_seen_badge) {
                        (Some(ch), Some(badge)) => (
                            format!("Last MIDI: Ch {ch} ({badge})"),
                            if ch == 1 { ACCENT_DECK_A } else { COLOR_WARN },
                        ),
                        _ => ("Last MIDI: —".to_string(), TEXT_MUTED),
                    };
                    ui.label(
                        RichText::new(last_seen_txt.0)
                            .font(FontId::monospace(12.5))
                            .strong()
                            .color(last_seen_txt.1),
                    );
                });
            });
            ui.separator();

            match interact.mappings_tab {
                MappingsModalTab::Keyboard => {
                    ui.label(
                        RichText::new(
                            "Performance keys are paused while this window is open. Click Remap, then press your new key combo (Esc cancels).",
                        )
                        .font(FontId::monospace(12.5))
                        .color(TEXT_MUTED),
                    );
                    ui.label(
                        RichText::new(
                            "Fixed UI navigation keys:  / = Focus Search  |  Esc = Exit Search / Close  |  Up/Down = Select Preset Row",
                        )
                        .font(FontId::monospace(12.5))
                        .color(ACCENT_DECK_A),
                    );
                    ui.separator();

                    ScrollArea::vertical()
                        .id_salt("keys_modal_kb_scroll")
                        .max_height(320.0)
                        .auto_shrink([false, false])
                        .show(ui, |ui| {
                            for (idx, binding) in bus.mappings.keyboard.iter().enumerate() {
                                let is_capturing = interact.remapping_idx == Some(idx);
                                let row_bg = if is_capturing {
                                    BG_SURFACE_HOVER
                                } else if idx % 2 == 0 {
                                    BG_CARD
                                } else {
                                    BG_ROW_ALT
                                };
                                Frame::new()
                                    .fill(row_bg)
                                    .inner_margin(Margin::symmetric(8, 5))
                                    .show(ui, |ui| {
                                        ui.horizontal(|ui| {
                                            ui.label(
                                                RichText::new(binding.action_description())
                                                    .font(FontId::monospace(13.5))
                                                    .color(TEXT_PRIMARY),
                                            );

                                            ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                                                if is_capturing {
                                                    let btn = egui::Button::new(
                                                        RichText::new("Press key... (Esc)")
                                                            .strong()
                                                            .color(Color32::BLACK),
                                                    )
                                                    .fill(ACCENT_DECK_A);
                                                    if ui.add(btn).clicked() {
                                                        interact.remapping_idx = None;
                                                    }
                                                } else if ui.button("Remap").clicked() {
                                                    interact.remapping_idx = Some(idx);
                                                    interact.midi_learning_idx = None;
                                                    interact.remap_feedback = Some(format!(
                                                        "Listening for new key for `{}`...",
                                                        binding.action_description()
                                                    ));
                                                }

                                                Frame::new()
                                                    .fill(BG_CARD)
                                                    .stroke(Stroke::new(1.0, BORDER_SUBTLE))
                                                    .corner_radius(CornerRadius::ZERO)
                                                    .inner_margin(Margin::symmetric(8, 2))
                                                    .show(ui, |ui| {
                                                        ui.label(
                                                            RichText::new(binding.short_key_badge())
                                                                .font(FontId::monospace(13.5))
                                                                .strong()
                                                                .color(COLOR_WARN),
                                                        );
                                                    });
                                            });
                                        });
                                    });
                            }
                        });

                    ui.separator();
                    ui.horizontal(|ui| {
                        if ui.button("Reset Keyboard + MIDI Defaults").clicked() {
                            interact.request_reset_defaults = true;
                            interact.remapping_idx = None;
                            interact.midi_learning_idx = None;
                        }
                        if let Some(msg) = &interact.remap_feedback {
                            ui.label(
                                RichText::new(msg)
                                    .font(FontId::monospace(12.5))
                                    .color(COLOR_WARN),
                            );
                        }
                    });
                }

                MappingsModalTab::Midi => {
                    let conn_line = match state.midi_state {
                        MidiConnectionState::Connected { port_name } => (
                            format!("MIDI Port: {port_name}  |  Soft Takeover (Pickup) active on all faders & knobs"),
                            COLOR_OK,
                        ),
                        MidiConnectionState::PortBusy { message, .. } => (message.clone(), COLOR_WARN),
                        MidiConnectionState::Error { message } => (message.clone(), COLOR_ALERT),
                        MidiConnectionState::Disconnected => (
                            "No USB MIDI controller connected. Plug in your controller or select a port from the Top Bar MIDI menu.".to_string(),
                            TEXT_MUTED,
                        ),
                    };
                    ui.label(
                        RichText::new(conn_line.0)
                            .font(FontId::monospace(12.0))
                            .strong()
                            .color(conn_line.1),
                    );
                    ui.label(
                        RichText::new(
                            "Click Learn on any row, then move a knob, fader, or button on your MIDI controller (Esc cancels). Bindings are keyed by (Channel, Kind, Number) and saved to mappings.json.",
                        )
                        .font(FontId::monospace(12.0))
                        .color(TEXT_MUTED),
                    );
                    if let Some(ch) = state.midi_last_seen_channel {
                        if ch != 1 {
                            ui.label(
                                RichText::new(format!(
                                    "Heads up: your controller is sending on Channel {ch}, while the Launch Control XL MK2 default profile listens on Channel 1 (User Template 1)."
                                ))
                                .font(FontId::monospace(12.0))
                                .strong()
                                .color(COLOR_WARN),
                            );
                        }
                    }
                    ui.separator();

                    ScrollArea::vertical()
                        .id_salt("keys_modal_midi_scroll")
                        .max_height(300.0)
                        .auto_shrink([false, false])
                        .show(ui, |ui| {
                            for (idx, binding) in bus.mappings.midi.iter().enumerate() {
                                let is_learning = interact.midi_learning_idx == Some(idx);
                                let row_bg = if is_learning {
                                    BG_SURFACE_HOVER
                                } else if idx % 2 == 0 {
                                    BG_CARD
                                } else {
                                    BG_ROW_ALT
                                };
                                Frame::new()
                                    .fill(row_bg)
                                    .inner_margin(Margin::symmetric(8, 5))
                                    .show(ui, |ui| {
                                        ui.horizontal(|ui| {
                                            ui.label(
                                                RichText::new(binding.action_description())
                                                    .font(FontId::monospace(13.0))
                                                    .color(TEXT_PRIMARY),
                                            );
                                            Frame::new()
                                                .fill(BG_SURFACE_HOVER)
                                                .corner_radius(CornerRadius::ZERO)
                                                .inner_margin(Margin::symmetric(5, 1))
                                                .show(ui, |ui| {
                                                    ui.label(
                                                        RichText::new(binding.mode_badge())
                                                            .font(FontId::monospace(11.5))
                                                            .color(TEXT_MUTED),
                                                    );
                                                });

                                            ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                                                if ui
                                                    .button("x")
                                                    .on_hover_text("Remove this MIDI mapping")
                                                    .clicked()
                                                {
                                                    interact
                                                        .midi_mapping_actions
                                                        .push(MidiMappingAction::Delete(idx));
                                                    if interact.midi_learning_idx == Some(idx) {
                                                        interact.midi_learning_idx = None;
                                                    }
                                                }

                                                if is_learning {
                                                    let btn = egui::Button::new(
                                                        RichText::new("Move MIDI... (Esc)")
                                                            .strong()
                                                            .color(Color32::BLACK),
                                                    )
                                                    .fill(COLOR_OK);
                                                    if ui.add(btn).clicked() {
                                                        interact.midi_learning_idx = None;
                                                        interact.remap_feedback =
                                                            Some("MIDI Learn cancelled.".to_string());
                                                    }
                                                } else if ui.button("Learn").clicked() {
                                                    interact.midi_learning_idx = Some(idx);
                                                    interact.remapping_idx = None;
                                                    interact.remap_feedback = Some(format!(
                                                        "MIDI Learn: move any fader, knob, or button for `{}` (Esc cancels)...",
                                                        binding.action_description()
                                                    ));
                                                }

                                                Frame::new()
                                                    .fill(BG_CARD)
                                                    .stroke(Stroke::new(1.0, BORDER_SUBTLE))
                                                    .corner_radius(CornerRadius::ZERO)
                                                    .inner_margin(Margin::symmetric(8, 2))
                                                    .show(ui, |ui| {
                                                        ui.label(
                                                            RichText::new(binding.short_badge())
                                                                .font(FontId::monospace(13.0))
                                                                .strong()
                                                                .color(ACCENT_DECK_A),
                                                        );
                                                    });
                                            });
                                        });
                                    });
                            }
                        });

                    ui.separator();
                    ui.horizontal(|ui| {
                        ui.menu_button("+ Add Mapping", |ui| {
                            ScrollArea::vertical()
                                .max_height(260.0)
                                .show(ui, |ui| {
                                    for &(target, mode, steps) in MappingsConfig::midi_learnable_targets() {
                                        let label = target_display_name(target);
                                        if ui.button(label).clicked() {
                                            interact.midi_mapping_actions.push(
                                                MidiMappingAction::AddTargetAndLearn {
                                                    target: target.to_string(),
                                                    mode,
                                                    steps,
                                                },
                                            );
                                            ui.close();
                                        }
                                    }
                                });
                        });

                        if ui
                            .button("Load Launch Control XL MK2 Defaults")
                            .on_hover_text(
                                "Restore the verified 35-control Launch Control XL MK2 layout on Channel 1 (keeps your keyboard remaps intact)",
                            )
                            .clicked()
                        {
                            interact
                                .midi_mapping_actions
                                .push(MidiMappingAction::LoadLcxlDefaults);
                            interact.midi_learning_idx = None;
                        }

                        if let Some(msg) = &interact.remap_feedback {
                            ui.label(
                                RichText::new(msg)
                                    .font(FontId::monospace(12.0))
                                    .color(COLOR_WARN),
                            );
                        }
                    });
                }
            }
        });

    interact.keys_modal_open = open;
    if !open {
        interact.remapping_idx = None;
        interact.midi_learning_idx = None;
    }
}

fn draw_status_strip(
    ui: &mut egui::Ui,
    state: &ConsoleUiState<'_>,
    interact: &mut UiInteractionState,
) {
    ui.horizontal_centered(|ui| {
        ui.label(
            RichText::new(format!("Audio: {} Hz", state.audio_sample_rate))
                .font(FontId::monospace(13.0))
                .color(TEXT_MUTED),
        );
        ui.separator();

        // Active Load Safety / remap / hide / unfav toast takes priority, followed by live Soft Takeover pickup cue.
        let undo_hide_opt = interact
            .active_undo_hide()
            .map(|(r, n)| (r.to_string(), n.to_string()));
        let undo_unfav_opt = interact
            .active_undo_unfav()
            .map(|(r, n)| (r.to_string(), n.to_string()));
        if let Some(toast_msg) = interact.active_toast() {
            ui.label(
                RichText::new(format!("! {toast_msg}"))
                    .font(FontId::monospace(12.5))
                    .strong()
                    .color(COLOR_WARN),
            );
            if let Some((rel, name)) = undo_unfav_opt {
                let undo_btn = egui::Button::new(
                    RichText::new("Undo")
                        .font(FontId::monospace(12.0))
                        .strong()
                        .color(Color32::BLACK),
                )
                .fill(COLOR_WARN);
                if ui
                    .add(undo_btn)
                    .on_hover_text(format!("Restore `{name}` back to Favorites"))
                    .clicked()
                {
                    interact
                        .playlist_actions
                        .push(PlaylistAction::RestoreFavorite {
                            rel_path: rel,
                            display_name: name,
                        });
                    interact.clear_undo_unfav();
                }
            } else if let Some((rel, name)) = undo_hide_opt {
                let undo_btn = egui::Button::new(
                    RichText::new("Undo")
                        .font(FontId::monospace(12.0))
                        .strong()
                        .color(Color32::BLACK),
                )
                .fill(COLOR_WARN);
                if ui
                    .add(undo_btn)
                    .on_hover_text(format!("Restore `{name}` to browser views"))
                    .clicked()
                {
                    interact.playlist_actions.push(PlaylistAction::UnhidePreset {
                        rel_path: rel,
                        display_name: name,
                    });
                    interact.clear_undo_hide();
                }
            }
        } else if let Some((rel, name)) = undo_unfav_opt {
            ui.label(
                RichText::new(format!("Removed Fav: {}", truncate_chars(&name, 28)))
                    .font(FontId::monospace(12.0))
                    .color(TEXT_MUTED),
            );
            let undo_btn = egui::Button::new(
                RichText::new("Undo Unfav")
                    .font(FontId::monospace(12.0))
                    .strong()
                    .color(Color32::BLACK),
            )
            .fill(COLOR_WARN);
            if ui
                .add(undo_btn)
                .on_hover_text(format!("Restore `{name}` back to Favorites"))
                .clicked()
            {
                interact
                    .playlist_actions
                    .push(PlaylistAction::RestoreFavorite {
                        rel_path: rel,
                        display_name: name,
                    });
                interact.clear_undo_unfav();
            }
        } else if let Some((rel, name)) = undo_hide_opt {
            ui.label(
                RichText::new(format!("Hidden: {}", truncate_chars(&name, 30)))
                    .font(FontId::monospace(12.0))
                    .color(TEXT_MUTED),
            );
            let undo_btn = egui::Button::new(
                RichText::new("Undo Hide")
                    .font(FontId::monospace(12.0))
                    .strong()
                    .color(Color32::BLACK),
            )
            .fill(COLOR_WARN);
            if ui.add(undo_btn).clicked() {
                interact.playlist_actions.push(PlaylistAction::UnhidePreset {
                    rel_path: rel,
                    display_name: name,
                });
                interact.clear_undo_hide();
            }
        } else if let Some(pickup) = state.midi_pickup_hint {
            let target_lbl = target_display_name(&pickup.target);
            ui.label(
                RichText::new(format!(
                    "PICKUP [{}]: {} — move {} (MIDI {:.0}%, App {:.0}%)",
                    pickup.control_badge,
                    target_lbl,
                    pickup.direction_label(),
                    pickup.physical_norm * 100.0,
                    pickup.bus_norm * 100.0,
                ))
                .font(FontId::monospace(12.5))
                .strong()
                .color(COLOR_WARN),
            );
        } else if let Some(last) = state.last_load {
            if let Some(err) = &last.error {
                ui.label(
                    RichText::new(format!(
                        "Load error ({}): {}",
                        last.deck_label,
                        truncate_chars(err, 52)
                    ))
                    .font(FontId::monospace(13.0))
                    .strong()
                    .color(COLOR_ALERT),
                );
            } else {
                let (color, stall_tag) = if last.load_ms >= LOAD_STALL_ALERT_MS {
                    (COLOR_ALERT, " [STALL >=2fr]")
                } else if last.load_ms >= LOAD_STALL_WARN_MS {
                    (COLOR_WARN, " [STALL >1fr]")
                } else {
                    (TEXT_PRIMARY, "")
                };
                ui.label(
                    RichText::new(format!(
                        "Last load [{}]: {} ({:.1} ms){stall_tag}",
                        last.deck_label,
                        truncate_chars(&last.preset_name, 26),
                        last.load_ms
                    ))
                    .font(FontId::monospace(13.0))
                    .strong()
                    .color(color),
                );
            }
        } else {
            ui.label(
                RichText::new("Last load: —")
                    .font(FontId::monospace(13.0))
                    .color(TEXT_MUTED),
            );
        }

        ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
            let (keys_text, keys_color) = if interact.midi_learning_idx.is_some() {
                ("MIDI LEARN (Move control / Esc)", COLOR_OK)
            } else if interact.search_focused {
                ("KEYS PAUSED (Typing)", COLOR_WARN)
            } else if interact.keys_modal_open {
                ("KEYS PAUSED (Remap)", ACCENT_DECK_A)
            } else if interact.playlists_modal_open {
                ("KEYS PAUSED (Lists)", ACCENT_DECK_A)
            } else if interact.save_scene_modal_open {
                ("KEYS PAUSED (Scene)", ACCENT_DECK_A)
            } else if state.midi_force_held {
                ("MIDI FORCE ON-AIR HELD", COLOR_WARN)
            } else if state.scene_glide_active {
                ("SCENE LEVEL GLIDE...", ACCENT_DECK_A)
            } else {
                ("Keys: ACTIVE (/ Search)", COLOR_OK)
            };
            ui.label(
                RichText::new(keys_text)
                    .font(FontId::monospace(12.5))
                    .strong()
                    .color(keys_color),
            );
            ui.separator();
            ui.label(
                RichText::new(format!("Blank PBO: {:.0} us", state.blank_check_avg_us))
                    .font(FontId::monospace(12.5))
                    .color(TEXT_MUTED),
            );
            ui.separator();
            let gl_color = if state.gl_errors == 0 {
                COLOR_OK
            } else {
                COLOR_ALERT
            };
            ui.label(
                RichText::new(format!("GL Errors: {}", state.gl_errors))
                    .font(FontId::monospace(13.0))
                    .strong()
                    .color(gl_color),
            );
            ui.separator();
            ui.label(
                RichText::new(state.mappings_status)
                    .font(FontId::monospace(12.0))
                    .color(TEXT_MUTED),
            );
        });
    });
}

/// Read-only snapshot for Minimal Fullscreen Preset Browse Mode (Stage `4F`).
pub struct BrowseModeUiState<'a> {
    pub texture_id: TextureId,
    pub preset_name: &'a str,
    pub is_favorite: bool,
    pub position_1based: usize,
    pub total_presets: usize,
    pub scanning: bool,
    pub deck_aspect: f32,
    pub skip_notice: Option<&'a str>,
    pub jump_active: bool,
    pub jump_input: &'a str,
}

/// Optional mouse click emitted by the minimal Browse Mode HUD.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum BrowseHudAction {
    OpenJump,
    SubmitJump,
    CancelJump,
}

/// Draws the minimal fullscreen preset audition screen with only a compact top-right HUD pill
/// showing the active preset name and favorite status (`Left/Right` switch, `F` favorite, `G` jump, `Esc` exit).
pub fn draw_browse_mode_ui(
    ui: &mut egui::Ui,
    state: &BrowseModeUiState<'_>,
) -> Option<BrowseHudAction> {
    let mut hud_action: Option<BrowseHudAction> = None;
    let screen_rect = ui.ctx().content_rect();

    // 1. Pure black full-window canvas with aspect-preserving fullscreen preset visual.
    egui::CentralPanel::default()
        .frame(Frame::new().fill(Color32::BLACK).inner_margin(Margin::ZERO))
        .show(ui, |ui| {
            let avail = screen_rect.size();
            let aspect = if state.deck_aspect > 0.1 {
                state.deck_aspect
            } else {
                16.0 / 9.0
            };
            let (dst_w, dst_h) = if avail.x / avail.y.max(1.0) > aspect {
                let h = avail.y;
                (h * aspect, h)
            } else {
                let w = avail.x;
                (w, w / aspect)
            };
            let dst_rect = Rect::from_center_size(screen_rect.center(), Vec2::new(dst_w, dst_h));
            ui.painter().image(
                state.texture_id,
                dst_rect,
                Rect::from_min_max(egui::pos2(0.0, 1.0), egui::pos2(1.0, 0.0)),
                Color32::WHITE,
            );
        });

    // 2. Minimal semi-transparent top-right HUD pill (preset name + clear favorite badge).
    let border_color = if state.is_favorite {
        COLOR_WARN
    } else {
        Color32::WHITE
    };
    egui::Area::new(egui::Id::unique("browse_mode_hud"))
        .order(egui::Order::Foreground)
        .anchor(egui::Align2::RIGHT_TOP, Vec2::new(-16.0, 16.0))
        .show(ui.ctx(), |ui| {
            Frame::new()
                .fill(Color32::from_rgba_unmultiplied(0, 0, 0, 232))
                .stroke(Stroke::new(1.5, border_color))
                .corner_radius(CornerRadius::ZERO)
                .inner_margin(Margin::symmetric(12, 8))
                .show(ui, |ui| {
                    ui.vertical(|ui| {
                        ui.horizontal(|ui| {
                            if state.is_favorite {
                                Frame::new()
                                    .fill(COLOR_WARN)
                                    .corner_radius(CornerRadius::ZERO)
                                    .inner_margin(Margin::symmetric(7, 2))
                                    .show(ui, |ui| {
                                        ui.label(
                                            RichText::new("* FAV")
                                                .font(FontId::monospace(13.0))
                                                .strong()
                                                .color(Color32::BLACK),
                                        );
                                    });
                            } else {
                                Frame::new()
                                    .fill(BG_CARD)
                                    .stroke(Stroke::new(1.0, BORDER_SUBTLE))
                                    .corner_radius(CornerRadius::ZERO)
                                    .inner_margin(Margin::symmetric(7, 2))
                                    .show(ui, |ui| {
                                        ui.label(
                                            RichText::new("NOT FAV")
                                                .font(FontId::monospace(12.5))
                                                .color(TEXT_MUTED),
                                        );
                                    });
                            }

                            ui.label(
                                RichText::new(truncate_chars(state.preset_name, 64))
                                    .font(FontId::monospace(15.0))
                                    .strong()
                                    .color(TEXT_PRIMARY),
                            );
                        });

                        ui.add_space(2.0);
                        let pos_txt = if state.total_presets > 0 && state.position_1based > 0 {
                            if state.scanning {
                                format!(
                                    "{} / {} (scanning...)",
                                    state.position_1based, state.total_presets
                                )
                            } else {
                                format!("{} / {}", state.position_1based, state.total_presets)
                            }
                        } else if state.scanning {
                            "Scanning library...".to_string()
                        } else {
                            format!("{} presets", state.total_presets)
                        };
                        ui.horizontal(|ui| {
                            if ui
                                .add(
                                    egui::Button::new(
                                        RichText::new(&pos_txt)
                                            .font(FontId::monospace(12.0))
                                            .strong()
                                            .color(ACCENT_DECK_A),
                                    )
                                    .frame(false),
                                )
                                .on_hover_text("Click or press G to jump to a preset number")
                                .clicked()
                            {
                                hud_action = Some(BrowseHudAction::OpenJump);
                            }
                            ui.label(
                                RichText::new("|   <- / -> Switch   F Fav   G Jump   Esc Exit")
                                    .font(FontId::monospace(12.0))
                                    .color(TEXT_MUTED),
                            );
                        });
                        if state.jump_active {
                            ui.add_space(4.0);
                            Frame::new()
                                .fill(BG_CARD)
                                .stroke(Stroke::new(1.5, ACCENT_DECK_A))
                                .corner_radius(CornerRadius::ZERO)
                                .inner_margin(Margin::symmetric(8, 4))
                                .show(ui, |ui| {
                                    ui.horizontal(|ui| {
                                        ui.label(
                                            RichText::new("Jump to #:")
                                                .font(FontId::monospace(13.0))
                                                .strong()
                                                .color(ACCENT_DECK_A),
                                        );
                                        let display_digits = if state.jump_input.is_empty() {
                                            "_".to_string()
                                        } else {
                                            format!("{}_", state.jump_input)
                                        };
                                        ui.label(
                                            RichText::new(display_digits)
                                                .font(FontId::monospace(14.0))
                                                .strong()
                                                .color(TEXT_PRIMARY),
                                        );
                                        if ui
                                            .add(
                                                egui::Button::new(
                                                    RichText::new("Go")
                                                        .font(FontId::monospace(12.0))
                                                        .strong()
                                                        .color(Color32::BLACK),
                                                )
                                                .fill(ACCENT_DECK_A),
                                            )
                                            .clicked()
                                        {
                                            hud_action = Some(BrowseHudAction::SubmitJump);
                                        }
                                        if ui
                                            .add(egui::Button::new(
                                                RichText::new("Cancel")
                                                    .font(FontId::monospace(12.0)),
                                            ))
                                            .clicked()
                                        {
                                            hud_action = Some(BrowseHudAction::CancelJump);
                                        }
                                        ui.label(
                                            RichText::new("(type number, Enter = go, Esc = cancel)")
                                                .font(FontId::monospace(11.5))
                                                .color(TEXT_MUTED),
                                        );
                                    });
                                });
                        }
                        if let Some(notice) = state.skip_notice {
                            ui.label(
                                RichText::new(truncate_chars(notice, 68))
                                    .font(FontId::monospace(11.5))
                                    .color(COLOR_WARN),
                            );
                        }
                    });
                });
        });
    hud_action
}

/// Pure Stage 5B helper: returns `true` once pointer travel reaches the drag activation threshold.
pub(crate) fn should_activate_preset_drag(origin: egui::Pos2, current: egui::Pos2) -> bool {
    origin.distance(current) >= PRESET_DRAG_THRESHOLD_PT
}

/// Pure Stage 5B helper: hit-tests a pointer position against Deck A (`Some(true)`),
/// Deck B (`Some(false)`), or outside both decks (`None`).
pub(crate) fn hit_test_deck_drop(
    pos: egui::Pos2,
    deck_a_rect: Rect,
    deck_b_rect: Rect,
) -> Option<bool> {
    if deck_a_rect.is_positive() && deck_a_rect.contains(pos) {
        Some(true)
    } else if deck_b_rect.is_positive() && deck_b_rect.contains(pos) {
        Some(false)
    } else {
        None
    }
}

/// Tracks active browser-to-deck drag state, paints bright Deck A / Deck B drop highlights plus
/// a floating preset pill near the cursor, and emits a direct `PresetDropAction` on mouse release.
fn update_and_draw_preset_drag_overlay(
    ctx: &egui::Context,
    deck_a_rect: Rect,
    deck_b_rect: Rect,
    shift_held: bool,
    interact: &mut UiInteractionState,
) {
    if interact.dragging_preset.is_none() {
        return;
    }

    let (primary_down, pointer_pos, esc_pressed) = ctx.input(|i| {
        (
            i.pointer.primary_down(),
            i.pointer
                .interact_pos()
                .or_else(|| i.pointer.latest_pos())
                .or_else(|| i.pointer.hover_pos()),
            i.key_pressed(egui::Key::Escape),
        )
    });

    if interact.any_modal_open() || esc_pressed {
        interact.dragging_preset = None;
        return;
    }

    if let Some(drag) = interact.dragging_preset.as_mut() {
        if let Some(pos) = pointer_pos {
            drag.last_pos = pos;
            if !drag.active && should_activate_preset_drag(drag.origin, pos) {
                drag.active = true;
            }
        }
    }

    if !primary_down {
        if let Some(drag) = interact.dragging_preset.take() {
            if drag.active {
                let release_pos = pointer_pos.unwrap_or(drag.last_pos);
                if let Some(is_deck_a) = hit_test_deck_drop(release_pos, deck_a_rect, deck_b_rect) {
                    interact.drop_actions.push(PresetDropAction {
                        is_deck_a,
                        rel_path: drag.rel_path,
                        display_name: drag.display_name,
                        hard_cut: shift_held,
                    });
                }
            }
        }
        return;
    }

    let Some(drag) = interact.dragging_preset.as_ref() else {
        return;
    };
    if !drag.active {
        return;
    }

    ctx.set_cursor_icon(egui::CursorIcon::Grabbing);
    let cursor_pos = drag.last_pos;
    let hovered_deck = hit_test_deck_drop(cursor_pos, deck_a_rect, deck_b_rect);
    let painter = ctx.layer_painter(egui::LayerId::new(
        egui::Order::Tooltip,
        egui::Id::unique("preset_drag_drop_overlay"),
    ));

    // Paint clear drop-target frames on both decks (bright solid glow on the hovered deck).
    for (is_deck_a, rect, accent, deck_label) in [
        (true, deck_a_rect, ACCENT_DECK_A, "DECK A"),
        (false, deck_b_rect, ACCENT_DECK_B, "DECK B"),
    ] {
        if !rect.is_positive() {
            continue;
        }
        let is_hovered = hovered_deck == Some(is_deck_a);
        if is_hovered {
            painter.rect_filled(rect, 0.0, accent.gamma_multiply(0.16));
            painter.rect_stroke(
                rect,
                0.0,
                Stroke::new(3.0, accent),
                egui::StrokeKind::Inside,
            );
            let pill_text = if shift_held {
                format!("DROP ON {deck_label} (HARD CUT)")
            } else {
                format!("DROP ON {deck_label}")
            };
            let galley = painter.layout_no_wrap(
                pill_text,
                FontId::monospace(14.5),
                Color32::BLACK,
            );
            let pill_size = galley.size() + Vec2::new(22.0, 12.0);
            let pill_rect = Rect::from_center_size(rect.center(), pill_size);
            painter.rect_filled(pill_rect, 0.0, accent);
            painter.rect_stroke(
                pill_rect,
                0.0,
                Stroke::new(1.5, Color32::WHITE),
                egui::StrokeKind::Outside,
            );
            painter.galley(
                egui::pos2(
                    pill_rect.center().x - galley.size().x * 0.5,
                    pill_rect.center().y - galley.size().y * 0.5,
                ),
                galley,
                Color32::BLACK,
            );
        } else {
            painter.rect_stroke(
                rect,
                0.0,
                Stroke::new(1.8, accent.gamma_multiply(0.55)),
                egui::StrokeKind::Inside,
            );
        }
    }

    // Floating dark preset pill near the cursor (clamped inside window bounds).
    let pill_accent = match hovered_deck {
        Some(true) => ACCENT_DECK_A,
        Some(false) => ACCENT_DECK_B,
        None => COLOR_WARN,
    };
    let short_name = truncate_chars(&drag.display_name, 34);
    let sub_hint = match (hovered_deck, shift_held) {
        (Some(true), true) => "Release -> Deck A (Hard Cut)",
        (Some(true), false) => "Release -> Deck A (Direct Load)",
        (Some(false), true) => "Release -> Deck B (Hard Cut)",
        (Some(false), false) => "Release -> Deck B (Direct Load)",
        (None, _) => "Drag onto Deck A or Deck B (Esc to cancel)",
    };
    let title_galley =
        painter.layout_no_wrap(short_name, FontId::monospace(12.5), TEXT_PRIMARY);
    let hint_galley = painter.layout_no_wrap(
        sub_hint.to_string(),
        FontId::monospace(11.0),
        pill_accent,
    );
    let pill_w = title_galley.size().x.max(hint_galley.size().x) + 22.0;
    let pill_h = title_galley.size().y + hint_galley.size().y + 12.0;
    let bounds = ctx.content_rect();
    let px = (cursor_pos.x + 14.0).clamp(bounds.min.x + 6.0, (bounds.max.x - pill_w - 6.0).max(bounds.min.x + 6.0));
    let py = (cursor_pos.y + 14.0).clamp(bounds.min.y + 6.0, (bounds.max.y - pill_h - 6.0).max(bounds.min.y + 6.0));
    let pill_rect = Rect::from_min_size(egui::pos2(px, py), Vec2::new(pill_w, pill_h));

    painter.rect_filled(pill_rect, 0.0, Color32::from_rgba_unmultiplied(0, 0, 0, 242));
    painter.rect_stroke(
        pill_rect,
        0.0,
        Stroke::new(1.5, pill_accent),
        egui::StrokeKind::Inside,
    );
    let stripe = Rect::from_min_max(
        egui::pos2(pill_rect.min.x + 1.0, pill_rect.min.y + 1.0),
        egui::pos2(pill_rect.min.x + 5.0, pill_rect.max.y - 1.0),
    );
    painter.rect_filled(stripe, 0.0, pill_accent);
    painter.galley(
        egui::pos2(pill_rect.min.x + 12.0, pill_rect.min.y + 5.0),
        title_galley,
        TEXT_PRIMARY,
    );
    painter.galley(
        egui::pos2(pill_rect.min.x + 12.0, pill_rect.min.y + 22.0),
        hint_galley,
        pill_accent,
    );
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::f32::consts::{FRAC_PI_2, FRAC_PI_4};

    #[test]
    fn rotary_eq_knob_angles_and_vertical_drag_match_spec() {
        // 0.5 -> 12 o'clock (-PI/2)
        assert!((knob_norm_to_angle_rad(0.5) - (-FRAC_PI_2)).abs() < 1e-5);
        // 0.0 -> ~7:30 (-5*PI/4)
        assert!((knob_norm_to_angle_rad(0.0) - (-5.0 * FRAC_PI_4)).abs() < 1e-5);
        // 1.0 -> ~4:30 (+PI/4)
        assert!((knob_norm_to_angle_rad(1.0) - FRAC_PI_4).abs() < 1e-5);

        // Dragging UP (negative delta_y) increases value; dragging DOWN (positive delta_y) decreases it.
        let up = apply_knob_vertical_drag(0.5, -70.0, false);
        assert!((up - 1.0).abs() < 1e-5);
        let down = apply_knob_vertical_drag(0.5, 70.0, false);
        assert!(down.abs() < 1e-5);
        // Fine drag (Shift) moves 3x slower and clamps safely.
        let fine_up = apply_knob_vertical_drag(0.5, -42.0, true);
        assert!((fine_up - 0.6).abs() < 1e-5);
        assert_eq!(apply_knob_vertical_drag(0.9, -200.0, false), 1.0);
        assert_eq!(apply_knob_vertical_drag(0.1, 200.0, false), 0.0);
    }

    #[test]
    fn preset_drag_threshold_and_deck_drop_hit_test_match_spec() {
        let origin = egui::pos2(200.0, 500.0);
        assert!(!should_activate_preset_drag(origin, egui::pos2(203.0, 504.0))); // 5.0 pt < 6.0 pt
        assert!(should_activate_preset_drag(origin, egui::pos2(206.0, 500.0)));  // 6.0 pt >= 6.0 pt
        assert!(should_activate_preset_drag(origin, egui::pos2(200.0, 480.0)));  // 20.0 pt >= 6.0 pt

        let deck_a = Rect::from_min_max(egui::pos2(10.0, 62.0), egui::pos2(424.0, 362.0));
        let deck_b = Rect::from_min_max(egui::pos2(856.0, 62.0), egui::pos2(1270.0, 362.0));
        assert_eq!(hit_test_deck_drop(egui::pos2(200.0, 200.0), deck_a, deck_b), Some(true));
        assert_eq!(hit_test_deck_drop(egui::pos2(1000.0, 200.0), deck_a, deck_b), Some(false));
        assert_eq!(hit_test_deck_drop(egui::pos2(640.0, 200.0), deck_a, deck_b), None); // Master gap
        assert_eq!(hit_test_deck_drop(egui::pos2(200.0, 500.0), deck_a, deck_b), None); // Browser
    }

    #[test]
    fn simulated_egui_mouse_drag_from_row_name_drops_onto_deck_a() {
        let ctx = egui::Context::default();
        let mut interact = UiInteractionState::default();
        let deck_a_rect = Rect::from_min_max(egui::pos2(10.0, 60.0), egui::pos2(420.0, 360.0));
        let deck_b_rect = Rect::from_min_max(egui::pos2(860.0, 60.0), egui::pos2(1270.0, 360.0));
        let mut name_center = egui::Pos2::ZERO;
        let mut star_center = egui::Pos2::ZERO;

        let run_frame = |ctx: &egui::Context,
                         events: Vec<egui::Event>,
                         interact: &mut UiInteractionState,
                         name_center: &mut egui::Pos2,
                         star_center: &mut egui::Pos2| {
            let mut input = egui::RawInput::default();
            input.screen_rect = Some(Rect::from_min_size(
                egui::Pos2::ZERO,
                Vec2::new(1280.0, 720.0),
            ));
            input.events = events;
            let mut out = ctx.run_ui(input, |ui| {
                egui::CentralPanel::default().show(ui, |ui| {
                    ui.add_space(400.0);
                    ScrollArea::vertical()
                        .id_salt("test_preset_browser_scroll")
                        .scroll_source(egui::scroll_area::ScrollSource {
                            scroll_bar: true,
                            drag: egui::scroll_area::DragScroll::Never,
                            mouse_wheel: true,
                        })
                        .show_rows(ui, 34.0, 1, |ui, _| {
                            let row_w = ui.available_width().max(200.0);
                            let mut row_bg_resp = None;
                            let mut row_button_down = false;
                            ui.allocate_ui_with_layout(
                                Vec2::new(row_w, 34.0),
                                Layout::left_to_right(Align::Center),
                                |ui| {
                                    ui.style_mut().interaction.selectable_labels = false;
                                    let row_rect = Rect::from_min_size(
                                        ui.cursor().min,
                                        Vec2::new(row_w, 34.0),
                                    );
                                    row_bg_resp = Some(ui.interact(
                                        row_rect,
                                        ui.make_persistent_id(("preset_row_drag", 0_usize)),
                                        egui::Sense::click_and_drag(),
                                    ));
                                    Frame::new().show(ui, |ui| {
                                        ui.horizontal_centered(|ui| {
                                            let star_r = ui.button("*");
                                            *star_center = star_r.rect.center();
                                            if star_r.is_pointer_button_down_on() {
                                                row_button_down = true;
                                            }
                                            let name_r = ui
                                                .label("Martin - Fractal Explorer")
                                                .on_hover_text("Drag me");
                                            *name_center = name_r.rect.center();
                                        });
                                    });
                                },
                            );
                            if let Some(resp) = row_bg_resp {
                                if !row_button_down
                                    && interact.dragging_preset.is_none()
                                    && resp.is_pointer_button_down_on()
                                    && ui.input(|i| i.pointer.primary_down())
                                {
                                    if let Some(origin) = ui.input(|i| {
                                        i.pointer
                                            .press_origin()
                                            .or_else(|| i.pointer.interact_pos())
                                    }) {
                                        interact.dragging_preset = Some(PresetDragState {
                                            rel_path: "library/test.milk".to_string(),
                                            display_name: "Martin - Fractal Explorer".to_string(),
                                            origin,
                                            last_pos: origin,
                                            active: false,
                                        });
                                    }
                                }
                            }
                        });
                });
                update_and_draw_preset_drag_overlay(
                    ui.ctx(),
                    deck_a_rect,
                    deck_b_rect,
                    false,
                    interact,
                );
            });
            out.textures_delta.clear();
        };

        // Frame 0: lay out widgets so we know exact button & label coordinates.
        run_frame(&ctx, vec![], &mut interact, &mut name_center, &mut star_center);
        assert!(name_center.y > 390.0);

        // 1. Pressing on the `*` button must NOT start a row drag.
        run_frame(
            &ctx,
            vec![
                egui::Event::PointerMoved(star_center),
                egui::Event::PointerButton {
                    pos: star_center,
                    button: egui::PointerButton::Primary,
                    pressed: true,
                    modifiers: egui::Modifiers::NONE,
                },
            ],
            &mut interact,
            &mut name_center,
            &mut star_center,
        );
        assert!(interact.dragging_preset.is_none());
        run_frame(
            &ctx,
            vec![egui::Event::PointerButton {
                pos: star_center,
                button: egui::PointerButton::Primary,
                pressed: false,
                modifiers: egui::Modifiers::NONE,
            }],
            &mut interact,
            &mut name_center,
            &mut star_center,
        );

        // 2. Pressing directly on the preset name label, dragging to Deck A, and releasing MUST drop!
        run_frame(
            &ctx,
            vec![
                egui::Event::PointerMoved(name_center),
                egui::Event::PointerButton {
                    pos: name_center,
                    button: egui::PointerButton::Primary,
                    pressed: true,
                    modifiers: egui::Modifiers::NONE,
                },
            ],
            &mut interact,
            &mut name_center,
            &mut star_center,
        );
        assert!(
            interact.dragging_preset.is_some(),
            "Pressing on preset name label must arm PresetDragState"
        );

        let drop_pos = deck_a_rect.center();
        run_frame(
            &ctx,
            vec![egui::Event::PointerMoved(drop_pos)],
            &mut interact,
            &mut name_center,
            &mut star_center,
        );
        assert!(
            interact.dragging_preset.as_ref().is_some_and(|d| d.active),
            "Moving >= 6 pt must activate drag"
        );

        run_frame(
            &ctx,
            vec![egui::Event::PointerButton {
                pos: drop_pos,
                button: egui::PointerButton::Primary,
                pressed: false,
                modifiers: egui::Modifiers::NONE,
            }],
            &mut interact,
            &mut name_center,
            &mut star_center,
        );
        assert_eq!(interact.drop_actions.len(), 1);
        assert!(interact.drop_actions[0].is_deck_a);
        assert_eq!(interact.drop_actions[0].rel_path, "library/test.milk");
    }

    #[test]
    fn stage6b_fx_knobs_wrap_360_and_clamp_315_cleanly() {
        // Hue wraps seamlessly past 360° and below 0°.
        let wrapped_up = apply_fx_knob_drag(0.95, -30.0, false, FxKnobSweep::Full360Wrap);
        assert!((wrapped_up - 0.15).abs() < 1e-4, "expected wrap to ~0.15, got {wrapped_up}");
        let wrapped_dn = apply_fx_knob_drag(0.05, 30.0, false, FxKnobSweep::Full360Wrap);
        assert!((wrapped_dn - 0.85).abs() < 1e-4, "expected wrap to ~0.85, got {wrapped_dn}");

        // Wide 315° sweep clamps cleanly at 0.0 and 1.0.
        assert_eq!(apply_fx_knob_drag(0.95, -50.0, false, FxKnobSweep::Wide315), 1.0);
        assert_eq!(apply_fx_knob_drag(0.05, 50.0, false, FxKnobSweep::Wide315), 0.0);

        // Noon angle is -PI/2 for both bipolar center (0.5) and cyclic 0°.
        let noon = -std::f32::consts::FRAC_PI_2;
        assert!((fx_knob_norm_to_angle_rad(0.5, FxKnobSweep::Wide315) - noon).abs() < 1e-5);
        assert!((fx_knob_norm_to_angle_rad(0.0, FxKnobSweep::Full360Wrap) - noon).abs() < 1e-5);
    }
}

/// Attaches a crisp 256x144 hover preview popup when a cached thumbnail exists, or a compact
/// text tooltip when no thumbnail has been cached yet.
fn attach_preset_thumb_hover(
    resp: egui::Response,
    thumb_tex: Option<TextureId>,
    display_name: &str,
    folder: &str,
) {
    if let Some(tex_id) = thumb_tex {
        resp.on_hover_ui(|ui| {
            ui.set_max_width(268.0);
            ui.vertical(|ui| {
                ui.spacing_mut().item_spacing.y = 4.0;
                let (img_rect, _) =
                    ui.allocate_exact_size(Vec2::new(256.0, 144.0), egui::Sense::hover());
                egui::Image::new((tex_id, img_rect.size()))
                    .corner_radius(CornerRadius::ZERO)
                    .paint_at(ui, img_rect);
                ui.painter().rect_stroke(
                    img_rect,
                    4.0,
                    Stroke::new(1.0, BORDER_SUBTLE),
                    egui::StrokeKind::Inside,
                );
                ui.label(
                    RichText::new(display_name)
                        .font(FontId::monospace(12.0))
                        .strong()
                        .color(TEXT_PRIMARY),
                );
                ui.label(
                    RichText::new(format!("{folder}  |  Drag onto Deck A or B (Shift = Cut)"))
                        .font(FontId::monospace(10.5))
                        .color(TEXT_MUTED),
                );
            });
        });
    } else {
        resp.on_hover_text(format!(
            "{display_name}\nFolder: {folder}\nDrag onto Deck A or B to load directly (Shift = Hard Cut).\nTip: Run `--generate-thumbs` to cache Favorite previews."
        ));
    }
}

fn complexity_colors(tier: ComplexityTier) -> (Color32, Color32) {
    match tier {
        ComplexityTier::Light => (Color32::BLACK, COLOR_OK),
        ComplexityTier::Medium => (Color32::from_rgb(28, 22, 0), COLOR_WARN),
        ComplexityTier::Heavy => (Color32::from_rgb(110, 0, 0), Color32::WHITE),
    }
}

fn truncate_chars(s: &str, max_chars: usize) -> String {
    let mut iter = s.chars();
    let collected: String = iter.by_ref().take(max_chars).collect();
    if iter.next().is_some() {
        format!("{collected}...")
    } else {
        collected
    }
}
