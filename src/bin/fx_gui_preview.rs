//! Stage `6A` — Standalone FX Section GUI Preview (`fx_gui_preview.exe`).
//!
//! Renders ONLY the redesigned rotary-knob FX strip (`FX1` Color & Light + `FX2` Optics & Trails)
//! using the exact `nx1` brutalist monochrome terminal theme and custom zero-allocation
//! `EguiGlRenderer`, without touching `milkdrop-vj.exe`, `libprojectM`, audio, or MIDI.
//!
//! Run:
//!   `.\target\release\fx_gui_preview.exe`
//! Optional sanity check:
//!   `.\target\release\fx_gui_preview.exe --duration 3`

#[allow(dead_code)]
#[path = "../egui_renderer.rs"]
mod egui_renderer;

use std::f32::consts::{FRAC_PI_2, PI, TAU};
use std::num::NonZeroU32;
use std::sync::Arc;
use std::time::Instant;

use egui::{
    Align, Color32, CornerRadius, FontId, Frame, Layout, Margin, RichText, Stroke, TextStyle, Vec2,
};
use glow::HasContext;
use glutin::config::ConfigTemplateBuilder;
use glutin::context::{ContextApi, ContextAttributesBuilder, PossiblyCurrentContext, Version};
use glutin::display::GetGlDisplay;
use glutin::prelude::*;
use glutin::surface::{Surface, SwapInterval, WindowSurface};
use glutin_winit::{DisplayBuilder, GlWindow};
use raw_window_handle::HasWindowHandle;
use winit::application::ApplicationHandler;
use winit::dpi::LogicalSize;
use winit::event::{ElementState, KeyEvent, WindowEvent};
use winit::event_loop::{ActiveEventLoop, ControlFlow, EventLoop};
use winit::keyboard::{KeyCode, PhysicalKey};
use winit::window::{Window, WindowId};

use crate::egui_renderer::EguiGlRenderer;

// Exact nx1.info monochrome terminal palette (copied verbatim from `src/ui.rs`).
const BG_WINDOW: Color32 = Color32::BLACK;
const BG_PANEL: Color32 = Color32::BLACK;
const BG_CARD: Color32 = Color32::from_rgb(6, 6, 6);
const BG_SURFACE_HOVER: Color32 = Color32::from_rgb(24, 24, 24);
const BORDER_SUBTLE: Color32 = Color32::from_rgb(56, 56, 56);
const BORDER_STRONG: Color32 = Color32::from_rgb(130, 130, 130);
const TEXT_PRIMARY: Color32 = Color32::WHITE;
const TEXT_SECONDARY: Color32 = Color32::from_rgb(211, 211, 211);
const TEXT_MUTED: Color32 = Color32::from_rgb(142, 142, 142);

const ACCENT_FX1: Color32 = Color32::from_rgb(0, 229, 255); // Deck A / FX1 cyan keyline
const ACCENT_FX2: Color32 = Color32::from_rgb(255, 196, 0); // Deck B / FX2 amber keyline
const COLOR_INVERT: Color32 = Color32::from_rgb(220, 0, 180);

/// Sweep geometry for an FX rotary knob.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum KnobSweep {
    /// Wide `315°` (`1.75 * PI`) sweep from `~6:45` to `~5:15`, leaving a small `45°` bottom gap
    /// around 6 o'clock so 0% and 100% stay unmistakable while sweeping past 5 & 7 o'clock.
    Wide315,
    /// Full continuous `360°` (`TAU`) wrapping spin starting at `12 o'clock` (`0°`), wrapping
    /// seamlessly `359° <-> 0°` with no hard stop (ideal for Hue).
    Full360Wrap,
}

/// How the active value arc is drawn around a rotary knob.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum KnobArcMode {
    /// Arc fills clockwise from minimum (`6:45`) up to current value (`0%..100%`).
    Unipolar,
    /// Arc fills left or right from `12 o'clock` neutral (`-100%..+100%`).
    Bipolar,
    /// Arc fills clockwise from `12 o'clock` (`0°`) around the full circle (`0°..359°`).
    CyclicFromNoon,
}

/// Converts a normalized knob value (`0.0..=1.0`) to a screen-space angle in radians
/// (`0` = 3 o'clock, `+PI/2` = 6 o'clock, `-PI/2` = 12 o'clock).
fn fx_knob_norm_to_angle_rad(norm: f32, sweep: KnobSweep) -> f32 {
    match sweep {
        KnobSweep::Wide315 => {
            let clamped = norm.clamp(0.0, 1.0);
            -FRAC_PI_2 + (clamped - 0.5) * (1.75 * PI)
        }
        KnobSweep::Full360Wrap => {
            let wrapped = norm.rem_euclid(1.0);
            -FRAC_PI_2 + wrapped * TAU
        }
    }
}

/// Applies vertical drag (`delta_y < 0` = drag up = increase, `delta_y > 0` = drag down = decrease).
fn apply_fx_knob_drag(current: f32, delta_y: f32, fine: bool, sweep: KnobSweep) -> f32 {
    let px_full_scale = if fine { 440.0 } else { 150.0 };
    let raw = current - delta_y / px_full_scale;
    match sweep {
        KnobSweep::Wide315 => raw.clamp(0.0, 1.0),
        KnobSweep::Full360Wrap => raw.rem_euclid(1.0),
    }
}

#[derive(Clone, Copy, Debug)]
struct RouteState {
    deck_a: bool,
    deck_b: bool,
    master: bool,
}

impl Default for RouteState {
    fn default() -> Self {
        Self {
            deck_a: false,
            deck_b: false,
            master: true,
        }
    }
}

impl RouteState {
    fn any(self) -> bool {
        self.deck_a || self.deck_b || self.master
    }

    fn summary(self) -> String {
        let mut parts = Vec::new();
        if self.deck_a {
            parts.push("A");
        }
        if self.deck_b {
            parts.push("B");
        }
        if self.master {
            parts.push("M");
        }
        if parts.is_empty() {
            "OFF".to_string()
        } else {
            parts.join("+")
        }
    }
}

#[derive(Clone, Debug)]
struct FxPreviewState {
    // FX1 — Color & Light
    fx1_route: RouteState,
    hue: f32,            // 0.0..1.0 -> 0°..359° (Full360Wrap, default 0.0)
    colorize: f32,       // 0.0..=1.0 -> 0%..100% (Wide315, default 0.0)
    vibrance: f32,       // 0.0..=1.0 -> -100%..+100% (Wide315 bipolar, default 0.5)
    invert_latched: bool,
    invert_held: bool,   // Hold [X]
    invert_dark_safe: bool, // Keep #000000 black backgrounds dark

    // FX2 — Optics & Trails (exact 3-knob + 1-button symmetry)
    fx2_route: RouteState,
    trails: f32,         // 0.0..=1.0 -> 0%..100% (Wide315, default 0.0)
    rgb_prism: f32,      // 0.0..=1.0 -> 0%..100% (Wide315, default 0.0)
    fx2_slot3: f32,      // 0.0..=1.0 -> 0%..100% (Wide315, TBD slot #3, default 0.0)
    hit_latched: bool,
    hit_held: bool,      // Hold [Z]
    hit_momentary_mode: bool, // HLD vs LAT behavior preview

    // Preview window helper controls
    sim_width_pt: f32,
}

impl Default for FxPreviewState {
    fn default() -> Self {
        Self {
            fx1_route: RouteState::default(),
            hue: 0.0,
            colorize: 0.0,
            vibrance: 0.5,
            invert_latched: false,
            invert_held: false,
            invert_dark_safe: true,
            fx2_route: RouteState::default(),
            trails: 0.0,
            rgb_prism: 0.0,
            fx2_slot3: 0.0,
            hit_latched: false,
            hit_held: false,
            hit_momentary_mode: true,
            sim_width_pt: 1280.0,
        }
    }
}

impl FxPreviewState {
    fn invert_active(&self) -> bool {
        self.invert_latched || self.invert_held
    }

    fn hit_active(&self) -> bool {
        self.hit_latched || self.hit_held
    }

    fn reset_all(&mut self) {
        self.hue = 0.0;
        self.colorize = 0.0;
        self.vibrance = 0.5;
        self.invert_latched = false;
        self.invert_held = false;
        self.trails = 0.0;
        self.rgb_prism = 0.0;
        self.fx2_slot3 = 0.0;
        self.hit_latched = false;
        self.hit_held = false;
    }
}

fn apply_nx1_style(ctx: &egui::Context) {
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

    visuals.widgets.noninteractive.bg_fill = Color32::BLACK;
    visuals.widgets.noninteractive.weak_bg_fill = Color32::BLACK;
    visuals.widgets.noninteractive.bg_stroke = Stroke::new(1.0, BORDER_SUBTLE);
    visuals.widgets.noninteractive.fg_stroke = Stroke::new(1.0, TEXT_PRIMARY);
    visuals.widgets.noninteractive.corner_radius = CornerRadius::ZERO;

    visuals.widgets.inactive.bg_fill = Color32::BLACK;
    visuals.widgets.inactive.weak_bg_fill = Color32::BLACK;
    visuals.widgets.inactive.bg_stroke = Stroke::new(1.0, BORDER_SUBTLE);
    visuals.widgets.inactive.fg_stroke = Stroke::new(1.0, TEXT_SECONDARY);
    visuals.widgets.inactive.corner_radius = CornerRadius::ZERO;

    visuals.widgets.hovered.bg_fill = BG_SURFACE_HOVER;
    visuals.widgets.hovered.weak_bg_fill = BG_SURFACE_HOVER;
    visuals.widgets.hovered.bg_stroke = Stroke::new(1.0, Color32::WHITE);
    visuals.widgets.hovered.fg_stroke = Stroke::new(1.0, Color32::WHITE);
    visuals.widgets.hovered.corner_radius = CornerRadius::ZERO;

    visuals.widgets.active.bg_fill = Color32::from_rgb(48, 48, 48);
    visuals.widgets.active.weak_bg_fill = Color32::from_rgb(48, 48, 48);
    visuals.widgets.active.bg_stroke = Stroke::new(1.5, Color32::WHITE);
    visuals.widgets.active.fg_stroke = Stroke::new(1.0, Color32::WHITE);
    visuals.widgets.active.corner_radius = CornerRadius::ZERO;

    ctx.set_visuals(visuals);

    let mut style = (*ctx.global_style()).clone();
    style.text_styles.insert(TextStyle::Body, FontId::monospace(12.5));
    style.text_styles.insert(TextStyle::Button, FontId::monospace(11.5));
    style.text_styles.insert(TextStyle::Monospace, FontId::monospace(12.0));
    style.text_styles.insert(TextStyle::Small, FontId::monospace(10.5));
    style.spacing.item_spacing = Vec2::new(6.0, 4.0);
    ctx.set_global_style(style);
}

fn draw_route_block(
    ui: &mut egui::Ui,
    title: &str,
    accent: Color32,
    route: &mut RouteState,
    tooltip: &str,
) {
    ui.allocate_ui_with_layout(
        Vec2::new(68.0, 48.0),
        Layout::top_down(Align::Center),
        |ui| {
            ui.spacing_mut().item_spacing = Vec2::new(2.0, 4.0);
            ui.label(
                RichText::new(title)
                    .font(FontId::monospace(12.0))
                    .strong()
                    .color(if route.any() { accent } else { TEXT_MUTED }),
            )
            .on_hover_text(tooltip);

            ui.horizontal(|ui| {
                ui.spacing_mut().item_spacing.x = 2.0;
                for (lbl, flag, target_name) in [
                    ("A", &mut route.deck_a, "Deck A"),
                    ("B", &mut route.deck_b, "Deck B"),
                    ("M", &mut route.master, "Master"),
                ] {
                    let active = *flag;
                    let btn = if active {
                        egui::Button::new(
                            RichText::new(lbl)
                                .font(FontId::monospace(10.5))
                                .strong()
                                .color(Color32::BLACK),
                        )
                        .fill(accent)
                        .min_size(Vec2::new(19.0, 19.0))
                    } else {
                        egui::Button::new(
                            RichText::new(lbl)
                                .font(FontId::monospace(10.5))
                                .color(TEXT_MUTED),
                        )
                        .min_size(Vec2::new(19.0, 19.0))
                    };
                    if ui
                        .add(btn)
                        .on_hover_text(format!("Route {title} to {target_name}"))
                        .clicked()
                    {
                        *flag = !*flag;
                    }
                }
            });
        },
    );
}

#[allow(clippy::too_many_arguments)]
fn draw_fx_knob(
    ui: &mut egui::Ui,
    label: &str,
    value: &mut f32,
    default_val: f32,
    sweep: KnobSweep,
    arc_mode: KnobArcMode,
    accent: Color32,
    value_text: &str,
    tooltip: &str,
    shift_held: bool,
) {
    let knob_d = 32.0_f32;
    let col_w = 56.0_f32;

    ui.allocate_ui_with_layout(
        Vec2::new(col_w, 48.0),
        Layout::top_down(Align::Center),
        |ui| {
            ui.spacing_mut().item_spacing.y = 2.0;

            let (knob_rect, resp) =
                ui.allocate_exact_size(Vec2::splat(knob_d), egui::Sense::click_and_drag());

            if resp.double_clicked() {
                *value = default_val;
            } else if resp.dragged() {
                let dy = resp.drag_delta().y;
                if dy.abs() > 0.0 {
                    *value = apply_fx_knob_drag(*value, dy, shift_held, sweep);
                }
            }

            let cur_val = *value;
            let center = knob_rect.center();
            let outer_r = knob_d * 0.5 - 1.0;
            let arc_r = outer_r - 1.5;
            let cap_r = outer_r - 4.0;
            let painter = ui.painter();

            // Outer recessed black bezel.
            painter.circle_filled(center, outer_r, Color32::BLACK);
            painter.circle_stroke(center, outer_r, Stroke::new(1.0, BORDER_SUBTLE));

            // Subtle background track arc showing the knob's travel range.
            let track_stroke = Stroke::new(1.6, Color32::from_rgb(36, 36, 36));
            match sweep {
                KnobSweep::Wide315 => {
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
                KnobSweep::Full360Wrap => {
                    painter.circle_stroke(center, arc_r, track_stroke);
                }
            }

            // Crisp reference tick at 12 o'clock for bipolar & 360° wrapping knobs.
            if matches!(arc_mode, KnobArcMode::Bipolar | KnobArcMode::CyclicFromNoon) {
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
                KnobArcMode::Unipolar => cur_val > 0.008,
                KnobArcMode::Bipolar => (cur_val - 0.5).abs() > 0.012,
                KnobArcMode::CyclicFromNoon => cur_val > 0.004 && cur_val < 0.996,
            };

            if is_moved {
                let start_angle = match arc_mode {
                    KnobArcMode::Unipolar => fx_knob_norm_to_angle_rad(0.0, sweep),
                    KnobArcMode::Bipolar => -FRAC_PI_2,
                    KnobArcMode::CyclicFromNoon => -FRAC_PI_2,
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

            // Inner matte dark-grey knob cap (brightens subtly on hover/drag).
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

            resp.on_hover_text(format!(
                "{tooltip}\nCurrent: {value_text}\nDrag up/down (Shift = fine) | Double-click to reset."
            ));

            // Compact label directly underneath the knob.
            ui.label(
                RichText::new(label)
                    .font(FontId::monospace(10.5))
                    .color(if is_moved { TEXT_PRIMARY } else { TEXT_MUTED }),
            );
        },
    );
}

fn draw_fx_strip(ui: &mut egui::Ui, state: &mut FxPreviewState, shift_held: bool) {
    let strip_w = state.sim_width_pt.min(ui.available_width());

    // Center the simulated-width FX strip cleanly so the user sees exact 1280/1440/1920 proportions.
    ui.vertical_centered(|ui| {
        Frame::new()
            .fill(BG_PANEL)
            .stroke(Stroke::new(1.0, BORDER_SUBTLE))
            .corner_radius(CornerRadius::ZERO)
            .inner_margin(Margin::symmetric(10, 6))
            .show(ui, |ui| {
                ui.set_width((strip_w - 22.0).max(600.0));
                let half_w = ((ui.available_width() - 16.0) * 0.5).max(280.0);

                ui.horizontal_centered(|ui| {
                    ui.spacing_mut().item_spacing.x = 8.0;

                    // --- LEFT HALF: FX1 (Color & Light) ---
                    ui.allocate_ui_with_layout(
                        Vec2::new(half_w, 50.0),
                        Layout::left_to_right(Align::Center),
                        |ui| {
                            ui.spacing_mut().item_spacing.x = 12.0;

                            draw_route_block(
                                ui,
                                "FX1",
                                ACCENT_FX1,
                                &mut state.fx1_route,
                                "FX1 (Color & Light): assign to Deck A, Deck B, or Master",
                            );

                            let hue_deg = (state.hue * 360.0).round() as u32 % 360;
                            let hue_txt = format!("{hue_deg:>3}°");
                            draw_fx_knob(
                                ui,
                                "HUE",
                                &mut state.hue,
                                0.0,
                                KnobSweep::Full360Wrap,
                                KnobArcMode::CyclicFromNoon,
                                ACCENT_FX1,
                                &hue_txt,
                                "Hue Shift (0°-359°, full continuous 360° spin)",
                                shift_held,
                            );

                            let col_pct = (state.colorize * 100.0).round() as u32;
                            let col_txt = format!("{col_pct:>3}%");
                            draw_fx_knob(
                                ui,
                                "COL",
                                &mut state.colorize,
                                0.0,
                                KnobSweep::Wide315,
                                KnobArcMode::Unipolar,
                                ACCENT_FX1,
                                &col_txt,
                                "Colorize (0%-100% blacklight duotone anchored on Hue)",
                                shift_held,
                            );

                            let vib_pct = ((state.vibrance - 0.5) * 200.0).round() as i32;
                            let vib_txt = format!("{vib_pct:+4}%");
                            draw_fx_knob(
                                ui,
                                "VIB",
                                &mut state.vibrance,
                                0.5,
                                KnobSweep::Wide315,
                                KnobArcMode::Bipolar,
                                ACCENT_FX1,
                                &vib_txt,
                                "Vibrance / Black Crush (-100% dark mono | 0% neutral | +100% vivid + black crush)",
                                shift_held,
                            );

                            // Invert button + compact BLK (keep black background dark) toggle.
                            ui.allocate_ui_with_layout(
                                Vec2::new(62.0, 48.0),
                                Layout::top_down(Align::Center),
                                |ui| {
                                    ui.spacing_mut().item_spacing.y = 4.0;
                                    let inv_on = state.invert_active();
                                    let inv_btn = if inv_on {
                                        egui::Button::new(
                                            RichText::new("INV [X]")
                                                .font(FontId::monospace(10.5))
                                                .strong()
                                                .color(Color32::WHITE),
                                        )
                                        .fill(COLOR_INVERT)
                                        .min_size(Vec2::new(60.0, 22.0))
                                    } else {
                                        egui::Button::new(
                                            RichText::new("INV [X]")
                                                .font(FontId::monospace(10.5))
                                                .color(TEXT_PRIMARY),
                                        )
                                        .min_size(Vec2::new(60.0, 22.0))
                                    };
                                    if ui
                                        .add(inv_btn)
                                        .on_hover_text(
                                            "Color Invert. Click to latch, or hold [X] for momentary.",
                                        )
                                        .clicked()
                                    {
                                        state.invert_latched = !state.invert_latched;
                                    }

                                    let dark_on = state.invert_dark_safe;
                                    let dark_btn = if dark_on {
                                        egui::Button::new(
                                            RichText::new("BLK ON")
                                                .font(FontId::monospace(9.5))
                                                .strong()
                                                .color(Color32::BLACK),
                                        )
                                        .fill(ACCENT_FX1)
                                        .min_size(Vec2::new(60.0, 18.0))
                                    } else {
                                        egui::Button::new(
                                            RichText::new("BLK OFF")
                                                .font(FontId::monospace(9.5))
                                                .color(TEXT_MUTED),
                                        )
                                        .min_size(Vec2::new(60.0, 18.0))
                                    };
                                    if ui
                                        .add(dark_btn)
                                        .on_hover_text(
                                            "Black-Safe Invert: ON keeps #000000 void dark (Solarize/Dark Invert); OFF = classic full negative.",
                                        )
                                        .clicked()
                                    {
                                        state.invert_dark_safe = !state.invert_dark_safe;
                                    }
                                },
                            );
                        },
                    );

                    ui.separator();

                    // --- RIGHT HALF: FX2 (Optics & Trails — exact 3-knob + 1-button symmetry) ---
                    ui.allocate_ui_with_layout(
                        Vec2::new(half_w, 50.0),
                        Layout::left_to_right(Align::Center),
                        |ui| {
                            ui.spacing_mut().item_spacing.x = 12.0;

                            draw_route_block(
                                ui,
                                "FX2",
                                ACCENT_FX2,
                                &mut state.fx2_route,
                                "FX2 (Optics & Trails): assign to Deck A, Deck B, or Master",
                            );

                            let trl_pct = (state.trails * 100.0).round() as u32;
                            let trl_txt = format!("{trl_pct:>3}%");
                            draw_fx_knob(
                                ui,
                                "TRL",
                                &mut state.trails,
                                0.0,
                                KnobSweep::Wide315,
                                KnobArcMode::Unipolar,
                                ACCENT_FX2,
                                &trl_txt,
                                "Feedback Trails (0%-100%, safe hybrid decay using freed Freeze FBOs)",
                                shift_held,
                            );

                            let rgb_pct = (state.rgb_prism * 100.0).round() as u32;
                            let rgb_txt = format!("{rgb_pct:>3}%");
                            draw_fx_knob(
                                ui,
                                "RGB",
                                &mut state.rgb_prism,
                                0.0,
                                KnobSweep::Wide315,
                                KnobArcMode::Unipolar,
                                ACCENT_FX2,
                                &rgb_txt,
                                "RGB Prism (0%-100% radial chromatic aberration from center)",
                                shift_held,
                            );

                            let s3_pct = (state.fx2_slot3 * 100.0).round() as u32;
                            let s3_txt = format!("{s3_pct:>3}%");
                            draw_fx_knob(
                                ui,
                                "EDG",
                                &mut state.fx2_slot3,
                                0.0,
                                KnobSweep::Wide315,
                                KnobArcMode::Unipolar,
                                ACCENT_FX2,
                                &s3_txt,
                                "Blacklight Edge (0%-100% glowing color contour detection over #000000)",
                                shift_held,
                            );

                            // Symmetric FX2 action button stack mirroring FX1's [INV] + [BLK].
                            ui.allocate_ui_with_layout(
                                Vec2::new(62.0, 48.0),
                                Layout::top_down(Align::Center),
                                |ui| {
                                    ui.spacing_mut().item_spacing.y = 4.0;
                                    let hit_on = state.hit_active();
                                    let hit_btn = if hit_on {
                                        egui::Button::new(
                                            RichText::new("HIT [Z]")
                                                .font(FontId::monospace(10.5))
                                                .strong()
                                                .color(Color32::BLACK),
                                        )
                                        .fill(ACCENT_FX2)
                                        .min_size(Vec2::new(60.0, 22.0))
                                    } else {
                                        egui::Button::new(
                                            RichText::new("HIT [Z]")
                                                .font(FontId::monospace(10.5))
                                                .color(TEXT_PRIMARY),
                                        )
                                        .min_size(Vec2::new(60.0, 22.0))
                                    };
                                    let hit_resp = ui.add(hit_btn).on_hover_text(
                                        "FX2 Punch slot (TBD — e.g. RGB Prism Punch or Glitch Slice). Click or hold [Z].",
                                    );
                                    if state.hit_momentary_mode {
                                        if hit_resp.is_pointer_button_down_on() {
                                            state.hit_latched = true;
                                        } else if !state.hit_held {
                                            state.hit_latched = false;
                                        }
                                    } else if hit_resp.clicked() {
                                        state.hit_latched = !state.hit_latched;
                                    }

                                    let mode_lbl = if state.hit_momentary_mode {
                                        "MODE HLD"
                                    } else {
                                        "MODE LAT"
                                    };
                                    let mode_btn = egui::Button::new(
                                        RichText::new(mode_lbl)
                                            .font(FontId::monospace(9.5))
                                            .color(TEXT_MUTED),
                                    )
                                    .min_size(Vec2::new(60.0, 18.0));
                                    if ui
                                        .add(mode_btn)
                                        .on_hover_text(
                                            "Toggle button behavior preview: HLD (momentary) vs LAT (latch).",
                                        )
                                        .clicked()
                                    {
                                        state.hit_momentary_mode = !state.hit_momentary_mode;
                                        state.hit_latched = false;
                                    }
                                },
                            );
                        },
                    );
                });
            });

        ui.add_space(4.0);

        // Compact live readout bar directly underneath.
        Frame::new()
            .fill(BG_CARD)
            .stroke(Stroke::new(1.0, BORDER_SUBTLE))
            .corner_radius(CornerRadius::ZERO)
            .inner_margin(Margin::symmetric(10, 4))
            .show(ui, |ui| {
                ui.set_width((strip_w - 22.0).max(600.0));
                ui.horizontal_centered(|ui| {
                    ui.spacing_mut().item_spacing.x = 10.0;

                    let hue_deg = (state.hue * 360.0).round() as u32 % 360;
                    let col_pct = (state.colorize * 100.0).round() as u32;
                    let vib_pct = ((state.vibrance - 0.5) * 200.0).round() as i32;
                    let trl_pct = (state.trails * 100.0).round() as u32;
                    let rgb_pct = (state.rgb_prism * 100.0).round() as u32;
                    let s3_pct = (state.fx2_slot3 * 100.0).round() as u32;

                    let fx1_r = state.fx1_route.summary();
                    let fx2_r = state.fx2_route.summary();
                    let inv_lbl = if state.invert_active() {
                        if state.invert_dark_safe {
                            "INV ON(BLK)"
                        } else {
                            "INV ON(NEG)"
                        }
                    } else if state.invert_dark_safe {
                        "INV OFF(BLK)"
                    } else {
                        "INV OFF(NEG)"
                    };
                    let hit_lbl = if state.hit_active() { "HIT ON" } else { "HIT OFF" };

                    ui.label(
                        RichText::new(format!("FX1[{fx1_r}]"))
                            .font(FontId::monospace(11.0))
                            .color(if state.fx1_route.any() { ACCENT_FX1 } else { TEXT_MUTED }),
                    );
                    ui.label(
                        RichText::new(format!("HUE {hue_deg:>3}°"))
                            .font(FontId::monospace(11.0))
                            .color(if hue_deg > 0 { ACCENT_FX1 } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(format!("COL {col_pct:>3}%"))
                            .font(FontId::monospace(11.0))
                            .color(if col_pct > 0 { ACCENT_FX1 } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(format!("VIB {vib_pct:+4}%"))
                            .font(FontId::monospace(11.0))
                            .color(if vib_pct != 0 { ACCENT_FX1 } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(inv_lbl)
                            .font(FontId::monospace(11.0))
                            .color(if state.invert_active() { COLOR_INVERT } else { TEXT_MUTED }),
                    );

                    ui.separator();

                    ui.label(
                        RichText::new(format!("FX2[{fx2_r}]"))
                            .font(FontId::monospace(11.0))
                            .color(if state.fx2_route.any() { ACCENT_FX2 } else { TEXT_MUTED }),
                    );
                    ui.label(
                        RichText::new(format!("TRL {trl_pct:>3}%"))
                            .font(FontId::monospace(11.0))
                            .color(if trl_pct > 0 { ACCENT_FX2 } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(format!("RGB {rgb_pct:>3}%"))
                            .font(FontId::monospace(11.0))
                            .color(if rgb_pct > 0 { ACCENT_FX2 } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(format!("EDG {s3_pct:>3}%"))
                            .font(FontId::monospace(11.0))
                            .color(if s3_pct > 0 { ACCENT_FX2 } else { TEXT_SECONDARY }),
                    );
                    ui.label(
                        RichText::new(hit_lbl)
                            .font(FontId::monospace(11.0))
                            .color(if state.hit_active() { ACCENT_FX2 } else { TEXT_MUTED }),
                    );
                });
            });
    });
}

struct PreviewApp {
    max_duration_secs: Option<f64>,
    state: FxPreviewState,
    window: Option<Window>,
    gl_surface: Option<Surface<WindowSurface>>,
    gl_context: Option<PossiblyCurrentContext>,
    gl: Option<Arc<glow::Context>>,
    egui_ctx: Option<egui::Context>,
    egui_winit: Option<egui_winit::State>,
    egui_renderer: Option<EguiGlRenderer>,
    start_time: Instant,
    frame_count: u64,
    gl_errors: u64,
}

impl PreviewApp {
    fn new(max_duration_secs: Option<f64>) -> Self {
        Self {
            max_duration_secs,
            state: FxPreviewState::default(),
            window: None,
            gl_surface: None,
            gl_context: None,
            gl: None,
            egui_ctx: None,
            egui_winit: None,
            egui_renderer: None,
            start_time: Instant::now(),
            frame_count: 0,
            gl_errors: 0,
        }
    }

    fn init_gl(&mut self, event_loop: &ActiveEventLoop) -> Result<(), String> {
        let window_attrs = Window::default_attributes()
            .with_title("milkdrop-vj — Stage 6A FX GUI Preview (Esc to close)")
            .with_inner_size(LogicalSize::new(1280.0_f64, 175.0_f64))
            .with_min_inner_size(LogicalSize::new(920.0_f64, 150.0_f64));

        let template = ConfigTemplateBuilder::new().with_alpha_size(8);
        let (window_opt, gl_config) = DisplayBuilder::new()
            .with_window_attributes(Some(window_attrs))
            .build(event_loop, template, |configs| {
                configs
                    .reduce(|best, cand| {
                        if cand.num_samples() < best.num_samples() {
                            cand
                        } else {
                            best
                        }
                    })
                    .expect("No suitable OpenGL pixel format found")
            })
            .map_err(|e| format!("Failed to create preview window: {e}"))?;

        let window = window_opt.ok_or_else(|| "DisplayBuilder returned no window".to_string())?;
        let raw_window_handle = window
            .window_handle()
            .map_err(|e| format!("Failed to get window handle: {e}"))?
            .as_raw();
        let gl_display = gl_config.display();

        let ctx_attrs = ContextAttributesBuilder::new()
            .with_context_api(ContextApi::OpenGl(Some(Version::new(3, 3))))
            .build(Some(raw_window_handle));
        let not_current = unsafe {
            gl_display
                .create_context(&gl_config, &ctx_attrs)
                .map_err(|e| format!("Failed to create OpenGL 3.3 Core context: {e}"))?
        };
        let surface_attrs = window
            .build_surface_attributes(Default::default())
            .map_err(|e| format!("Failed to build surface attributes: {e}"))?;
        let gl_surface = unsafe {
            gl_display
                .create_window_surface(&gl_config, &surface_attrs)
                .map_err(|e| format!("Failed to create window surface: {e}"))?
        };
        let gl_context = not_current
            .make_current(&gl_surface)
            .map_err(|e| format!("Failed to make context current: {e}"))?;
        let _ = gl_surface
            .set_swap_interval(&gl_context, SwapInterval::Wait(NonZeroU32::new(1).unwrap()));

        let gl = Arc::new(unsafe {
            glow::Context::from_loader_function_cstr(|sym| gl_display.get_proc_address(sym))
        });

        let egui_renderer = EguiGlRenderer::new(Arc::clone(&gl))?;
        let egui_ctx = egui::Context::default();
        apply_nx1_style(&egui_ctx);
        let egui_winit = egui_winit::State::new(
            egui_ctx.clone(),
            egui::ViewportId::ROOT,
            event_loop,
            Some(window.scale_factor() as f32),
            event_loop.system_theme(),
            Some(egui_renderer.max_texture_side()),
        );

        self.window = Some(window);
        self.gl_surface = Some(gl_surface);
        self.gl_context = Some(gl_context);
        self.gl = Some(gl);
        self.egui_ctx = Some(egui_ctx);
        self.egui_winit = Some(egui_winit);
        self.egui_renderer = Some(egui_renderer);
        self.start_time = Instant::now();
        Ok(())
    }

    fn render_frame(&mut self) {
        let (
            Some(window),
            Some(gl_surface),
            Some(gl_context),
            Some(gl),
            Some(egui_ctx),
            Some(egui_winit),
            Some(egui_renderer),
        ) = (
            self.window.as_ref(),
            self.gl_surface.as_ref(),
            self.gl_context.as_ref(),
            self.gl.as_ref(),
            self.egui_ctx.as_ref(),
            self.egui_winit.as_mut(),
            self.egui_renderer.as_mut(),
        )
        else {
            return;
        };

        let size = window.inner_size();
        if size.width == 0 || size.height == 0 {
            return;
        }

        let _ = gl_context.make_current(gl_surface);
        unsafe {
            gl.viewport(0, 0, size.width as i32, size.height as i32);
            gl.clear_color(0.0, 0.0, 0.0, 1.0);
            gl.clear(glow::COLOR_BUFFER_BIT);
        }

        let raw_input = egui_winit.take_egui_input(window);
        let full_output = egui_ctx.run_ui(raw_input, |ui| {
            let shift_held = ui.input(|i| i.modifiers.shift);
            egui::Panel::top("preview_toolbar")
                .exact_size(28.0)
                .frame(
                    Frame::new()
                        .fill(BG_CARD)
                        .inner_margin(Margin::symmetric(10, 4))
                        .stroke(Stroke::new(1.0, BORDER_SUBTLE)),
                )
                .show(ui, |ui| {
                    ui.horizontal_centered(|ui| {
                        ui.label(
                            RichText::new("FX GUI PREVIEW (6A)")
                                .font(FontId::monospace(11.0))
                                .strong()
                                .color(TEXT_PRIMARY),
                        );
                        ui.separator();
                        ui.label(
                            RichText::new("Width:")
                                .font(FontId::monospace(11.0))
                                .color(TEXT_MUTED),
                        );
                        for (lbl, w) in [("1280pt", 1280.0_f32), ("1440pt", 1440.0), ("1920pt", 1920.0)] {
                            let sel = (self.state.sim_width_pt - w).abs() < 1.0;
                            let btn = if sel {
                                egui::Button::new(
                                    RichText::new(lbl)
                                        .font(FontId::monospace(10.5))
                                        .strong()
                                        .color(Color32::BLACK),
                                )
                                .fill(Color32::WHITE)
                            } else {
                                egui::Button::new(
                                    RichText::new(lbl)
                                        .font(FontId::monospace(10.5))
                                        .color(TEXT_SECONDARY),
                                )
                            };
                            if ui.add(btn).clicked() {
                                self.state.sim_width_pt = w;
                            }
                        }
                        ui.separator();
                        if ui
                            .add(egui::Button::new(
                                RichText::new("RESET ALL")
                                    .font(FontId::monospace(10.5))
                                    .color(TEXT_PRIMARY),
                            ))
                            .clicked()
                        {
                            self.state.reset_all();
                        }
                        ui.with_layout(Layout::right_to_left(Align::Center), |ui| {
                            ui.label(
                                RichText::new("Drag up/down | Shift=fine | Dbl-click=reset | [X]=INV [Z]=HIT | Esc=quit")
                                    .font(FontId::monospace(10.0))
                                    .color(TEXT_MUTED),
                            );
                        });
                    });
                });

            egui::CentralPanel::default()
                .frame(Frame::new().fill(BG_WINDOW).inner_margin(Margin::symmetric(8, 12)))
                .show(ui, |ui| {
                    draw_fx_strip(ui, &mut self.state, shift_held);
                });
        });

        egui_winit.handle_platform_output(window, full_output.platform_output);
        let clipped = egui_ctx.tessellate(full_output.shapes, full_output.pixels_per_point);
        egui_renderer.paint(
            [size.width, size.height],
            full_output.pixels_per_point,
            &clipped,
            &full_output.textures_delta,
        );

        unsafe {
            loop {
                let err = gl.get_error();
                if err == glow::NO_ERROR {
                    break;
                }
                self.gl_errors += 1;
                eprintln!("[GL-ERROR] frame={} code=0x{err:04X}", self.frame_count);
            }
        }

        let _ = gl_surface.swap_buffers(gl_context);
        self.frame_count += 1;
    }

    fn shutdown(&mut self) {
        if let (Some(ctx), Some(surf), Some(mut renderer)) = (
            self.gl_context.as_ref(),
            self.gl_surface.as_ref(),
            self.egui_renderer.take(),
        ) {
            if ctx.make_current(surf).is_ok() {
                renderer.destroy();
            }
        }
        let elapsed = self.start_time.elapsed().as_secs_f64();
        let fps = if elapsed > 0.0 {
            self.frame_count as f64 / elapsed
        } else {
            0.0
        };
        println!(
            "fx_gui_preview closed cleanly. Elapsed={elapsed:.2}s | Frames={} | Avg FPS={fps:.2} | Total GL errors: {}",
            self.frame_count, self.gl_errors
        );
    }
}

impl ApplicationHandler for PreviewApp {
    fn resumed(&mut self, event_loop: &ActiveEventLoop) {
        if self.window.is_none() {
            if let Err(err) = self.init_gl(event_loop) {
                eprintln!("Startup error: {err}");
                event_loop.exit();
            }
        }
    }

    fn window_event(&mut self, event_loop: &ActiveEventLoop, _id: WindowId, event: WindowEvent) {
        if let (Some(window), Some(egui_winit)) = (self.window.as_ref(), self.egui_winit.as_mut()) {
            let _ = egui_winit.on_window_event(window, &event);
        }

        match event {
            WindowEvent::CloseRequested => {
                self.shutdown();
                event_loop.exit();
            }
            WindowEvent::Focused(false) => {
                self.state.invert_held = false;
                self.state.hit_held = false;
            }
            WindowEvent::Resized(new_size) => {
                if let (Some(surf), Some(ctx)) =
                    (self.gl_surface.as_ref(), self.gl_context.as_ref())
                {
                    if let (Some(w), Some(h)) =
                        (NonZeroU32::new(new_size.width), NonZeroU32::new(new_size.height))
                    {
                        surf.resize(ctx, w, h);
                    }
                }
            }
            WindowEvent::KeyboardInput {
                event:
                    KeyEvent {
                        physical_key: PhysicalKey::Code(code),
                        state,
                        repeat,
                        ..
                    },
                ..
            } => {
                let pressed = state == ElementState::Pressed;
                match code {
                    KeyCode::Escape if pressed && !repeat => {
                        self.shutdown();
                        event_loop.exit();
                    }
                    KeyCode::KeyX => {
                        self.state.invert_held = pressed;
                    }
                    KeyCode::KeyZ => {
                        self.state.hit_held = pressed;
                    }
                    _ => {}
                }
            }
            WindowEvent::RedrawRequested => {
                self.render_frame();
                if let Some(max_s) = self.max_duration_secs {
                    if self.start_time.elapsed().as_secs_f64() >= max_s {
                        self.shutdown();
                        event_loop.exit();
                        return;
                    }
                }
                if let Some(w) = self.window.as_ref() {
                    w.request_redraw();
                }
            }
            _ => {}
        }
    }

    fn about_to_wait(&mut self, _event_loop: &ActiveEventLoop) {
        if let Some(w) = self.window.as_ref() {
            w.request_redraw();
        }
    }
}

fn parse_duration_arg() -> Option<f64> {
    let mut args = std::env::args().skip(1);
    while let Some(arg) = args.next() {
        if arg == "--duration" {
            if let Some(v) = args.next() {
                if let Ok(secs) = v.parse::<f64>() {
                    return Some(secs.clamp(0.5, 60.0));
                }
            }
        }
    }
    None
}

fn main() {
    let max_duration_secs = parse_duration_arg();
    let event_loop = EventLoop::new().expect("Failed to create event loop");
    event_loop.set_control_flow(ControlFlow::Poll);
    let mut app = PreviewApp::new(max_duration_secs);
    event_loop.run_app(&mut app).expect("Event loop failed");
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn wide315_knob_sweeps_past_5_and_7_oclock_with_45deg_bottom_gap() {
        let a_min = fx_knob_norm_to_angle_rad(0.0, KnobSweep::Wide315);
        let a_mid = fx_knob_norm_to_angle_rad(0.5, KnobSweep::Wide315);
        let a_max = fx_knob_norm_to_angle_rad(1.0, KnobSweep::Wide315);
        // 0.5 -> 12 o'clock (-PI/2)
        assert!((a_mid + FRAC_PI_2).abs() < 1e-5);
        // Total angular sweep = 315° (1.75 * PI), strictly wider than EQ's 270° (1.5 * PI).
        assert!(((a_max - a_min) - 1.75 * PI).abs() < 1e-5);
        // Drag clamps cleanly at [0.0, 1.0].
        assert_eq!(apply_fx_knob_drag(0.95, -500.0, false, KnobSweep::Wide315), 1.0);
        assert_eq!(apply_fx_knob_drag(0.05, 500.0, false, KnobSweep::Wide315), 0.0);
    }

    #[test]
    fn full360_knob_wraps_seamlessly_across_12_oclock() {
        let a0 = fx_knob_norm_to_angle_rad(0.0, KnobSweep::Full360Wrap);
        let a25 = fx_knob_norm_to_angle_rad(0.25, KnobSweep::Full360Wrap);
        let a50 = fx_knob_norm_to_angle_rad(0.5, KnobSweep::Full360Wrap);
        assert!((a0 + FRAC_PI_2).abs() < 1e-5);
        assert!(a25.abs() < 1e-5);
        assert!((a50 - FRAC_PI_2).abs() < 1e-5);

        // Dragging up past 1.0 wraps seamlessly into low values; dragging down past 0.0 wraps near 1.0.
        let up = apply_fx_knob_drag(0.98, -15.0, false, KnobSweep::Full360Wrap);
        assert!((up - 0.08).abs() < 1e-4, "expected ~0.08, got {up}");
        let down = apply_fx_knob_drag(0.02, 15.0, false, KnobSweep::Full360Wrap);
        assert!((down - 0.92).abs() < 1e-4, "expected ~0.92, got {down}");
    }
}
