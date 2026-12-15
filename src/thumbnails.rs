//! Stage 5C — Browser Preset Preview Thumbnails (Non-Blocking Disk Cache & Bounded LRU GPU Cache).
//!
//! Architecture invariants:
//! - Cached thumbnails live in gitignored `thumbnails/<fnv1a-64-hex>.png` (`160x90`, 16:9 RGB PNG).
//! - Zero filesystem stat or PNG encode/decode ever runs on the 60 FPS OpenGL render thread:
//!   - `thumb-loader` worker thread reads & decodes PNGs on demand for visible browser rows only.
//!   - `thumb-saver` worker thread flips bottom-up OpenGL RGBA8 captures and writes PNGs atomically.
//! - GPU texture cache (`ThumbnailUiCache`) is strictly bounded to `<= 256` textures (`<= 14.4 MiB`
//!   VRAM) and uploads at most 8 textures per frame to prevent frame-time spikes on fast scrolling.

use std::collections::{HashMap, HashSet};
use std::fs;
use std::io::BufWriter;
use std::path::{Path, PathBuf};
use std::sync::mpsc::{self, Receiver, Sender};
use std::thread;

use egui::{ColorImage, TextureHandle, TextureId, TextureOptions};

/// Cached thumbnail width in pixels (`16:9`, matches `48x27` row and `256x144` hover zoom cleanly).
pub const THUMB_WIDTH: u32 = 160;
/// Cached thumbnail height in pixels.
pub const THUMB_HEIGHT: u32 = 90;
/// Local gitignored folder storing cached `.png` thumbnails.
pub const THUMB_DIR_NAME: &str = "thumbnails";
/// Maximum simultaneous GPU thumbnail textures held in memory (`256 * 160 * 90 * 4 B = 14.4 MiB`).
pub const THUMB_GPU_CACHE_MAX: usize = 256;
/// Maximum newly decoded thumbnails uploaded to OpenGL per frame (keeps 60 FPS silky smooth).
const MAX_UPLOADS_PER_FRAME: usize = 8;
/// Delay before passive async PBO capture grabs a thumbnail of a newly loaded deck preset.
pub const PASSIVE_CAPTURE_DELAY_SECS: f32 = 1.5;

/// Normalizes a preset relative path (`\` -> `/`) and computes a deterministic 64-bit FNV-1a hex key.
/// Using a hash avoids Windows path length limits and illegal filename characters across 9,800+ presets.
pub fn thumbnail_hash_hex(rel_path: &str) -> String {
    let mut hash: u64 = 0xcbf29ce484222325;
    for byte in rel_path.bytes() {
        let b = if byte == b'\\' { b'/' } else { byte };
        hash ^= b as u64;
        hash = hash.wrapping_mul(0x100000001b3);
    }
    format!("{hash:016x}")
}

/// Returns the deterministic cached `.png` path under `thumbs_root` for `rel_path`.
pub fn thumbnail_path_for_rel_path(thumbs_root: &Path, rel_path: &str) -> PathBuf {
    thumbs_root.join(format!("{}.png", thumbnail_hash_hex(rel_path)))
}

/// Converts OpenGL bottom-up `RGBA8` pixels to top-down `RGB8` and writes a fast atomic `.png`.
pub fn save_thumbnail_rgba_bottom_up(
    path: &Path,
    width: u32,
    height: u32,
    rgba_bottom_up: &[u8],
) -> Result<(), String> {
    let expected = (width as usize) * (height as usize) * 4;
    if rgba_bottom_up.len() < expected {
        return Err(format!(
            "Thumbnail RGBA buffer too small ({} < {expected})",
            rgba_bottom_up.len()
        ));
    }
    if let Some(parent) = path.parent() {
        if !parent.as_os_str().is_empty() {
            fs::create_dir_all(parent)
                .map_err(|e| format!("Failed to create thumbnails dir {}: {e}", parent.display()))?;
        }
    }

    // Flip vertically (OpenGL origin = bottom-left -> PNG origin = top-left) and drop alpha.
    let w = width as usize;
    let h = height as usize;
    let mut rgb_top_down = Vec::with_capacity(w * h * 3);
    for y in (0..h).rev() {
        let row_start = y * w * 4;
        let row = &rgba_bottom_up[row_start..row_start + w * 4];
        for px in row.chunks_exact(4) {
            rgb_top_down.push(px[0]);
            rgb_top_down.push(px[1]);
            rgb_top_down.push(px[2]);
        }
    }

    let tmp_path = path.with_extension("png.tmp");
    {
        let file = fs::File::create(&tmp_path)
            .map_err(|e| format!("Failed to create {}: {e}", tmp_path.display()))?;
        let writer = BufWriter::new(file);
        let mut encoder = png::Encoder::new(writer, width, height);
        encoder.set_color(png::ColorType::Rgb);
        encoder.set_depth(png::BitDepth::Eight);
        encoder.set_compression(png::Compression::Fast);
        let mut png_writer = encoder
            .write_header()
            .map_err(|e| format!("PNG header failed: {e}"))?;
        png_writer
            .write_image_data(&rgb_top_down)
            .map_err(|e| format!("PNG data write failed: {e}"))?;
    }

    if let Err(rename_err) = fs::rename(&tmp_path, path) {
        fs::copy(&tmp_path, path).map_err(|e| {
            format!(
                "Failed to finalize thumbnail {} (rename: {rename_err}; copy: {e})",
                path.display()
            )
        })?;
        let _ = fs::remove_file(&tmp_path);
    }
    Ok(())
}

/// Decodes a cached `.png` thumbnail into top-down `RGBA8` bytes ready for `egui::ColorImage`.
pub fn load_thumbnail_rgba(path: &Path) -> Result<(u32, u32, Vec<u8>), String> {
    let file = fs::File::open(path)
        .map_err(|e| format!("Failed to open thumbnail {}: {e}", path.display()))?;
    let decoder = png::Decoder::new(std::io::BufReader::new(file));
    let mut reader = decoder
        .read_info()
        .map_err(|e| format!("Invalid PNG header {}: {e}", path.display()))?;
    let buf_size = reader
        .output_buffer_size()
        .ok_or_else(|| "Thumbnail PNG output size overflow".to_string())?;
    let mut raw = vec![0u8; buf_size];
    let info = reader
        .next_frame(&mut raw)
        .map_err(|e| format!("Failed to decode PNG {}: {e}", path.display()))?;
    let bytes = &raw[..info.buffer_size()];
    let pixel_count = (info.width as usize) * (info.height as usize);

    let rgba = match info.color_type {
        png::ColorType::Rgb => {
            let mut out = Vec::with_capacity(pixel_count * 4);
            for px in bytes.chunks_exact(3) {
                out.extend_from_slice(&[px[0], px[1], px[2], 255]);
            }
            out
        }
        png::ColorType::Rgba => bytes.to_vec(),
        png::ColorType::Grayscale => {
            let mut out = Vec::with_capacity(pixel_count * 4);
            for &g in bytes {
                out.extend_from_slice(&[g, g, g, 255]);
            }
            out
        }
        other => {
            return Err(format!(
                "Unsupported thumbnail PNG color type {:?} in {}",
                other,
                path.display()
            ));
        }
    };
    Ok((info.width, info.height, rgba))
}

/// Computes perceived average luminance (`0..=255`) from a bottom-up RGBA8 buffer.
/// Used by passive PBO capture so we skip saving near-black fade-in frames.
pub fn rgba_average_luma(rgba: &[u8]) -> f32 {
    if rgba.len() < 4 {
        return 0.0;
    }
    let mut sum = 0.0_f64;
    let mut count = 0usize;
    for px in rgba.chunks_exact(4) {
        sum += 0.2126 * px[0] as f64 + 0.7152 * px[1] as f64 + 0.0722 * px[2] as f64;
        count += 1;
    }
    if count == 0 {
        0.0
    } else {
        (sum / count as f64) as f32
    }
}

/// Lightweight off-thread PNG saver shared by Console passive capture and standalone `--browse`.
pub struct PassiveThumbSaver {
    tx: Sender<SaveJob>,
    saved_rx: Receiver<String>,
    known_hashes: HashSet<String>,
    thumbs_root: PathBuf,
}

struct SaveJob {
    rel_path: String,
    width: u32,
    height: u32,
    rgba_bottom_up: Vec<u8>,
}

impl PassiveThumbSaver {
    /// Scans existing filenames in `thumbs_root` once (fast directory listing, no file opens)
    /// and spawns a single background PNG encoder thread.
    pub fn start(thumbs_root: PathBuf) -> Self {
        let known_hashes = scan_existing_thumb_hashes(&thumbs_root);
        let (tx, rx) = mpsc::channel::<SaveJob>();
        let (saved_tx, saved_rx) = mpsc::channel::<String>();
        let root_clone = thumbs_root.clone();

        let _ = thread::Builder::new()
            .name("thumb-saver".to_string())
            .spawn(move || {
                while let Ok(job) = rx.recv() {
                    let out_path = thumbnail_path_for_rel_path(&root_clone, &job.rel_path);
                    if save_thumbnail_rgba_bottom_up(
                        &out_path,
                        job.width,
                        job.height,
                        &job.rgba_bottom_up,
                    )
                    .is_ok()
                    {
                        let _ = saved_tx.send(job.rel_path);
                    }
                }
            });

        Self {
            tx,
            saved_rx,
            known_hashes,
            thumbs_root,
        }
    }

    /// Returns `true` if `rel_path` already has a cached thumbnail on disk (O(1), zero disk I/O).
    pub fn has_thumbnail(&self, rel_path: &str) -> bool {
        self.known_hashes.contains(&thumbnail_hash_hex(rel_path))
    }

    /// Enqueues an OpenGL bottom-up RGBA8 capture for off-thread PNG compression & atomic write.
    pub fn enqueue_save(&mut self, rel_path: String, width: u32, height: u32, rgba_bottom_up: Vec<u8>) {
        let hash = thumbnail_hash_hex(&rel_path);
        if self.known_hashes.contains(&hash) {
            return;
        }
        // Mark as known immediately so we don't enqueue duplicate writes for the same preset.
        self.known_hashes.insert(hash);
        let _ = self.tx.send(SaveJob {
            rel_path,
            width,
            height,
            rgba_bottom_up,
        });
    }

    /// Drains `rel_path` keys whose background PNG save has finished writing to disk.
    pub fn poll_saved(&self) -> Vec<String> {
        let mut out = Vec::new();
        while let Ok(rel) = self.saved_rx.try_recv() {
            out.push(rel);
        }
        out
    }

    pub fn thumbs_root(&self) -> &Path {
        &self.thumbs_root
    }

    pub fn cached_count(&self) -> usize {
        self.known_hashes.len()
    }
}

fn scan_existing_thumb_hashes(thumbs_root: &Path) -> HashSet<String> {
    let mut set = HashSet::new();
    let Ok(rd) = fs::read_dir(thumbs_root) else {
        return set;
    };
    for entry in rd.flatten() {
        let path = entry.path();
        if path.extension().and_then(|e| e.to_str()) == Some("png") {
            if let Some(stem) = path.file_stem().and_then(|s| s.to_str()) {
                set.insert(stem.to_string());
            }
        }
    }
    set
}

enum ThumbLoadResult {
    Decoded {
        rel_path: String,
        width: u32,
        height: u32,
        rgba: Vec<u8>,
    },
    Missing(String),
}

enum CacheSlot {
    Loading,
    Missing,
    Loaded {
        handle: TextureHandle,
        last_used_frame: u64,
    },
}

/// Non-blocking, bounded LRU (`<= 256` textures) GPU thumbnail cache for the Preset Browser.
pub struct ThumbnailUiCache {
    load_tx: Sender<String>,
    load_rx: Receiver<ThumbLoadResult>,
    slots: HashMap<String, CacheSlot>,
    in_flight: usize,
    loaded_count: usize,
    frame_counter: u64,
    max_gpu_textures: usize,
}

impl ThumbnailUiCache {
    pub fn start(thumbs_root: PathBuf) -> Self {
        Self::start_with_limit(thumbs_root, THUMB_GPU_CACHE_MAX)
    }

    pub fn start_with_limit(thumbs_root: PathBuf, max_gpu_textures: usize) -> Self {
        let (load_tx, req_rx) = mpsc::channel::<String>();
        let (res_tx, load_rx) = mpsc::channel::<ThumbLoadResult>();

        let _ = thread::Builder::new()
            .name("thumb-loader".to_string())
            .spawn(move || {
                while let Ok(rel_path) = req_rx.recv() {
                    let path = thumbnail_path_for_rel_path(&thumbs_root, &rel_path);
                    let result = if path.is_file() {
                        match load_thumbnail_rgba(&path) {
                            Ok((width, height, rgba)) => ThumbLoadResult::Decoded {
                                rel_path,
                                width,
                                height,
                                rgba,
                            },
                            Err(_) => ThumbLoadResult::Missing(rel_path),
                        }
                    } else {
                        ThumbLoadResult::Missing(rel_path)
                    };
                    if res_tx.send(result).is_err() {
                        break;
                    }
                }
            });

        Self {
            load_tx,
            load_rx,
            slots: HashMap::new(),
            in_flight: 0,
            loaded_count: 0,
            frame_counter: 0,
            max_gpu_textures: max_gpu_textures.max(1),
        }
    }

    /// Marks a newly saved thumbnail as loadable again (clears any previous `Missing` state).
    pub fn notify_saved(&mut self, rel_path: &str) {
        if matches!(self.slots.get(rel_path), Some(CacheSlot::Missing)) {
            self.slots.remove(rel_path);
        }
    }

    /// Uploads up to `MAX_UPLOADS_PER_FRAME` newly decoded thumbnails to `egui` and evicts LRU
    /// entries whenever the GPU texture count exceeds `max_gpu_textures` (`<= 256`).
    pub fn poll_uploads(&mut self, ctx: &egui::Context) {
        self.frame_counter = self.frame_counter.wrapping_add(1);
        let mut uploaded_this_frame = 0usize;

        while uploaded_this_frame < MAX_UPLOADS_PER_FRAME {
            let Ok(msg) = self.load_rx.try_recv() else {
                break;
            };
            self.in_flight = self.in_flight.saturating_sub(1);
            match msg {
                ThumbLoadResult::Missing(rel_path) => {
                    if matches!(self.slots.get(&rel_path), Some(CacheSlot::Loading)) {
                        self.slots.insert(rel_path, CacheSlot::Missing);
                    }
                }
                ThumbLoadResult::Decoded {
                    rel_path,
                    width,
                    height,
                    rgba,
                } => {
                    let image = ColorImage::from_rgba_unmultiplied(
                        [width as usize, height as usize],
                        &rgba,
                    );
                    let handle = ctx.load_texture(
                        format!("thumb:{}", thumbnail_hash_hex(&rel_path)),
                        image,
                        TextureOptions::LINEAR,
                    );
                    let was_loaded =
                        matches!(self.slots.get(&rel_path), Some(CacheSlot::Loaded { .. }));
                    self.slots.insert(
                        rel_path,
                        CacheSlot::Loaded {
                            handle,
                            last_used_frame: self.frame_counter,
                        },
                    );
                    if !was_loaded {
                        self.loaded_count += 1;
                    }
                    uploaded_this_frame += 1;
                }
            }
        }

        self.evict_lru_if_needed();
    }

    /// Looks up a thumbnail for a visible Browser row; if not yet checked, queues an off-thread read.
    /// Zero disk I/O ever occurs here.
    pub fn get_or_request(&mut self, rel_path: &str) -> Option<TextureId> {
        if let Some(slot) = self.slots.get_mut(rel_path) {
            return match slot {
                CacheSlot::Loaded {
                    handle,
                    last_used_frame,
                } => {
                    *last_used_frame = self.frame_counter;
                    Some(handle.id())
                }
                CacheSlot::Loading | CacheSlot::Missing => None,
            };
        }
        // Cap queued off-thread loads so rapid scrolling never builds up a huge stale queue.
        if self.in_flight < 64 {
            self.slots.insert(rel_path.to_string(), CacheSlot::Loading);
            self.in_flight += 1;
            let _ = self.load_tx.send(rel_path.to_string());
        }
        None
    }

    pub fn loaded_gpu_count(&self) -> usize {
        self.loaded_count
    }

    fn evict_lru_if_needed(&mut self) {
        while self.loaded_count > self.max_gpu_textures {
            let oldest_key = self
                .slots
                .iter()
                .filter_map(|(k, v)| match v {
                    CacheSlot::Loaded {
                        last_used_frame, ..
                    } => Some((k.clone(), *last_used_frame)),
                    _ => None,
                })
                .min_by_key(|(_, frame)| *frame)
                .map(|(k, _)| k);
            let Some(key) = oldest_key else {
                break;
            };
            if self.slots.remove(&key).is_some() {
                self.loaded_count = self.loaded_count.saturating_sub(1);
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn thumbnail_hash_normalizes_slashes_and_is_deterministic() {
        let a = thumbnail_hash_hex("library\\Dancer\\Blobby\\test.milk");
        let b = thumbnail_hash_hex("library/Dancer/Blobby/test.milk");
        let c = thumbnail_hash_hex("library/Dancer/Blobby/other.milk");
        assert_eq!(a.len(), 16);
        assert_eq!(a, b);
        assert_ne!(a, c);
    }

    #[test]
    fn png_round_trip_flips_opengl_bottom_up_to_top_down_cleanly() {
        let dir = std::env::temp_dir().join(format!(
            "milkdrop_vj_thumb_png_test_{}",
            std::process::id()
        ));
        let _ = fs::create_dir_all(&dir);
        let path = thumbnail_path_for_rel_path(&dir, "library/Test/sample.milk");

        // 2x2 OpenGL bottom-up image: bottom row = red, top row = blue.
        let rgba_bottom_up: Vec<u8> = vec![
            255, 0, 0, 255, 255, 0, 0, 255, // y=0 (OpenGL bottom) -> PNG bottom row
            0, 0, 255, 255, 0, 0, 255, 255, // y=1 (OpenGL top)    -> PNG top row
        ];
        save_thumbnail_rgba_bottom_up(&path, 2, 2, &rgba_bottom_up).expect("save png");
        let (w, h, decoded) = load_thumbnail_rgba(&path).expect("load png");
        assert_eq!((w, h), (2, 2));
        // Top-left pixel (y=0 in PNG) must be blue; bottom-left pixel (y=1 in PNG) must be red.
        assert_eq!(&decoded[0..4], &[0, 0, 255, 255]);
        assert_eq!(&decoded[8..12], &[255, 0, 0, 255]);
        assert!(rgba_average_luma(&rgba_bottom_up) > 20.0);

        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn lru_gpu_cache_enforces_strict_upper_bound_and_evicts_oldest() {
        let dir = std::env::temp_dir().join(format!(
            "milkdrop_vj_thumb_lru_test_{}",
            std::process::id()
        ));
        let _ = fs::create_dir_all(&dir);
        let rgba = vec![120u8; 4 * 4 * 4];
        for name in ["a.milk", "b.milk", "c.milk"] {
            let p = thumbnail_path_for_rel_path(&dir, name);
            save_thumbnail_rgba_bottom_up(&p, 4, 4, &rgba).expect("save thumb");
        }

        let ctx = egui::Context::default();
        let mut cache = ThumbnailUiCache::start_with_limit(dir.clone(), 2);

        // Request a & b, wait briefly for worker thread, then poll uploads.
        assert!(cache.get_or_request("a.milk").is_none());
        assert!(cache.get_or_request("b.milk").is_none());
        for _ in 0..40 {
            thread::sleep(std::time::Duration::from_millis(5));
            cache.poll_uploads(&ctx);
            if cache.loaded_gpu_count() == 2 {
                break;
            }
        }
        assert_eq!(cache.loaded_gpu_count(), 2);

        // Touch `b.milk` on a newer frame so `a.milk` becomes the oldest LRU entry.
        cache.poll_uploads(&ctx);
        assert!(cache.get_or_request("b.milk").is_some());

        // Now request `c.milk` -> must evict `a.milk` and stay capped at 2!
        assert!(cache.get_or_request("c.milk").is_none());
        for _ in 0..40 {
            thread::sleep(std::time::Duration::from_millis(5));
            cache.poll_uploads(&ctx);
            if cache.get_or_request("c.milk").is_some() {
                break;
            }
        }
        assert_eq!(cache.loaded_gpu_count(), 2);
        assert!(cache.get_or_request("b.milk").is_some());
        assert!(cache.get_or_request("c.milk").is_some());

        let _ = fs::remove_dir_all(&dir);
    }
}
