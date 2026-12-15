//! Stage `4F`: Ultra-Lightweight Standalone Fullscreen Preset Browser (`--browse`).
//!
//! Designed strictly for fast, distraction-free preset triage:
//! - Single `libprojectM 4.1.8` OpenGL 3.3 Core deck (no Deck B, no 6-FBO mixer,
//!   no Visual EQ, no MIDI worker, no Projector window, no `session.json` writes).
//! - Opens directly in Borderless Fullscreen with mouse cursor visible.
//! - Reacts live to Windows WASAPI Loopback audio (or `--audio-source test`).
//! - Controls:
//!   - `Left` / `Right`: previous / next non-hidden preset (instant hard cut, wraps cleanly)
//!   - `F`: toggle Favorite immediately and save atomically to shared `playlists.json`
//!   - `Esc`: clean exit

use std::num::NonZeroU32;
use std::path::PathBuf;
use std::sync::Arc;
use std::time::{Duration, Instant};

use glow::HasContext;
use glutin::config::{ConfigSurfaceTypes, ConfigTemplateBuilder};
use glutin::context::{
    ContextApi, ContextAttributesBuilder, PossiblyCurrentContext, Version,
};
use glutin::display::GetGlDisplay;
use glutin::prelude::*;
use glutin::surface::{Surface, SwapInterval, WindowSurface};
use glutin_winit::{DisplayBuilder, GlWindow};
use raw_window_handle::HasWindowHandle;
use winit::application::ApplicationHandler;
use winit::event::{ElementState, KeyEvent, WindowEvent};
use winit::event_loop::{ActiveEventLoop, ControlFlow, EventLoop};
use winit::keyboard::{KeyCode, PhysicalKey};
use winit::window::{Fullscreen, Window, WindowId};

use milkdrop_vj::audio::capture_thread::LiveAudioCapture;
use milkdrop_vj::deck::{init_gl_loader_for_projectm, projectm_version_string};
use milkdrop_vj::playlists::PlaylistStore;
use milkdrop_vj::preset_browser::{
    browse_index_for_1based, build_browse_indices, current_browse_position,
    discover_immediate_starter_presets, step_browse_preset, PresetEntry, PresetScannerHandle,
    ScanUpdate,
};
use milkdrop_vj::test_audio::TestAudioGenerator;
use milkdrop_vj::thumbnails::{
    rgba_average_luma, PassiveThumbSaver, PASSIVE_CAPTURE_DELAY_SECS, THUMB_DIR_NAME, THUMB_HEIGHT,
    THUMB_WIDTH,
};

use crate::egui_renderer::EguiGlRenderer;
use crate::gl_log::GlErrorLogger;
use crate::metrics::current_process_memory_mb;
use crate::render_deck::RenderDeck;
use crate::ui::{apply_dark_venue_style, draw_browse_mode_ui, BrowseHudAction, BrowseModeUiState};

/// Lightweight configuration for standalone `--browse` mode.
#[derive(Clone, Debug)]
pub struct BrowseCliConfig {
    pub live_audio: bool,
    pub audio_device_id: Option<String>,
    pub deck_width: u32,
    pub deck_height: u32,
    pub start_at: Option<usize>,
    pub auto_exit_secs: Option<f64>,
    pub log_path: PathBuf,
}

struct BrowseState {
    config: BrowseCliConfig,
    egui_ctx: egui::Context,
    egui_winit: egui_winit::State,
    egui_renderer: EguiGlRenderer,
    deck: RenderDeck,
    deck_tex_id: egui::TextureId,
    window: Window,
    main_surface: Surface<WindowSurface>,
    main_context: PossiblyCurrentContext,
    main_gl: Arc<glow::Context>,

    live_capture: Option<LiveAudioCapture>,
    synth_gen: TestAudioGenerator,
    live_pcm_buf: Vec<f32>,
    synth_pcm_buf: Vec<f32>,
    silence_pcm_buf: Vec<f32>,

    playlists_path: PathBuf,
    playlists: PlaylistStore,
    presets: Vec<PresetEntry>,
    browse_indices: Vec<usize>,
    current: PresetEntry,
    skip_notice: Option<(String, Instant)>,
    jump_active: bool,
    jump_input: String,
    pending_start_at: Option<usize>,
    scanner: Option<PresetScannerHandle>,
    scanning: bool,
    thumb_saver: PassiveThumbSaver,
    current_loaded_at: Instant,
    current_thumb_requested: bool,

    start_time: Instant,
    frame_count: u64,
    logger: GlErrorLogger,
    shut_down: bool,
}

impl BrowseState {
    fn initialize(event_loop: &ActiveEventLoop, config: BrowseCliConfig) -> Result<Self, String> {
        let mut logger = GlErrorLogger::open(&config.log_path)?;
        logger.log_info(
            "Stage 4F: Minimal Fullscreen Preset Browser (--browse, single-deck lightweight mode)",
        );
        logger.log_info(&format!(
            "Deck render resolution: {}x{} | libprojectM: {}",
            config.deck_width,
            config.deck_height,
            projectm_version_string()
        ));

        let playlists_path = PathBuf::from("playlists.json");
        let (playlists, existed) = PlaylistStore::load_or_empty(&playlists_path)?;
        logger.log_info(&format!(
            "Playlists ({}): {} favorites, {} hidden",
            if existed { "loaded" } else { "new" },
            playlists.favorite_count(),
            playlists.hidden_count()
        ));

        let presets_root = PathBuf::from("presets");
        let preset_cache_path = PathBuf::from("preset_cache.json");
        let presets = discover_immediate_starter_presets(&presets_root)?;
        let browse_indices = build_browse_indices(&presets, &playlists);
        let first_idx = browse_indices.first().copied().unwrap_or(0);
        let current = presets[first_idx].clone();
        let scanner = Some(PresetScannerHandle::spawn(
            presets_root,
            preset_cache_path,
        ));

        let window_attrs = Window::default_attributes()
            .with_title("MilkDrop VJ — Browse Mode")
            .with_fullscreen(Some(Fullscreen::Borderless(None)));

        let template = ConfigTemplateBuilder::new()
            .with_alpha_size(8)
            .with_depth_size(24);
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
            .map_err(|e| format!("Failed to create browse window: {e}"))?;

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
            .map_err(|e| format!("Failed to build window surface attributes: {e}"))?;
        let main_surface = unsafe {
            gl_display
                .create_window_surface(&gl_config, &surface_attrs)
                .map_err(|e| format!("Failed to create window surface: {e}"))?
        };
        let main_context = not_current
            .make_current(&main_surface)
            .map_err(|e| format!("Failed to make OpenGL context current: {e}"))?;
        let _ = main_surface
            .set_swap_interval(&main_context, SwapInterval::Wait(NonZeroU32::new(1).unwrap()));

        let main_gl = Arc::new(unsafe {
            glow::Context::from_loader_function_cstr(|sym| gl_display.get_proc_address(sym))
        });
        init_gl_loader_for_projectm()?;

        unsafe {
            let renderer = main_gl.get_parameter_string(glow::RENDERER);
            let version = main_gl.get_parameter_string(glow::VERSION);
            logger.log_info(&format!("GL_RENDERER: {renderer} | GL_VERSION: {version}"));
        }

        let pbuffer_template = ConfigTemplateBuilder::new()
            .with_surface_type(ConfigSurfaceTypes::PBUFFER)
            .compatible_with_native_window(raw_window_handle)
            .with_alpha_size(8)
            .with_depth_size(24)
            .build();
        let pbuffer_config = unsafe {
            gl_display
                .find_configs(pbuffer_template)
                .map_err(|e| format!("Failed to query pbuffer configs: {e}"))?
                .next()
                .ok_or_else(|| "No WGL pbuffer OpenGL config found".to_string())?
        };

        // Single RenderDeck only — zero Deck B, zero 6-FBO mixer!
        let mut deck = RenderDeck::new(
            "Browse Deck",
            &gl_display,
            &pbuffer_config,
            &main_context,
            config.deck_width,
            config.deck_height,
            &mut logger,
        )?;
        deck.load_preset(&current.path, false)?;

        main_context
            .make_current(&main_surface)
            .map_err(|e| format!("Failed to re-bind main context after deck init: {e}"))?;

        let mut egui_renderer = EguiGlRenderer::new(Arc::clone(&main_gl))?;
        let deck_tex_id = egui_renderer.register_native_texture(deck.output_texture());
        let egui_ctx = egui::Context::default();
        apply_dark_venue_style(&egui_ctx);
        let egui_winit = egui_winit::State::new(
            egui_ctx.clone(),
            egui::ViewportId::ROOT,
            event_loop,
            Some(window.scale_factor() as f32),
            event_loop.system_theme(),
            Some(egui_renderer.max_texture_side()),
        );
        logger.check_frame(&main_gl, 0, "browse-init");

        let live_capture = if config.live_audio {
            match LiveAudioCapture::start(config.audio_device_id.clone()) {
                Ok(cap) => {
                    logger.log_info(&format!(
                        "WASAPI active: `{}` ({} Hz)",
                        cap.format().device_name,
                        cap.format().output_sample_rate
                    ));
                    Some(cap)
                }
                Err(err) => {
                    logger.log_info(&format!(
                        "WASAPI unavailable ({err}); using Synthetic Test Audio"
                    ));
                    None
                }
            }
        } else {
            logger.log_info("Audio mode: Synthetic Test Audio (--audio-source test)");
            None
        };

        let pending_start_at = config.start_at;
        let now = Instant::now();
        Ok(Self {
            config,
            egui_ctx,
            egui_winit,
            egui_renderer,
            deck,
            deck_tex_id,
            window,
            main_surface,
            main_context,
            main_gl,
            live_capture,
            synth_gen: TestAudioGenerator::new(48_000.0),
            live_pcm_buf: Vec::with_capacity(4096 * 2),
            synth_pcm_buf: vec![0.0_f32; 800 * 2],
            silence_pcm_buf: vec![0.0_f32; 800 * 2],
            playlists_path,
            playlists,
            presets,
            browse_indices,
            current,
            skip_notice: None,
            jump_active: false,
            jump_input: String::new(),
            pending_start_at,
            scanner,
            scanning: true,
            thumb_saver: PassiveThumbSaver::start(PathBuf::from(THUMB_DIR_NAME)),
            current_loaded_at: now,
            current_thumb_requested: false,
            start_time: now,
            frame_count: 0,
            logger,
            shut_down: false,
        })
    }

    fn poll_scanner(&mut self) {
        let Some(ref handle) = self.scanner else {
            return;
        };
        let mut finished = false;
        for upd in handle.poll_updates() {
            if let ScanUpdate::Finished(report) = upd {
                finished = true;
                self.scanning = false;
                if !report.entries.is_empty() {
                    self.presets = report.entries;
                    self.browse_indices = build_browse_indices(&self.presets, &self.playlists);
                    self.logger.log_info(&format!(
                        "[BROWSE-SCAN] Loaded {} presets ({} visible) in {:.1} ms",
                        self.presets.len(),
                        self.browse_indices.len(),
                        report.elapsed_ms
                    ));
                    if let Some(target) = self.pending_start_at.take() {
                        self.jump_to_1based(target);
                    }
                }
            }
        }
        if finished {
            self.scanner = None;
        }
    }

    fn jump_to_1based(&mut self, target_1based: usize) {
        let Some(first_idx) = browse_index_for_1based(&self.browse_indices, target_1based) else {
            return;
        };
        let entry = self.presets[first_idx].clone();
        match self.deck.load_preset(&entry.path, false) {
            Ok(()) => {
                self.current = entry;
                self.current_loaded_at = Instant::now();
                self.current_thumb_requested = false;
                self.skip_notice = None;
                self.logger.log_info(&format!(
                    "[BROWSE-JUMP] Jumped to #{target_1based}: `{}`",
                    self.current.display_name
                ));
            }
            Err(err) => {
                self.logger.log_info(&format!(
                    "[BROWSE-SKIP] Target #{target_1based} ({}) unloadable: {err} — stepping forward",
                    entry.rel_path
                ));
                self.current = entry;
                self.step_preset(1);
            }
        }
    }

    fn submit_jump(&mut self) {
        let parsed = self.jump_input.trim().parse::<usize>().ok();
        self.jump_active = false;
        self.jump_input.clear();
        if let Some(n) = parsed {
            self.jump_to_1based(n);
        }
    }

    fn step_preset(&mut self, delta: isize) {
        if self.browse_indices.is_empty() {
            return;
        }
        let max_attempts = self.browse_indices.len().min(32);
        let mut anchor_rel = self.current.rel_path.clone();
        let mut skipped_names: Vec<String> = Vec::new();

        for _ in 0..max_attempts {
            let Some(next_idx) =
                step_browse_preset(&self.presets, &self.browse_indices, &anchor_rel, delta)
            else {
                return;
            };
            let entry = self.presets[next_idx].clone();
            // Hard cut (`smooth = false`) with zero confirmation per Stage 4F spec.
            match self.deck.load_preset(&entry.path, false) {
                Ok(()) => {
                    self.current = entry;
                    self.current_loaded_at = Instant::now();
                    self.current_thumb_requested = false;
                    if skipped_names.is_empty() {
                        self.skip_notice = None;
                    } else {
                        let msg = if skipped_names.len() == 1 {
                            format!("Skipped unloadable: {}", skipped_names[0])
                        } else {
                            format!(
                                "Skipped {} unloadable presets (last: {})",
                                skipped_names.len(),
                                skipped_names.last().map(|s| s.as_str()).unwrap_or("")
                            )
                        };
                        self.skip_notice = Some((msg, Instant::now()));
                    }
                    return;
                }
                Err(err) => {
                    self.logger.log_info(&format!(
                        "[BROWSE-SKIP] Unloadable preset {}: {err}",
                        entry.rel_path
                    ));
                    skipped_names.push(entry.display_name);
                    anchor_rel = entry.rel_path;
                }
            }
        }
        self.skip_notice = Some((
            format!("Skipped {max_attempts} unloadable presets in a row"),
            Instant::now(),
        ));
    }

    fn toggle_favorite(&mut self) {
        let is_fav = self.playlists.toggle_favorite(&self.current.rel_path);
        if let Err(err) = self.playlists.save_atomic(&self.playlists_path) {
            self.logger
                .log_info(&format!("[BROWSE-ERROR] Failed to save playlists.json: {err}"));
        } else {
            self.logger.log_info(&format!(
                "[BROWSE-FAV] {} `{}`",
                if is_fav { "Starred" } else { "Unstarred" },
                self.current.display_name
            ));
        }
    }

    fn render_frame(&mut self) {
        if self.shut_down {
            return;
        }
        self.frame_count += 1;
        self.poll_scanner();

        // Gather live WASAPI or synthetic audio cleanly.
        let pcm: &[f32] = if let Some(ref mut cap) = self.live_capture {
            let pop = cap.pop_stereo(&mut self.live_pcm_buf, 4096);
            if pop.frames_read > 0 {
                &self.live_pcm_buf[..pop.frames_read * 2]
            } else {
                &self.silence_pcm_buf
            }
        } else {
            self.synth_gen.fill_stereo(&mut self.synth_pcm_buf, true);
            &self.synth_pcm_buf
        };

        if let Err(e) = self
            .deck
            .render_to_texture(pcm, self.frame_count, false, &mut self.logger)
        {
            self.logger
                .log_info(&format!("[BROWSE-ERROR] Deck render failed: {e}"));
            return;
        }

        // Stage 5C zero-cost passive thumbnail capture: after 1.5s on a preset without a cached
        // thumbnail, grab one async 160x90 PBO snapshot and encode off-thread.
        if !self.current_thumb_requested
            && self.current_loaded_at.elapsed().as_secs_f32() >= PASSIVE_CAPTURE_DELAY_SECS
            && !self.thumb_saver.has_thumbnail(&self.current.rel_path)
            && !self.deck.blank_status().is_blank_warning
        {
            self.deck
                .request_async_thumb_capture(self.current.rel_path.clone());
            self.current_thumb_requested = true;
        }
        if let Some((rel, rgba)) = self.deck.take_completed_thumb_capture() {
            if rgba_average_luma(&rgba) >= 4.0 {
                self.thumb_saver
                    .enqueue_save(rel, THUMB_WIDTH, THUMB_HEIGHT, rgba);
            }
        }

        if self.main_context.make_current(&self.main_surface).is_err() {
            return;
        }
        if let Some(fence) = self.deck.pending_sync() {
            unsafe {
                self.main_gl.wait_sync(fence, 0, glow::TIMEOUT_IGNORED);
            }
        }

        let win_size = self.window.inner_size();
        unsafe {
            self.main_gl
                .viewport(0, 0, win_size.width as i32, win_size.height as i32);
            self.main_gl.clear_color(0.0, 0.0, 0.0, 1.0);
            self.main_gl.clear(glow::COLOR_BUFFER_BIT);
        }

        let (pos_1based, total) =
            current_browse_position(&self.presets, &self.browse_indices, &self.current.rel_path);
        let active_skip = self.skip_notice.as_ref().and_then(|(msg, at)| {
            (at.elapsed() < Duration::from_millis(3000)).then_some(msg.as_str())
        });
        let ui_state = BrowseModeUiState {
            texture_id: self.deck_tex_id,
            preset_name: &self.current.display_name,
            is_favorite: self.playlists.is_favorite(&self.current.rel_path),
            position_1based: pos_1based,
            total_presets: total,
            scanning: self.scanning,
            deck_aspect: self.config.deck_width as f32 / self.config.deck_height.max(1) as f32,
            skip_notice: active_skip,
            jump_active: self.jump_active,
            jump_input: &self.jump_input,
        };

        let mut hud_action = None;
        let raw_input = self.egui_winit.take_egui_input(&self.window);
        let full_output = self.egui_ctx.run_ui(raw_input, |ui| {
            hud_action = draw_browse_mode_ui(ui, &ui_state);
        });
        if let Some(act) = hud_action {
            match act {
                BrowseHudAction::OpenJump => {
                    self.jump_active = true;
                    self.jump_input.clear();
                }
                BrowseHudAction::SubmitJump => self.submit_jump(),
                BrowseHudAction::CancelJump => {
                    self.jump_active = false;
                    self.jump_input.clear();
                }
            }
        }
        self.egui_winit
            .handle_platform_output(&self.window, full_output.platform_output);
        let clipped = self
            .egui_ctx
            .tessellate(full_output.shapes, full_output.pixels_per_point);
        self.egui_renderer.paint(
            [win_size.width, win_size.height],
            full_output.pixels_per_point,
            &clipped,
            &full_output.textures_delta,
        );

        self.logger
            .check_frame(&self.main_gl, self.frame_count, "browse-egui");
        let _ = self.main_surface.swap_buffers(&self.main_context);
    }

    fn shutdown(&mut self) {
        if self.shut_down {
            return;
        }
        self.shut_down = true;
        let elapsed = self.start_time.elapsed().as_secs_f64();
        let avg_fps = if elapsed > 0.0 {
            self.frame_count as f64 / elapsed
        } else {
            0.0
        };
        let mem = current_process_memory_mb();
        self.logger
            .log_info("=== Stage 4F (--browse) Shutdown Summary (provisional, laptop-limited) ===");
        self.logger.log_info(&format!(
            "Elapsed: {:.2}s | Frames: {} | Avg FPS: {:.2} | Total GL errors: {}",
            elapsed,
            self.frame_count,
            avg_fps,
            self.logger.total_errors()
        ));
        if let Some(m) = mem {
            self.logger.log_info(&format!(
                "End memory: WorkingSet={:.1} MiB | PrivateCommit={:.1} MiB",
                m.working_set_mb, m.private_commit_mb
            ));
        }

        if self.main_context.make_current(&self.main_surface).is_ok() {
            self.egui_renderer.destroy();
        }
        self.deck.destroy();
        self.live_capture.take();

        println!(
            "Browse Mode closed cleanly. Frames={}, Avg FPS={:.2}, Presets={}, GL errors={}, log={}",
            self.frame_count,
            avg_fps,
            self.presets.len(),
            self.logger.total_errors(),
            self.logger.path().display()
        );
    }
}

struct BrowseApp {
    config: BrowseCliConfig,
    state: Option<BrowseState>,
}

impl ApplicationHandler for BrowseApp {
    fn resumed(&mut self, event_loop: &ActiveEventLoop) {
        if self.state.is_some() {
            return;
        }
        match BrowseState::initialize(event_loop, self.config.clone()) {
            Ok(state) => self.state = Some(state),
            Err(err) => {
                eprintln!("[FATAL] Browse Mode failed to start: {err}");
                event_loop.exit();
            }
        }
    }

    fn window_event(
        &mut self,
        event_loop: &ActiveEventLoop,
        _window_id: WindowId,
        event: WindowEvent,
    ) {
        let Some(state) = self.state.as_mut() else {
            return;
        };
        match event {
            WindowEvent::CloseRequested => {
                state.shutdown();
                event_loop.exit();
            }
            WindowEvent::Resized(new_size) => {
                if let (Some(w), Some(h)) =
                    (NonZeroU32::new(new_size.width), NonZeroU32::new(new_size.height))
                {
                    let _ = state.main_context.make_current(&state.main_surface);
                    state.main_surface.resize(&state.main_context, w, h);
                }
            }
            WindowEvent::KeyboardInput {
                event:
                    KeyEvent {
                        state: ElementState::Pressed,
                        physical_key: PhysicalKey::Code(code),
                        repeat,
                        ..
                    },
                ..
            } => {
                if state.jump_active {
                    match code {
                        KeyCode::Escape => {
                            state.jump_active = false;
                            state.jump_input.clear();
                        }
                        KeyCode::Enter | KeyCode::NumpadEnter => state.submit_jump(),
                        KeyCode::Backspace => {
                            state.jump_input.pop();
                        }
                        other => {
                            if let Some(ch) = keycode_to_digit(other) {
                                if state.jump_input.len() < 6 {
                                    state.jump_input.push(ch);
                                }
                            }
                        }
                    }
                    return;
                }
                // Browse Mode keys: Left, Right, F, G (Jump to #), and Esc.
                match code {
                    KeyCode::ArrowRight => state.step_preset(1),
                    KeyCode::ArrowLeft => state.step_preset(-1),
                    KeyCode::KeyF if !repeat => state.toggle_favorite(),
                    KeyCode::KeyG if !repeat => {
                        state.jump_active = true;
                        state.jump_input.clear();
                    }
                    KeyCode::Escape if !repeat => {
                        state.shutdown();
                        event_loop.exit();
                    }
                    _ => {}
                }
            }
            WindowEvent::RedrawRequested => {
                state.render_frame();
            }
            other => {
                let _ = state.egui_winit.on_window_event(&state.window, &other);
            }
        }
    }

    fn about_to_wait(&mut self, event_loop: &ActiveEventLoop) {
        if let Some(state) = self.state.as_mut() {
            if let Some(secs) = state.config.auto_exit_secs {
                if state.start_time.elapsed() >= Duration::from_secs_f64(secs) {
                    state.shutdown();
                    event_loop.exit();
                    return;
                }
            }
            state.window.request_redraw();
        }
    }
}

/// Maps top-row and numpad digit keys for the Browse Mode Jump-to-Number box.
pub fn keycode_to_digit(code: KeyCode) -> Option<char> {
    match code {
        KeyCode::Digit0 | KeyCode::Numpad0 => Some('0'),
        KeyCode::Digit1 | KeyCode::Numpad1 => Some('1'),
        KeyCode::Digit2 | KeyCode::Numpad2 => Some('2'),
        KeyCode::Digit3 | KeyCode::Numpad3 => Some('3'),
        KeyCode::Digit4 | KeyCode::Numpad4 => Some('4'),
        KeyCode::Digit5 | KeyCode::Numpad5 => Some('5'),
        KeyCode::Digit6 | KeyCode::Numpad6 => Some('6'),
        KeyCode::Digit7 | KeyCode::Numpad7 => Some('7'),
        KeyCode::Digit8 | KeyCode::Numpad8 => Some('8'),
        KeyCode::Digit9 | KeyCode::Numpad9 => Some('9'),
        _ => None,
    }
}

/// Runs the standalone ultra-lightweight single-deck fullscreen preset browser (`--browse`).
pub fn run_standalone_browse_mode(config: BrowseCliConfig) -> Result<(), String> {
    let event_loop = EventLoop::new().map_err(|e| format!("Failed to create event loop: {e}"))?;
    event_loop.set_control_flow(ControlFlow::Poll);
    let mut app = BrowseApp {
        config,
        state: None,
    };
    event_loop
        .run_app(&mut app)
        .map_err(|e| format!("Browse Mode event loop error: {e}"))
}
