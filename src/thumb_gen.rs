//! Stage 5C — Explicit Thumbnail Generator CLI (`--generate-thumbs`).
//!
//! Renders tiny `160x90` previews on a single hidden OpenGL 3.3 Core `RenderDeck` using
//! synthetic beat audio (`TestAudioGenerator`, ~28 frames per preset), skips unloadable
//! `.milk` files cleanly, and writes compressed RGB PNGs into gitignored `thumbnails/`.
//!
//! Defaults to **Favorites only** (from `playlists.json`) so generating thumbnails for
//! curated presets takes seconds and stays thermally light on a laptop. Pass `--all` to
//! opt into generating thumbnails for all non-hidden presets, `--force` to overwrite
//! existing thumbnails, or `--limit N` to cap the batch size.

use std::ffi::CStr;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::Instant;

use glow::HasContext;
use glutin::config::{ConfigSurfaceTypes, ConfigTemplateBuilder};
use glutin::context::{ContextApi, ContextAttributesBuilder, Version};
use glutin::display::GetGlDisplay;
use glutin::prelude::*;
use glutin::surface::{SurfaceAttributesBuilder, WindowSurface};
use glutin_winit::{DisplayBuilder, GlWindow};
use raw_window_handle::HasWindowHandle;
use winit::application::ApplicationHandler;
use winit::dpi::LogicalSize;
use winit::event::WindowEvent;
use winit::event_loop::{ActiveEventLoop, ControlFlow, EventLoop};
use winit::window::{Window, WindowId};

use milkdrop_vj::deck::{init_gl_loader_for_projectm, projectm_version_string};
use milkdrop_vj::playlists::PlaylistStore;
use milkdrop_vj::preset_browser::scan_presets_blocking;
use milkdrop_vj::test_audio::TestAudioGenerator;
use milkdrop_vj::thumbnails::{
    save_thumbnail_rgba_bottom_up, thumbnail_path_for_rel_path, THUMB_DIR_NAME, THUMB_HEIGHT,
    THUMB_WIDTH,
};

use crate::gl_log::GlErrorLogger;
use crate::render_deck::RenderDeck;

/// Number of 60 FPS synthetic-audio frames rendered per preset so beat-reactive presets bloom.
const WARMUP_FRAMES_PER_PRESET: usize = 28;

pub struct ThumbGenConfig {
    pub all_presets: bool,
    pub force: bool,
    pub limit: Option<usize>,
    pub log_path: PathBuf,
}

#[derive(Clone)]
struct ThumbTarget {
    rel_path: String,
    full_path: PathBuf,
}

struct ThumbGenApp {
    config: ThumbGenConfig,
    exit_code: i32,
}

pub fn run_generate_thumbs(config: ThumbGenConfig) -> i32 {
    let event_loop = match EventLoop::new() {
        Ok(el) => el,
        Err(e) => {
            eprintln!("[THUMBS] Failed to create event loop: {e}");
            return 1;
        }
    };
    event_loop.set_control_flow(ControlFlow::Poll);
    let mut app = ThumbGenApp {
        config,
        exit_code: 0,
    };
    if let Err(e) = event_loop.run_app(&mut app) {
        eprintln!("[THUMBS] Event loop error: {e}");
        return 1;
    }
    app.exit_code
}

impl ApplicationHandler for ThumbGenApp {
    fn resumed(&mut self, event_loop: &ActiveEventLoop) {
        self.exit_code = run_generation_pass(event_loop, &self.config);
        event_loop.exit();
    }

    fn window_event(
        &mut self,
        _event_loop: &ActiveEventLoop,
        _window_id: WindowId,
        _event: WindowEvent,
    ) {
    }
}

fn collect_targets(config: &ThumbGenConfig, thumbs_root: &Path) -> Result<(Vec<ThumbTarget>, usize), String> {
    let presets_root = Path::new("presets");
    let playlists_path = Path::new("playlists.json");
    let (playlists, _) = PlaylistStore::load_or_empty(playlists_path)?;

    let mut raw_targets: Vec<ThumbTarget> = Vec::new();
    if config.all_presets {
        let report =
            scan_presets_blocking(presets_root, Path::new("preset_cache.json"), |_, _, _, _| {});
        for entry in report.entries {
            if playlists.is_hidden(&entry.rel_path) {
                continue;
            }
            if entry.path.is_file() {
                raw_targets.push(ThumbTarget {
                    rel_path: entry.rel_path,
                    full_path: entry.path,
                });
            }
        }
    } else {
        for rel in playlists.favorites() {
            if playlists.is_hidden(rel) {
                continue;
            }
            let full_path = presets_root.join(rel);
            if full_path.is_file() {
                raw_targets.push(ThumbTarget {
                    rel_path: rel.clone(),
                    full_path,
                });
            }
        }
    }

    let mut already_cached = 0usize;
    let mut pending = Vec::new();
    for t in raw_targets {
        let out_path = thumbnail_path_for_rel_path(thumbs_root, &t.rel_path);
        if !config.force && out_path.is_file() {
            already_cached += 1;
            continue;
        }
        pending.push(t);
    }

    if let Some(lim) = config.limit {
        pending.truncate(lim);
    }

    Ok((pending, already_cached))
}

fn run_generation_pass(event_loop: &ActiveEventLoop, config: &ThumbGenConfig) -> i32 {
    let t_total = Instant::now();
    let thumbs_root = PathBuf::from(THUMB_DIR_NAME);
    let scope_lbl = if config.all_presets {
        "All non-hidden presets (--all)"
    } else {
        "Favorites only (default)"
    };

    println!("========================================================================");
    println!("  MilkDrop VJ — Thumbnail Generator (--generate-thumbs)");
    println!("  Scope: {scope_lbl} | Size: {THUMB_WIDTH}x{THUMB_HEIGHT} | Output: {THUMB_DIR_NAME}\\");
    println!("========================================================================");

    let (targets, already_cached) = match collect_targets(config, &thumbs_root) {
        Ok(res) => res,
        Err(e) => {
            eprintln!("[THUMBS-ERROR] {e}");
            return 1;
        }
    };

    if targets.is_empty() {
        println!(
            "Nothing to generate — {already_cached} thumbnail(s) already cached in `{THUMB_DIR_NAME}\\`."
        );
        if !config.all_presets && already_cached == 0 {
            println!("Tip: Star favorites in the app (or --browse) first, or pass `--all`.");
        }
        return 0;
    }

    let mut logger = match GlErrorLogger::open(&config.log_path) {
        Ok(l) => l,
        Err(e) => {
            eprintln!("[THUMBS-ERROR] Failed to open log: {e}");
            return 1;
        }
    };
    logger.log_info(&format!(
        "[THUMBS] Starting generation: scope={scope_lbl}, pending={}, already_cached={already_cached}, force={}",
        targets.len(),
        config.force
    ));

    // Create a hidden 320x180 host window + shared OpenGL 3.3 Core context + ONE tiny 160x90 deck.
    let win_attrs = Window::default_attributes()
        .with_title("MilkDrop VJ — Generating Thumbnails")
        .with_inner_size(LogicalSize::new(320.0, 180.0))
        .with_visible(false);

    let template = ConfigTemplateBuilder::new()
        .with_alpha_size(8)
        .with_depth_size(24);
    let (maybe_window, gl_config) =
        match DisplayBuilder::new()
            .with_window_attributes(Some(win_attrs))
            .build(event_loop, template, |configs| {
                configs
                    .reduce(|a, b| if b.num_samples() < a.num_samples() { b } else { a })
                    .unwrap()
            }) {
            Ok(v) => v,
            Err(e) => {
                eprintln!("[THUMBS-ERROR] OpenGL display init failed: {e}");
                return 1;
            }
        };

    let Some(window) = maybe_window else {
        eprintln!("[THUMBS-ERROR] Failed to create hidden OpenGL window");
        return 1;
    };
    let raw_handle = match window.window_handle() {
        Ok(h) => h.as_raw(),
        Err(e) => {
            eprintln!("[THUMBS-ERROR] Window handle failed: {e}");
            return 1;
        }
    };
    let gl_display = gl_config.display();

    let ctx_attrs = ContextAttributesBuilder::new()
        .with_context_api(ContextApi::OpenGl(Some(Version::new(3, 3))))
        .build(Some(raw_handle));
    let not_current = match unsafe { gl_display.create_context(&gl_config, &ctx_attrs) } {
        Ok(c) => c,
        Err(e) => {
            eprintln!("[THUMBS-ERROR] Failed to create OpenGL 3.3 Core context: {e}");
            return 1;
        }
    };
    let win_attrs_surf = match window.build_surface_attributes(SurfaceAttributesBuilder::<WindowSurface>::new()) {
        Ok(a) => a,
        Err(e) => {
            eprintln!("[THUMBS-ERROR] Failed to build surface attributes: {e}");
            return 1;
        }
    };
    let main_surface = match unsafe { gl_display.create_window_surface(&gl_config, &win_attrs_surf) } {
        Ok(s) => s,
        Err(e) => {
            eprintln!("[THUMBS-ERROR] Failed to create window surface: {e}");
            return 1;
        }
    };
    let main_context = match not_current.make_current(&main_surface) {
        Ok(c) => c,
        Err(e) => {
            eprintln!("[THUMBS-ERROR] Failed to make context current: {e}");
            return 1;
        }
    };
    let main_gl = Arc::new(unsafe {
        glow::Context::from_loader_function_cstr(|sym: &CStr| {
            gl_display.get_proc_address(sym) as *const _
        })
    });
    if let Err(e) = init_gl_loader_for_projectm() {
        eprintln!("[THUMBS-ERROR] {e}");
        return 1;
    }

    let renderer_name = unsafe { main_gl.get_parameter_string(glow::RENDERER) };
    let pm_ver = projectm_version_string();
    logger.log_info(&format!(
        "[THUMBS] GPU: {renderer_name} | libprojectM {pm_ver} | tiny {THUMB_WIDTH}x{THUMB_HEIGHT} deck"
    ));

    let pbuffer_template = ConfigTemplateBuilder::new()
        .with_surface_type(ConfigSurfaceTypes::PBUFFER)
        .compatible_with_native_window(raw_handle)
        .with_alpha_size(8)
        .with_depth_size(24)
        .build();
    let pbuffer_config = match unsafe { gl_display.find_configs(pbuffer_template) }
        .ok()
        .and_then(|mut it| it.next())
    {
        Some(c) => c,
        None => {
            eprintln!("[THUMBS-ERROR] No compatible WGL pbuffer config found");
            return 1;
        }
    };

    let mut deck = match RenderDeck::new(
        "ThumbGen Deck",
        &gl_display,
        &pbuffer_config,
        &main_context,
        THUMB_WIDTH,
        THUMB_HEIGHT,
        &mut logger,
    ) {
        Ok(d) => d,
        Err(e) => {
            eprintln!("[THUMBS-ERROR] Failed to create 160x90 deck: {e}");
            return 1;
        }
    };
    deck.set_fps(60);

    let mut synth = TestAudioGenerator::new(48_000.0);
    let mut pcm_buf = vec![0.0_f32; 800 * 2];
    let mut generated = 0usize;
    let mut failed = 0usize;
    let mut frame_counter = 0u64;
    let total = targets.len();

    println!(
        "Generating {total} thumbnail(s) ({already_cached} already cached)..."
    );

    for (idx, target) in targets.iter().enumerate() {
        if let Err(err) = deck.load_preset(&target.full_path, false) {
            failed += 1;
            logger.log_info(&format!(
                "[THUMB-SKIP] Unloadable preset `{}`: {err}",
                target.rel_path
            ));
            continue;
        }

        let mut render_ok = true;
        for _ in 0..WARMUP_FRAMES_PER_PRESET {
            frame_counter += 1;
            synth.fill_stereo(&mut pcm_buf, true);
            if let Err(err) = deck.render_to_texture(&pcm_buf, frame_counter, false, &mut logger) {
                failed += 1;
                render_ok = false;
                logger.log_info(&format!(
                    "[THUMB-SKIP] Render error on `{}`: {err}",
                    target.rel_path
                ));
                break;
            }
        }
        if !render_ok {
            continue;
        }

        match deck.read_output_rgba_bottom_up(&mut logger) {
            Ok(rgba) => {
                let out_path = thumbnail_path_for_rel_path(&thumbs_root, &target.rel_path);
                if let Err(err) =
                    save_thumbnail_rgba_bottom_up(&out_path, THUMB_WIDTH, THUMB_HEIGHT, &rgba)
                {
                    failed += 1;
                    logger.log_info(&format!(
                        "[THUMB-ERROR] Save failed for `{}`: {err}",
                        target.rel_path
                    ));
                } else {
                    generated += 1;
                }
            }
            Err(err) => {
                failed += 1;
                logger.log_info(&format!(
                    "[THUMB-ERROR] Readback failed for `{}`: {err}",
                    target.rel_path
                ));
            }
        }

        let done = idx + 1;
        if done % 25 == 0 || done == total {
            println!(
                "  [{done:>4}/{total}] generated={generated} | skipped_unloadable={failed} | {:.1}s",
                t_total.elapsed().as_secs_f64()
            );
        }
    }

    deck.destroy();
    let _ = main_context.make_current(&main_surface);
    logger.check_frame(&main_gl, frame_counter, "thumbgen-shutdown");
    let elapsed = t_total.elapsed().as_secs_f64();
    let gl_errors = logger.total_errors();

    let summary = format!(
        "Done in {elapsed:.2}s (provisional, laptop-limited): generated={generated}, already_cached={already_cached}, skipped_unloadable={failed}, Total GL errors: {gl_errors}, log={}",
        config.log_path.display()
    );
    logger.log_info(&format!("[THUMBS] {summary}"));
    println!("------------------------------------------------------------------------");
    println!("{summary}");
    println!("========================================================================");

    if gl_errors > 0 { 1 } else { 0 }
}
