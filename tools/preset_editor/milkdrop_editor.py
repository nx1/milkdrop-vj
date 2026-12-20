"""
MilkDrop Editor — Lightweight native MilkDrop (.milk) preset viewer & editor.

Uses zero third-party Python packages:
- Native Win32 window + WGL OpenGL context via ctypes
- libprojectM 4.x (projectM-4.dll + glew32.dll) for authentic MilkDrop rendering
- Live file-watcher hot-reload when editing .milk files

Shortcuts:
  E    Open current .milk preset in Notepad (saving hot-reloads live)
  R    Reload current .milk preset from disk
  O    Open another .milk preset file
  N    Create a new black .milk preset file
  Esc  Quit
"""

from __future__ import annotations

import argparse
import ctypes
from ctypes import wintypes
import math
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import threading
import time
import traceback
import wave
import zlib

# ---------------------------------------------------------------------------
# Default black MilkDrop preset (written to black.milk if missing)
# ---------------------------------------------------------------------------

DEFAULT_BLACK_MILK = """\
MILKDROP_PRESET_VERSION=201
PSVERSION=2
PSVERSION_WARP=2
PSVERSION_COMP=2
[preset00]
fRating=3.000000
fGammaAdj=1.000
fDecay=0.000
fVideoEchoZoom=1.000
fVideoEchoAlpha=0.000
nVideoEchoOrientation=0
nWaveMode=0
bAdditiveWaves=0
bWaveDots=0
bWaveThick=0
bModWaveAlphaByVolume=0
bMaximizeWaveColor=0
bTexWrap=0
bDarkenCenter=0
bRedBlueStereo=0
bBrighten=0
bDarken=0
bSolarize=0
bInvert=0
fWaveAlpha=0.000
fWaveScale=0.000
fWaveSmoothing=0.000
fWaveParam=0.000
fModWaveAlphaStart=0.000
fModWaveAlphaEnd=0.000
fWarpAnimSpeed=1.000
fWarpScale=1.000
fZoomExponent=1.00000
fShader=0.000
zoom=1.00000
rot=0.00000
cx=0.500
cy=0.500
dx=0.00000
dy=0.00000
warp=0.00000
sx=1.00000
sy=1.00000
wave_r=0.000
wave_g=0.000
wave_b=0.000
wave_x=0.500
wave_y=0.500
ob_size=0.000
ob_r=0.000
ob_g=0.000
ob_b=0.000
ob_a=0.000
ib_size=0.000
ib_r=0.000
ib_g=0.000
ib_b=0.000
ib_a=0.000
nMotionVectorsX=0.000
nMotionVectorsY=0.000
mv_dx=0.000
mv_dy=0.000
mv_l=0.000
mv_r=0.000
mv_g=0.000
mv_b=0.000
mv_a=0.000
warp_1=shader_body
warp_2={
warp_3=    ret = float3(0.0, 0.0, 0.0);
warp_4=}
comp_1=shader_body
comp_2={
comp_3=    ret = float3(0.0, 0.0, 0.0);
comp_4=}
"""

# ---------------------------------------------------------------------------
# Win32 / WGL / OpenGL ctypes definitions (64-bit safe)
# ---------------------------------------------------------------------------

LRESULT = ctypes.c_ssize_t
WPARAM = ctypes.c_size_t
LPARAM = ctypes.c_ssize_t

WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, WPARAM, LPARAM)

CS_OWNDC = 0x0020
WS_OVERLAPPEDWINDOW = 0x00CF0000
WS_VISIBLE = 0x10000000
CW_USEDEFAULT = -2147483648
SW_SHOW = 5
PM_REMOVE = 0x0001
IDC_ARROW = 32512

WM_DESTROY = 0x0002
WM_SIZE = 0x0005
WM_CLOSE = 0x0010
WM_QUIT = 0x0012
WM_KEYDOWN = 0x0100

VK_ESCAPE = 0x1B
VK_E = ord("E")
VK_N = ord("N")
VK_O = ord("O")
VK_R = ord("R")

PFD_TYPE_RGBA = 0
PFD_MAIN_PLANE = 0
PFD_DOUBLEBUFFER = 0x00000001
PFD_DRAW_TO_WINDOW = 0x00000004
PFD_SUPPORT_OPENGL = 0x00000020

GL_NO_ERROR = 0
GL_VENDOR = 0x1F00
GL_RENDERER = 0x1F01
GL_VERSION = 0x1F02
GL_RGB = 0x1907
GL_RGBA = 0x1908
GL_UNSIGNED_BYTE = 0x1401
GL_PACK_ALIGNMENT = 0x0D05
GL_TIME_ELAPSED = 0x88BF
GL_QUERY_RESULT = 0x8866
GL_READ_FRAMEBUFFER = 0x8CA8
GL_DEBUG_OUTPUT = 0x92E0
GL_DEBUG_SEVERITY_NOTIFICATION = 0x826B

PROJECTM_MONO = 1
PROJECTM_STEREO = 2

GLDEBUGPROC = ctypes.WINFUNCTYPE(
    None,
    ctypes.c_uint,   # source
    ctypes.c_uint,   # type
    ctypes.c_uint,   # id
    ctypes.c_uint,   # severity
    ctypes.c_int,    # length
    ctypes.c_char_p, # message
    ctypes.c_void_p, # userParam
)

# Built-in diagnostic probe preset that encodes bass/mid/treb (and _att) into
# 16-bit RGB bands (range 0..8.0) so --verify-seconds can report exact values
# without requiring a C getter that libprojectM 4.1.8 does not export.
BMT_PROBE_MILK = """\
MILKDROP_PRESET_VERSION=201
PSVERSION=2
PSVERSION_WARP=2
PSVERSION_COMP=2
[preset00]
fRating=3.000000
fGammaAdj=1.000
fDecay=0.000
fWaveAlpha=0.000
fWaveScale=1.000
per_frame_1=q1 = max(0, min(7.999, bass)) / 8.0;
per_frame_2=q2 = max(0, min(7.999, mid)) / 8.0;
per_frame_3=q3 = max(0, min(7.999, treb)) / 8.0;
per_frame_4=q4 = max(0, min(7.999, bass_att)) / 8.0;
per_frame_5=q5 = max(0, min(7.999, mid_att)) / 8.0;
per_frame_6=q6 = max(0, min(7.999, treb_att)) / 8.0;
per_frame_7=q7 = above(bass + mid + treb, 0.01);
per_frame_8=q8 = min(0.9999, time / 60.0);
warp_1=shader_body
warp_2={
warp_3=    ret = float3(0.0, 0.0, 0.0);
warp_4=}
comp_1=shader_body
comp_2={
comp_3=    float b = floor(saturate(uv.x) * 8.0);
comp_4=    float v = 0.0;
comp_5=    v += q1 * step(abs(b - 0.0), 0.25);
comp_6=    v += q2 * step(abs(b - 1.0), 0.25);
comp_7=    v += q3 * step(abs(b - 2.0), 0.25);
comp_8=    v += q4 * step(abs(b - 3.0), 0.25);
comp_9=    v += q5 * step(abs(b - 4.0), 0.25);
comp_10=    v += q6 * step(abs(b - 5.0), 0.25);
comp_11=    v += q7 * step(abs(b - 6.0), 0.25);
comp_12=    v += q8 * step(abs(b - 7.0), 0.25);
comp_13=    float scaled = clamp(v, 0.0, 0.99998) * 255.0;
comp_14=    float hi = floor(scaled) / 255.0;
comp_15=    float lo = frac(scaled);
comp_16=    ret = float3(hi, lo, 1.0);
comp_17=}
"""

OFN_FILEMUSTEXIST = 0x00001000
OFN_PATHMUSTEXIST = 0x00000800
OFN_OVERWRITEPROMPT = 0x00000002
OFN_NOCHANGEDIR = 0x00000008


class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("style", wintypes.UINT),
        ("lpfnWndProc", WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HICON),
        ("hCursor", wintypes.HANDLE),
        ("hbrBackground", wintypes.HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
        ("hIconSm", wintypes.HICON),
    ]


class PIXELFORMATDESCRIPTOR(ctypes.Structure):
    _fields_ = [
        ("nSize", wintypes.WORD),
        ("nVersion", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("iPixelType", wintypes.BYTE),
        ("cColorBits", wintypes.BYTE),
        ("cRedBits", wintypes.BYTE),
        ("cRedShift", wintypes.BYTE),
        ("cGreenBits", wintypes.BYTE),
        ("cGreenShift", wintypes.BYTE),
        ("cBlueBits", wintypes.BYTE),
        ("cBlueShift", wintypes.BYTE),
        ("cAlphaBits", wintypes.BYTE),
        ("cAlphaShift", wintypes.BYTE),
        ("cAccumBits", wintypes.BYTE),
        ("cAccumRedBits", wintypes.BYTE),
        ("cAccumGreenBits", wintypes.BYTE),
        ("cAccumBlueBits", wintypes.BYTE),
        ("cAccumAlphaBits", wintypes.BYTE),
        ("cDepthBits", wintypes.BYTE),
        ("cStencilBits", wintypes.BYTE),
        ("cAuxBuffers", wintypes.BYTE),
        ("iLayerType", wintypes.BYTE),
        ("bReserved", wintypes.BYTE),
        ("dwLayerMask", wintypes.DWORD),
        ("dwVisibleMask", wintypes.DWORD),
        ("dwDamageMask", wintypes.DWORD),
    ]


class OPENFILENAMEW(ctypes.Structure):
    _fields_ = [
        ("lStructSize", wintypes.DWORD),
        ("hwndOwner", wintypes.HWND),
        ("hInstance", wintypes.HINSTANCE),
        ("lpstrFilter", wintypes.LPCWSTR),
        ("lpstrCustomFilter", wintypes.LPWSTR),
        ("nMaxCustFilter", wintypes.DWORD),
        ("nFilterIndex", wintypes.DWORD),
        ("lpstrFile", wintypes.LPWSTR),
        ("nMaxFile", wintypes.DWORD),
        ("lpstrFileTitle", wintypes.LPWSTR),
        ("nMaxFileTitle", wintypes.DWORD),
        ("lpstrInitialDir", wintypes.LPCWSTR),
        ("lpstrTitle", wintypes.LPCWSTR),
        ("Flags", wintypes.DWORD),
        ("nFileOffset", wintypes.WORD),
        ("nFileExtension", wintypes.WORD),
        ("lpstrDefExt", wintypes.LPCWSTR),
        ("lCustData", LPARAM),
        ("lpfnHook", ctypes.c_void_p),
        ("lpTemplateName", wintypes.LPCWSTR),
        ("pvReserved", ctypes.c_void_p),
        ("dwReserved", wintypes.DWORD),
        ("FlagsEx", wintypes.DWORD),
    ]


class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
kernel32 = ctypes.windll.kernel32
opengl32 = ctypes.windll.opengl32
comdlg32 = ctypes.windll.comdlg32
psapi = ctypes.windll.psapi

# Explicit prototypes for 64-bit safety
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE
kernel32.GetCurrentProcess.argtypes = []
kernel32.GetCurrentProcess.restype = wintypes.HANDLE
psapi.GetProcessMemoryInfo.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
    wintypes.DWORD,
]
psapi.GetProcessMemoryInfo.restype = wintypes.BOOL


def get_peak_rss_mb() -> float:
    """Return this process's peak working set size in MiB via Win32 GetProcessMemoryInfo."""
    pmc = PROCESS_MEMORY_COUNTERS()
    pmc.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
    if psapi.GetProcessMemoryInfo(kernel32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb):
        return pmc.PeakWorkingSetSize / (1024.0 * 1024.0)
    return 0.0

user32.LoadCursorW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
user32.LoadCursorW.restype = wintypes.HANDLE

user32.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
user32.RegisterClassExW.restype = wintypes.ATOM

user32.AdjustWindowRect.argtypes = [ctypes.POINTER(wintypes.RECT), wintypes.DWORD, wintypes.BOOL]
user32.AdjustWindowRect.restype = wintypes.BOOL

user32.CreateWindowExW.argtypes = [
    wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
    ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, ctypes.c_void_p,
]
user32.CreateWindowExW.restype = wintypes.HWND

user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, WPARAM, LPARAM]
user32.DefWindowProcW.restype = LRESULT

user32.GetDC.argtypes = [wintypes.HWND]
user32.GetDC.restype = wintypes.HDC

user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
user32.ReleaseDC.restype = ctypes.c_int

user32.DestroyWindow.argtypes = [wintypes.HWND]
user32.DestroyWindow.restype = wintypes.BOOL

user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.ShowWindow.restype = wintypes.BOOL

user32.UpdateWindow.argtypes = [wintypes.HWND]
user32.UpdateWindow.restype = wintypes.BOOL

user32.SetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPCWSTR]
user32.SetWindowTextW.restype = wintypes.BOOL

user32.PeekMessageW.argtypes = [
    ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT, wintypes.UINT
]
user32.PeekMessageW.restype = wintypes.BOOL

user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.TranslateMessage.restype = wintypes.BOOL

user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.DispatchMessageW.restype = LRESULT

user32.PostQuitMessage.argtypes = [ctypes.c_int]
user32.PostQuitMessage.restype = None

user32.MessageBoxW.argtypes = [wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.UINT]
user32.MessageBoxW.restype = ctypes.c_int

gdi32.ChoosePixelFormat.argtypes = [wintypes.HDC, ctypes.POINTER(PIXELFORMATDESCRIPTOR)]
gdi32.ChoosePixelFormat.restype = ctypes.c_int

gdi32.SetPixelFormat.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.POINTER(PIXELFORMATDESCRIPTOR)]
gdi32.SetPixelFormat.restype = wintypes.BOOL

gdi32.SwapBuffers.argtypes = [wintypes.HDC]
gdi32.SwapBuffers.restype = wintypes.BOOL

opengl32.wglCreateContext.argtypes = [wintypes.HDC]
opengl32.wglCreateContext.restype = ctypes.c_void_p

opengl32.wglMakeCurrent.argtypes = [wintypes.HDC, ctypes.c_void_p]
opengl32.wglMakeCurrent.restype = wintypes.BOOL

opengl32.wglDeleteContext.argtypes = [ctypes.c_void_p]
opengl32.wglDeleteContext.restype = wintypes.BOOL

opengl32.wglGetProcAddress.argtypes = [ctypes.c_char_p]
opengl32.wglGetProcAddress.restype = ctypes.c_void_p

opengl32.glGetString.argtypes = [ctypes.c_uint]
opengl32.glGetString.restype = ctypes.c_char_p

opengl32.glGetError.argtypes = []
opengl32.glGetError.restype = ctypes.c_uint

opengl32.glViewport.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int]
opengl32.glViewport.restype = None

opengl32.glPixelStorei.argtypes = [ctypes.c_uint, ctypes.c_int]
opengl32.glPixelStorei.restype = None

opengl32.glReadPixels.argtypes = [
    ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p,
]
opengl32.glReadPixels.restype = None

comdlg32.GetOpenFileNameW.argtypes = [ctypes.POINTER(OPENFILENAMEW)]
comdlg32.GetOpenFileNameW.restype = wintypes.BOOL

comdlg32.GetSaveFileNameW.argtypes = [ctypes.POINTER(OPENFILENAMEW)]
comdlg32.GetSaveFileNameW.restype = wintypes.BOOL


# ---------------------------------------------------------------------------
# DLL discovery & libprojectM 4.x bindings
# ---------------------------------------------------------------------------

PRESET_SWITCH_FAILED_CB = ctypes.CFUNCTYPE(
    None, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_void_p
)


def app_base_dir() -> Path:
    """Directory where the executable (or script) lives."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def dll_search_dirs() -> list[Path]:
    dirs: list[Path] = []
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        dirs.append(Path(sys._MEIPASS))
    base = app_base_dir()
    dirs.append(base)
    dirs.append(base / "bin")
    dirs.append(Path(os.environ.get("PROJECTM_DLL_DIR", "")) if os.environ.get("PROJECTM_DLL_DIR") else (Path(os.environ.get("MILKDROP_VJ_ROOT", str(Path(__file__).resolve().parents[2]))) / "target" / "release"))
    dirs.append(Path(r"C:\dev\vj\vcpkg_installed\x64-windows\bin"))
    return [d for d in dirs if d.is_dir()]


def load_native_libs() -> tuple[ctypes.CDLL, ctypes.CDLL]:
    """Load glew32.dll and projectM-4.dll from bundled or local paths."""
    dirs = dll_search_dirs()
    added_handles = []
    for d in dirs:
        try:
            added_handles.append(os.add_dll_directory(str(d)))
        except OSError:
            pass

    glew_path = None
    pm_path = None
    for d in dirs:
        if glew_path is None and (d / "glew32.dll").is_file():
            glew_path = d / "glew32.dll"
        if pm_path is None and (d / "projectM-4.dll").is_file():
            pm_path = d / "projectM-4.dll"

    if glew_path is None or pm_path is None:
        searched = "\n  ".join(str(d) for d in dirs)
        raise FileNotFoundError(
            "Could not locate projectM-4.dll and glew32.dll.\n"
            f"Searched:\n  {searched}"
        )

    glew = ctypes.CDLL(str(glew_path))
    glew.glewInit.argtypes = []
    glew.glewInit.restype = ctypes.c_uint
    glew.glewGetErrorString.argtypes = [ctypes.c_uint]
    glew.glewGetErrorString.restype = ctypes.c_char_p

    pm = ctypes.CDLL(str(pm_path))
    pm.projectm_create.argtypes = []
    pm.projectm_create.restype = ctypes.c_void_p

    pm.projectm_destroy.argtypes = [ctypes.c_void_p]
    pm.projectm_destroy.restype = None

    pm.projectm_get_version_string.argtypes = []
    pm.projectm_get_version_string.restype = ctypes.c_void_p

    pm.projectm_free_string.argtypes = [ctypes.c_void_p]
    pm.projectm_free_string.restype = None

    pm.projectm_set_window_size.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t]
    pm.projectm_set_window_size.restype = None

    pm.projectm_set_fps.argtypes = [ctypes.c_void_p, ctypes.c_int32]
    pm.projectm_set_fps.restype = None

    pm.projectm_set_aspect_correction.argtypes = [ctypes.c_void_p, ctypes.c_bool]
    pm.projectm_set_aspect_correction.restype = None

    pm.projectm_set_preset_locked.argtypes = [ctypes.c_void_p, ctypes.c_bool]
    pm.projectm_set_preset_locked.restype = None

    pm.projectm_set_hard_cut_enabled.argtypes = [ctypes.c_void_p, ctypes.c_bool]
    pm.projectm_set_hard_cut_enabled.restype = None

    pm.projectm_set_preset_switch_failed_event_callback.argtypes = [
        ctypes.c_void_p, PRESET_SWITCH_FAILED_CB, ctypes.c_void_p
    ]
    pm.projectm_set_preset_switch_failed_event_callback.restype = None

    pm.projectm_load_preset_file.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]
    pm.projectm_load_preset_file.restype = None

    pm.projectm_load_preset_data.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]
    pm.projectm_load_preset_data.restype = None

    pm.projectm_reset_textures.argtypes = [ctypes.c_void_p]
    pm.projectm_reset_textures.restype = None

    pm.projectm_pcm_get_max_samples.argtypes = []
    pm.projectm_pcm_get_max_samples.restype = ctypes.c_uint

    pm.projectm_pcm_add_float.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_float),
        ctypes.c_uint,
        ctypes.c_int,
    ]
    pm.projectm_pcm_add_float.restype = None

    pm.projectm_opengl_render_frame.argtypes = [ctypes.c_void_p]
    pm.projectm_opengl_render_frame.restype = None

    return glew, pm


# ---------------------------------------------------------------------------
# Synthetic PCM generator for Stage 0 verification
# ---------------------------------------------------------------------------

def _parse_amp(token: str) -> tuple[float, bool]:
    """Parse linear amplitude or dBFS token (e.g. '0.5', '-70dbfs', '-60db'). Returns (val, is_dbfs)."""
    s = token.strip().lower()
    if s.endswith("dbfs"):
        return 10.0 ** (float(s[:-4]) / 20.0), True
    if s.endswith("db"):
        return 10.0 ** (float(s[:-2]) / 20.0), True
    return float(s), False


class StimulusGenerator:
    """Generates stereo float32 PCM chunks for deterministic audio verification."""

    def __init__(self, spec: str, sample_rate: int = 48000, duration_s: float = 3.0) -> None:
        self.spec = spec.strip()
        self.sample_rate = max(8000, int(sample_rate))
        self.duration_s = max(0.1, float(duration_s))
        self.phase = 0.0
        self.phase_r = 0.0
        self.samples_emitted = 0

        lower = self.spec.lower()
        self.kind = "none"
        self.freq_start = 440.0
        self.freq_end = 440.0
        self.amp = 1.0
        self.amp_is_dbfs = False
        self.am_period_s = 1.875
        self.bpm = 120.0
        self.rng = random.Random(42)
        self.wav_samples: list[float] | None = None
        self.wav_frames: int = 0
        self.wav_pos: int = 0

        if lower in ("", "none"):
            self.kind = "none"
        elif lower == "silence":
            self.kind = "silence"
        elif lower.startswith("wav:"):
            # Format: wav:<path> or wav:<path>@<start_sec>
            raw_arg = self.spec[4:].strip()
            start_sec = 0.0
            if "@" in raw_arg:
                path_part, sec_part = raw_arg.rsplit("@", 1)
                start_sec = max(0.0, float(sec_part))
            else:
                path_part = raw_arg
            wav_path = Path(path_part)
            if not wav_path.is_file():
                raise FileNotFoundError(f"WAV stimulus file not found: {wav_path}")
            self.kind = "wav"
            self._load_wav(wav_path, start_sec, max_seconds=max(5.0, self.duration_s + 2.0))
        elif lower.startswith("tone:"):
            parts = lower.split(":")
            self.kind = "tone"
            self.freq_start = float(parts[1])
            if len(parts) >= 3:
                self.amp, self.amp_is_dbfs = _parse_amp(parts[2])
        elif lower.startswith("sweep:"):
            parts = lower.split(":")
            rng = parts[1].split("-")
            self.kind = "sweep"
            self.freq_start = float(rng[0])
            self.freq_end = float(rng[1])
            if len(parts) >= 3:
                self.amp, self.amp_is_dbfs = _parse_amp(parts[2])
        elif lower.startswith("impulse"):
            self.kind = "impulse"
            parts = lower.split(":")
            if len(parts) >= 2:
                self.bpm = float(parts[1])
            if len(parts) >= 3:
                self.amp, self.amp_is_dbfs = _parse_amp(parts[2])
        elif lower.startswith("noise"):
            # Format: noise or noise:<amp_or_dbfs> (dBFS sets RMS; linear sets uniform peak)
            self.kind = "noise"
            parts = lower.split(":")
            if len(parts) >= 2 and parts[1]:
                self.amp, self.amp_is_dbfs = _parse_amp(parts[1])
        elif lower.startswith("am:"):
            # Format: am:<hz>:<period_s>[:amp] (raised-cosine AM between 0.05*amp and 1.0*amp)
            parts = lower.split(":")
            self.kind = "am"
            self.freq_start = float(parts[1])
            self.am_period_s = max(0.05, float(parts[2])) if len(parts) >= 3 else 1.875
            if len(parts) >= 4:
                self.amp, self.amp_is_dbfs = _parse_amp(parts[3])
        elif lower.startswith("stereo:"):
            # Format: stereo:<hzL>:<hzR>[:amp] (independent L and R sines for stereo L!=R checks)
            parts = lower.split(":")
            self.kind = "stereo"
            self.freq_start = float(parts[1])
            self.freq_end = float(parts[2]) if len(parts) >= 3 else self.freq_start * 1.5
            if len(parts) >= 4:
                self.amp, self.amp_is_dbfs = _parse_amp(parts[3])
        else:
            raise ValueError(
                f"Unknown --audio-stimulus '{spec}'. Use none, silence, wav:<path>[@start_s], "
                "tone:<Hz>[:amp|dbfs], sweep:<Hz1>-<Hz2>[:amp], impulse[:bpm[:amp]], "
                "noise[:amp|dbfs], am:<Hz>:<period_s>[:amp], or stereo:<HzL>:<HzR>[:amp]."
            )

    def _load_wav(self, wav_path: Path, start_sec: float, max_seconds: float) -> None:
        with wave.open(str(wav_path), "rb") as wf:
            nch = wf.getnchannels()
            sw = wf.getsampwidth()
            sr = wf.getframerate()
            total_frames = wf.getnframes()
            if sw not in (2, 3):
                raise ValueError(f"Unsupported WAV sample width {sw} bytes (supported: 16-bit or 24-bit PCM)")
            self.sample_rate = sr
            start_frame = min(max(0, int(start_sec * sr)), max(0, total_frames - 1))
            frames_to_read = min(total_frames - start_frame, int(math.ceil(max_seconds * sr)))
            wf.setpos(start_frame)
            raw = wf.readframes(frames_to_read)

        stereo = [0.0] * (frames_to_read * 2)
        if sw == 2:
            vals = struct.unpack(f"<{frames_to_read * nch}h", raw)
            scale = 1.0 / 32768.0
            if nch == 1:
                for i, v in enumerate(vals):
                    fv = v * scale
                    stereo[2 * i] = fv
                    stereo[2 * i + 1] = fv
            else:
                for i in range(frames_to_read):
                    stereo[2 * i] = vals[i * nch] * scale
                    stereo[2 * i + 1] = vals[i * nch + 1] * scale
        else:
            # 24-bit little-endian signed PCM
            scale = 1.0 / 8388608.0
            mv = memoryview(raw)
            step = 3 * nch
            for i in range(frames_to_read):
                off = i * step
                v0 = int.from_bytes(mv[off : off + 3], "little", signed=True) * scale
                if nch >= 2:
                    v1 = int.from_bytes(mv[off + 3 : off + 6], "little", signed=True) * scale
                else:
                    v1 = v0
                stereo[2 * i] = v0
                stereo[2 * i + 1] = v1
        self.wav_samples = stereo
        self.wav_frames = frames_to_read
        self.wav_pos = 0

    @property
    def active(self) -> bool:
        return self.kind != "none"

    def current_freq_hz(self) -> float:
        if self.kind == "tone":
            return self.freq_start
        if self.kind == "sweep":
            t = min(1.0, (self.samples_emitted / self.sample_rate) / self.duration_s)
            if self.freq_start > 0.0 and self.freq_end > 0.0:
                return self.freq_start * ((self.freq_end / self.freq_start) ** t)
            return self.freq_start + (self.freq_end - self.freq_start) * t
        return 0.0

    def next_stereo_chunk(self, frames: int) -> ctypes.Array:
        buf = (ctypes.c_float * (frames * 2))()
        if self.kind == "silence" or self.kind == "none":
            self.samples_emitted += frames
            return buf

        if self.kind == "wav" and self.wav_samples is not None and self.wav_frames > 0:
            ws = self.wav_samples
            wf = self.wav_frames
            pos = self.wav_pos
            for i in range(frames):
                idx = (pos % wf) * 2
                buf[2 * i] = ws[idx]
                buf[2 * i + 1] = ws[idx + 1]
                pos += 1
            self.wav_pos = pos % wf
            self.samples_emitted += frames
            return buf

        sr = float(self.sample_rate)
        two_pi = 2.0 * math.pi

        if self.kind == "tone":
            inc = two_pi * self.freq_start / sr
            amp = self.amp
            ph = self.phase
            for i in range(frames):
                v = amp * math.sin(ph)
                buf[2 * i] = v
                buf[2 * i + 1] = v
                ph += inc
            self.phase = ph % two_pi
            self.samples_emitted += frames
            return buf

        if self.kind == "sweep":
            total_samples = max(1.0, self.duration_s * sr)
            f0 = max(1.0, self.freq_start)
            f1 = max(1.0, self.freq_end)
            ratio = f1 / f0
            amp = self.amp
            ph = self.phase
            base_idx = self.samples_emitted
            for i in range(frames):
                frac = min(1.0, (base_idx + i) / total_samples)
                freq = f0 * (ratio ** frac)
                v = amp * math.sin(ph)
                buf[2 * i] = v
                buf[2 * i + 1] = v
                ph += two_pi * freq / sr
            self.phase = ph % two_pi
            self.samples_emitted += frames
            return buf

        if self.kind == "impulse":
            period_s = 60.0 / max(1.0, self.bpm)
            amp = self.amp
            base_idx = self.samples_emitted
            for i in range(frames):
                t = (base_idx + i) / sr
                local_t = t % period_s
                if local_t < 0.08:
                    env = math.exp(-local_t * 35.0)
                    f_kick = 130.0 * math.exp(-local_t * 25.0) + 48.0
                    v = amp * env * math.sin(two_pi * f_kick * local_t)
                else:
                    v = 0.0
                buf[2 * i] = v
                buf[2 * i + 1] = v
            self.samples_emitted += frames
            return buf

        if self.kind == "noise":
            # Uniform white noise: if dBFS was given, scale peak by sqrt(3) so RMS equals 10^(dBFS/20).
            peak = min(1.0, self.amp * math.sqrt(3.0)) if self.amp_is_dbfs else min(1.0, self.amp)
            uniform = self.rng.uniform
            for i in range(frames):
                buf[2 * i] = uniform(-peak, peak)
                buf[2 * i + 1] = uniform(-peak, peak)
            self.samples_emitted += frames
            return buf

        if self.kind == "am":
            inc = two_pi * self.freq_start / sr
            mod_inc = two_pi / (self.am_period_s * sr)
            amp = self.amp
            ph = self.phase
            base_idx = self.samples_emitted
            for i in range(frames):
                # Raised cosine envelope in [0.05, 1.0] so it sweeps smoothly without hitting silence gate
                env = 0.05 + 0.95 * 0.5 * (1.0 - math.cos(mod_inc * (base_idx + i)))
                v = amp * env * math.sin(ph)
                buf[2 * i] = v
                buf[2 * i + 1] = v
                ph += inc
            self.phase = ph % two_pi
            self.samples_emitted += frames
            return buf

        if self.kind == "stereo":
            inc_l = two_pi * self.freq_start / sr
            inc_r = two_pi * self.freq_end / sr
            amp = self.amp
            ph_l = self.phase
            ph_r = self.phase_r
            for i in range(frames):
                buf[2 * i] = amp * math.sin(ph_l)
                buf[2 * i + 1] = amp * math.sin(ph_r)
                ph_l += inc_l
                ph_r += inc_r
            self.phase = ph_l % two_pi
            self.phase_r = ph_r % two_pi
            self.samples_emitted += frames
            return buf

        return buf


# ---------------------------------------------------------------------------
# Native Windows File Open / Save dialogs
# ---------------------------------------------------------------------------

def pick_open_milk(hwnd: int, initial_dir: Path) -> Path | None:
    buf = ctypes.create_unicode_buffer(4096)
    ofn = OPENFILENAMEW()
    ofn.lStructSize = ctypes.sizeof(OPENFILENAMEW)
    ofn.hwndOwner = hwnd
    ofn.lpstrFilter = "MilkDrop Presets (*.milk)\0*.milk\0All Files (*.*)\0*.*\0\0"
    ofn.lpstrFile = ctypes.cast(buf, wintypes.LPWSTR)
    ofn.nMaxFile = len(buf)
    ofn.lpstrInitialDir = str(initial_dir)
    ofn.lpstrTitle = "Open MilkDrop Preset"
    ofn.Flags = OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST | OFN_NOCHANGEDIR
    if comdlg32.GetOpenFileNameW(ctypes.byref(ofn)):
        return Path(buf.value)
    return None


def pick_save_milk(hwnd: int, initial_dir: Path) -> Path | None:
    buf = ctypes.create_unicode_buffer("untitled.milk", 4096)
    ofn = OPENFILENAMEW()
    ofn.lStructSize = ctypes.sizeof(OPENFILENAMEW)
    ofn.hwndOwner = hwnd
    ofn.lpstrFilter = "MilkDrop Presets (*.milk)\0*.milk\0All Files (*.*)\0*.*\0\0"
    ofn.lpstrFile = ctypes.cast(buf, wintypes.LPWSTR)
    ofn.nMaxFile = len(buf)
    ofn.lpstrInitialDir = str(initial_dir)
    ofn.lpstrTitle = "New MilkDrop Preset"
    ofn.lpstrDefExt = "milk"
    ofn.Flags = OFN_PATHMUSTEXIST | OFN_OVERWRITEPROMPT | OFN_NOCHANGEDIR
    if comdlg32.GetSaveFileNameW(ctypes.byref(ofn)):
        return Path(buf.value)
    return None


# ---------------------------------------------------------------------------
# Main MilkDrop Editor Application
# ---------------------------------------------------------------------------

class MilkDropEditor:
    def __init__(
        self,
        preset_path: Path,
        width: int = 1280,
        height: int = 720,
        vsync: int = 1,
    ) -> None:
        self.preset_path = preset_path.resolve()
        self.width = max(64, width)
        self.height = max(64, height)
        self.vsync = int(vsync)

        self.running = True
        self.pending_resize: tuple[int, int] | None = None
        self.last_load_error: str | None = None
        self.last_mtime: float = 0.0
        self.status_note: str = ""

        self.hwnd: int = 0
        self.hdc: int = 0
        self.hglrc: int = 0

        self.glew, self.pm = load_native_libs()
        self.pm_handle: int = 0
        self.pm_version: str = ""
        self.gl_renderer: str = ""
        self.gl_version: str = ""
        self.pm_log_callback_status: str = "unchecked"
        self.gl_debug_messages: list[str] = []

        # Optional GL function pointers (resolved after context creation)
        self._glBindFramebuffer = None
        self._glGenQueries = None
        self._glDeleteQueries = None
        self._glBeginQuery = None
        self._glEndQuery = None
        self._glGetQueryObjectui64v = None

        # Keep ctypes callbacks alive for the lifetime of the app
        self._wndproc_ref = WNDPROC(self._wndproc)
        self._fail_cb_ref = PRESET_SWITCH_FAILED_CB(self._on_preset_failed)
        self._gl_debug_cb_ref = GLDEBUGPROC(self._on_gl_debug)

    def _on_gl_debug(
        self,
        _source: int,
        _msg_type: int,
        _msg_id: int,
        severity: int,
        _length: int,
        message: bytes,
        _user_param: int,
    ) -> None:
        if severity == GL_DEBUG_SEVERITY_NOTIFICATION:
            return
        text = message.decode("utf-8", errors="replace") if message else ""
        if len(self.gl_debug_messages) < 32:
            self.gl_debug_messages.append(text)

    def _on_preset_failed(self, filename: bytes, message: bytes, _user_data: int) -> None:
        fn = filename.decode("utf-8", errors="replace") if filename else "<unknown>"
        msg = message.decode("utf-8", errors="replace") if message else "<no message>"
        self.last_load_error = f"Preset error ({Path(fn).name}): {msg}"
        if sys.stderr is not None:
            print(f"[ERROR] {self.last_load_error}", file=sys.stderr, flush=True)

    def _wndproc(self, hwnd: int, msg: int, wparam: int, lparam: int) -> int:
        if msg == WM_CLOSE:
            self.running = False
            user32.DestroyWindow(hwnd)
            return 0
        if msg == WM_DESTROY:
            self.running = False
            user32.PostQuitMessage(0)
            return 0
        if msg == WM_SIZE:
            w = lparam & 0xFFFF
            h = (lparam >> 16) & 0xFFFF
            if w > 0 and h > 0:
                self.pending_resize = (w, h)
            return 0
        if msg == WM_KEYDOWN:
            if wparam == VK_ESCAPE:
                self.running = False
                user32.PostQuitMessage(0)
                return 0
            if wparam == VK_R:
                self.reload_preset("reloaded")
                return 0
            if wparam == VK_E:
                self.open_in_text_editor()
                return 0
            if wparam == VK_O:
                picked = pick_open_milk(self.hwnd, self.preset_path.parent)
                if picked is not None:
                    self.preset_path = picked.resolve()
                    self.reload_preset("opened")
                return 0
            if wparam == VK_N:
                picked = pick_save_milk(self.hwnd, self.preset_path.parent)
                if picked is not None:
                    picked.write_text(DEFAULT_BLACK_MILK, encoding="utf-8")
                    self.preset_path = picked.resolve()
                    self.reload_preset("created")
                    self.open_in_text_editor()
                return 0
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def _init_window_and_gl(self) -> None:
        hinstance = kernel32.GetModuleHandleW(None)
        class_name = "MilkDropEditorWindowClass"

        wc = WNDCLASSEXW()
        wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
        wc.style = CS_OWNDC
        wc.lpfnWndProc = self._wndproc_ref
        wc.hInstance = hinstance
        wc.hCursor = user32.LoadCursorW(None, ctypes.c_void_p(IDC_ARROW))
        wc.lpszClassName = class_name

        if not user32.RegisterClassExW(ctypes.byref(wc)):
            err = ctypes.get_last_error()
            # 1410 = ERROR_CLASS_ALREADY_EXISTS
            if err not in (0, 1410):
                raise RuntimeError(f"RegisterClassExW failed (error {err})")

        rect = wintypes.RECT(0, 0, self.width, self.height)
        user32.AdjustWindowRect(ctypes.byref(rect), WS_OVERLAPPEDWINDOW, False)
        win_w = rect.right - rect.left
        win_h = rect.bottom - rect.top

        self.hwnd = user32.CreateWindowExW(
            0,
            class_name,
            "MilkDrop Editor",
            WS_OVERLAPPEDWINDOW | WS_VISIBLE,
            CW_USEDEFAULT,
            CW_USEDEFAULT,
            win_w,
            win_h,
            None,
            None,
            hinstance,
            None,
        )
        if not self.hwnd:
            raise RuntimeError("CreateWindowExW failed")

        self.hdc = user32.GetDC(self.hwnd)
        if not self.hdc:
            raise RuntimeError("GetDC failed")

        pfd = PIXELFORMATDESCRIPTOR()
        pfd.nSize = ctypes.sizeof(PIXELFORMATDESCRIPTOR)
        pfd.nVersion = 1
        pfd.dwFlags = PFD_DRAW_TO_WINDOW | PFD_SUPPORT_OPENGL | PFD_DOUBLEBUFFER
        pfd.iPixelType = PFD_TYPE_RGBA
        pfd.cColorBits = 32
        pfd.cDepthBits = 24
        pfd.cStencilBits = 8
        pfd.iLayerType = PFD_MAIN_PLANE

        pf = gdi32.ChoosePixelFormat(self.hdc, ctypes.byref(pfd))
        if not pf:
            raise RuntimeError("ChoosePixelFormat failed")
        if not gdi32.SetPixelFormat(self.hdc, pf, ctypes.byref(pfd)):
            raise RuntimeError("SetPixelFormat failed")

        self.hglrc = opengl32.wglCreateContext(self.hdc)
        if not self.hglrc:
            raise RuntimeError("wglCreateContext failed")
        if not opengl32.wglMakeCurrent(self.hdc, self.hglrc):
            raise RuntimeError("wglMakeCurrent failed")

        # Configure VSync if wglSwapIntervalEXT is available
        swap_ptr = opengl32.wglGetProcAddress(b"wglSwapIntervalEXT")
        if swap_ptr:
            wglSwapIntervalEXT = ctypes.WINFUNCTYPE(wintypes.BOOL, ctypes.c_int)(swap_ptr)
            wglSwapIntervalEXT(self.vsync)

        # Hook optional GL_KHR_debug callback if exposed by the driver
        dbg_ptr = opengl32.wglGetProcAddress(b"glDebugMessageCallback")
        if dbg_ptr:
            glDebugMessageCallback = ctypes.WINFUNCTYPE(None, GLDEBUGPROC, ctypes.c_void_p)(dbg_ptr)
            glDebugMessageCallback(self._gl_debug_cb_ref, None)

        # Resolve glBindFramebuffer so glReadPixels always reads FBO 0 (libprojectM 4.1.8 leaves
        # GL_READ_FRAMEBUFFER bound to its internal pre-composite FBO after render_frame).
        p_bind_fbo = opengl32.wglGetProcAddress(b"glBindFramebuffer")
        if p_bind_fbo:
            self._glBindFramebuffer = ctypes.WINFUNCTYPE(None, ctypes.c_uint, ctypes.c_uint)(p_bind_fbo)

        # Resolve OpenGL timer query entry points for real GPU-time measurement
        p_gen = opengl32.wglGetProcAddress(b"glGenQueries")
        p_del = opengl32.wglGetProcAddress(b"glDeleteQueries")
        p_beg = opengl32.wglGetProcAddress(b"glBeginQuery")
        p_end = opengl32.wglGetProcAddress(b"glEndQuery")
        p_get = opengl32.wglGetProcAddress(b"glGetQueryObjectui64v")
        if p_gen and p_del and p_beg and p_end and p_get:
            self._glGenQueries = ctypes.WINFUNCTYPE(None, ctypes.c_int, ctypes.POINTER(ctypes.c_uint))(p_gen)
            self._glDeleteQueries = ctypes.WINFUNCTYPE(None, ctypes.c_int, ctypes.POINTER(ctypes.c_uint))(p_del)
            self._glBeginQuery = ctypes.WINFUNCTYPE(None, ctypes.c_uint, ctypes.c_uint)(p_beg)
            self._glEndQuery = ctypes.WINFUNCTYPE(None, ctypes.c_uint)(p_end)
            self._glGetQueryObjectui64v = ctypes.WINFUNCTYPE(
                None, ctypes.c_uint, ctypes.c_uint, ctypes.POINTER(ctypes.c_uint64)
            )(p_get)

        renderer_bytes = opengl32.glGetString(GL_RENDERER)
        version_bytes = opengl32.glGetString(GL_VERSION)
        self.gl_renderer = renderer_bytes.decode("utf-8", errors="replace") if renderer_bytes else "unknown"
        self.gl_version = version_bytes.decode("utf-8", errors="replace") if version_bytes else "unknown"

        # Required on Windows before projectm_create() so projectM-4.dll's GLEW table is populated
        glew_err = self.glew.glewInit()
        if glew_err != 0:
            err_str = self.glew.glewGetErrorString(glew_err)
            msg = err_str.decode("utf-8", errors="replace") if err_str else f"code {glew_err}"
            raise RuntimeError(f"glewInit() failed: {msg}")
        # Clear any benign GL_INVALID_ENUM that glewInit() can leave on core profiles
        while opengl32.glGetError() != GL_NO_ERROR:
            pass

        user32.ShowWindow(self.hwnd, SW_SHOW)
        user32.UpdateWindow(self.hwnd)

    def _init_projectm(self) -> None:
        ver_ptr = self.pm.projectm_get_version_string()
        if ver_ptr:
            self.pm_version = ctypes.string_at(ver_ptr).decode("utf-8", errors="replace")
            self.pm.projectm_free_string(ver_ptr)

        self.pm_handle = self.pm.projectm_create()
        if not self.pm_handle:
            raise RuntimeError(
                f"projectm_create() returned NULL (OpenGL: {self.gl_version} / {self.gl_renderer})"
            )

        self.pm.projectm_set_window_size(self.pm_handle, self.width, self.height)
        self.pm.projectm_set_fps(self.pm_handle, 60)
        self.pm.projectm_set_aspect_correction(self.pm_handle, True)
        self.pm.projectm_set_preset_locked(self.pm_handle, True)
        self.pm.projectm_set_hard_cut_enabled(self.pm_handle, False)
        self.pm.projectm_set_preset_switch_failed_event_callback(
            self.pm_handle, self._fail_cb_ref, None
        )
        # Check dynamically whether libprojectM exposes a logging callback API
        if hasattr(self.pm, "projectm_set_log_callback"):
            self.pm_log_callback_status = "available"
        else:
            self.pm_log_callback_status = "unavailable (not exported by libprojectM 4.1.8)"

    def _update_title(self) -> None:
        suffix = f" — {self.status_note}" if self.status_note else ""
        if self.last_load_error:
            suffix = f" — {self.last_load_error}"
        title = (
            f"MilkDrop Editor — {self.preset_path.name}{suffix}"
            "  [E:Edit  O:Open  R:Reload  N:New  Esc:Quit]"
        )
        user32.SetWindowTextW(self.hwnd, title)

    def reload_preset(self, reason: str = "loaded") -> bool:
        self.last_load_error = None
        if not self.preset_path.is_file():
            self.last_load_error = f"Preset file not found: {self.preset_path}"
            if sys.stderr is not None:
                print(f"[ERROR] {self.last_load_error}", file=sys.stderr, flush=True)
            self._update_title()
            return False

        self.pm.projectm_load_preset_file(
            self.pm_handle,
            str(self.preset_path).encode("utf-8"),
            False,  # hard cut — immediately render the preset without blending from idle logo
        )
        try:
            self.last_mtime = self.preset_path.stat().st_mtime
        except OSError:
            self.last_mtime = 0.0

        if self.last_load_error:
            self.status_note = ""
            self._update_title()
            return False

        self.status_note = f"{reason} (libprojectM {self.pm_version})"
        self._update_title()
        return True

    def open_in_text_editor(self) -> None:
        editor = os.environ.get("EDITOR", "notepad.exe")
        try:
            subprocess.Popen([editor, str(self.preset_path)])
            self.status_note = "editing (auto-reloads on save)"
            self._update_title()
        except OSError as exc:
            self.status_note = f"could not launch {editor}: {exc}"
            self._update_title()

    def _read_raw_rgba(self) -> bytes:
        """Fast raw RGBA framebuffer readback from FBO 0 for C-speed pure-black counting."""
        if self._glBindFramebuffer is not None:
            self._glBindFramebuffer(GL_READ_FRAMEBUFFER, 0)
        buf_size = self.width * self.height * 4
        buf = (ctypes.c_ubyte * buf_size)()
        opengl32.glPixelStorei(GL_PACK_ALIGNMENT, 1)
        opengl32.glReadPixels(0, 0, self.width, self.height, GL_RGBA, GL_UNSIGNED_BYTE, buf)
        return bytes(buf)

    @staticmethod
    def _rgba_to_rgb(raw_rgba: bytes) -> bytes:
        """Drop alpha channel from RGBA buffer to RGB bytes."""
        mv = memoryview(raw_rgba)
        n = len(raw_rgba) // 4
        out = bytearray(n * 3)
        out[0::3] = mv[0::4]
        out[1::3] = mv[1::4]
        out[2::3] = mv[2::4]
        return bytes(out)

    def _read_raw_rgb(self) -> bytes:
        """Fast raw RGB framebuffer readback from FBO 0 (no Python pixel scan mid-loop)."""
        if self._glBindFramebuffer is not None:
            self._glBindFramebuffer(GL_READ_FRAMEBUFFER, 0)
        buf_size = self.width * self.height * 3
        buf = (ctypes.c_ubyte * buf_size)()
        opengl32.glPixelStorei(GL_PACK_ALIGNMENT, 1)
        opengl32.glReadPixels(0, 0, self.width, self.height, GL_RGB, GL_UNSIGNED_BYTE, buf)
        return bytes(buf)

    @staticmethod
    def _compute_rgb_stats(raw: bytes, width: int, height: int) -> dict[str, float | int | bytes]:
        """Compute exact black-floor, coverage, and luma stats from raw RGB bytes."""
        total_pixels = width * height
        max_val = max(raw) if raw else 0

        pure_black_pixels = 0
        near_black_pixels = 0
        luma_sum = 0.0
        mv = memoryview(raw)
        r_bytes = mv[0::3]
        g_bytes = mv[1::3]
        b_bytes = mv[2::3]
        for r, g, b in zip(r_bytes, g_bytes, b_bytes):
            if r == 0 and g == 0 and b == 0:
                pure_black_pixels += 1
                near_black_pixels += 1
            else:
                if r <= 8 and g <= 8 and b <= 8:
                    near_black_pixels += 1
                luma_sum += 0.2126 * r + 0.7152 * g + 0.0722 * b

        pure_black_pct = (100.0 * pure_black_pixels / total_pixels) if total_pixels else 0.0
        near_black_pct = (100.0 * near_black_pixels / total_pixels) if total_pixels else 0.0
        coverage_pct = 100.0 - pure_black_pct
        mean_luma = (luma_sum / (total_pixels * 255.0)) if total_pixels else 0.0
        non_zero_channels = sum(1 for b in raw if b != 0)
        return {
            "width": width,
            "height": height,
            "max_channel": max_val,
            "non_black_channels": non_zero_channels,
            "pure_black_pct": pure_black_pct,
            "near_black_pct": near_black_pct,
            "coverage_pct": coverage_pct,
            "mean_luma": mean_luma,
            "raw": raw,
        }

    def _sample_rendered_pixels(self) -> dict[str, float | int | bytes]:
        """Read back the full default framebuffer (FBO 0) and compute exact black-floor & coverage stats."""
        raw = self._read_raw_rgb()
        return self._compute_rgb_stats(raw, self.width, self.height)

    def _decode_horizontal_bands(self, raw: bytes, band_count: int) -> tuple[list[float], int]:
        """Decode N horizontal 16-bit (R=hi, G=lo) diagnostic bands from the middle row + Blue sentinel."""
        row_y = self.height // 2
        row_offset = row_y * self.width * 3
        values: list[float] = []
        min_blue = 255
        for idx in range(band_count):
            px_x = int(((idx + 0.5) / band_count) * self.width)
            px_x = max(0, min(self.width - 1, px_x))
            off = row_offset + px_x * 3
            r = raw[off]
            g = raw[off + 1]
            b = raw[off + 2]
            if b < min_blue:
                min_blue = b
            val = (r + g / 255.0) / 255.0
            values.append(val)
        return values, min_blue

    def _pump_messages(self) -> bool:
        """Drain pending Win32 messages so the window never goes 'Not responding'. Returns False on WM_QUIT."""
        msg = wintypes.MSG()
        while user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_REMOVE):
            if msg.message == WM_QUIT:
                self.running = False
                return False
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        return self.running

    def run(
        self,
        verify_seconds: float | None = None,
        max_seconds: float = 60.0,
        log_path: Path | None = None,
        audio_stimulus: str = "none",
        sample_rate: int = 48000,
        gpu_timing: bool = False,
        probe_bmt: bool = False,
        read_bands: int = 0,
        save_png: Path | None = None,
        capture_schedule: list[float] | None = None,
        capture_dir: Path | None = None,
        fps_cap: float = 0.0,
        telemetry_csv: Path | None = None,
        extrema_dir: Path | None = None,
        extrema_window: tuple[float, float] | None = None,
    ) -> int:
        def emit(line: str) -> None:
            if sys.stdout is not None:
                print(line, flush=True)
            if log_path is not None:
                with log_path.open("a", encoding="utf-8") as fh:
                    fh.write(line + "\n")

        proc_start = time.perf_counter()
        watchdog_limit = float(max_seconds) if (verify_seconds is not None and max_seconds > 0.0) else 0.0
        hard_timer: threading.Timer | None = None
        if watchdog_limit > 0.0:
            def _hard_watchdog() -> None:
                if sys.stderr is not None:
                    print(
                        f"[WATCHDOG HARD-KILL] Exceeded {watchdog_limit + 5.0:.1f}s wall-clock "
                        f"(peak_ram_mb={get_peak_rss_mb():.1f}); forcing exit 124.",
                        file=sys.stderr,
                        flush=True,
                    )
                os._exit(124)

            hard_timer = threading.Timer(watchdog_limit + 5.0, _hard_watchdog)
            hard_timer.daemon = True
            hard_timer.start()

        def watchdog_expired() -> bool:
            return watchdog_limit > 0.0 and (time.perf_counter() - proc_start) >= watchdog_limit

        query_id = ctypes.c_uint(0)
        exit_code = 0
        try:
            if log_path is not None:
                log_path.write_text("", encoding="utf-8")
            self._init_window_and_gl()
            self._init_projectm()

            stim = StimulusGenerator(
                audio_stimulus,
                sample_rate=sample_rate,
                duration_s=verify_seconds if verify_seconds else 3.0,
            )
            max_pcm_samples = int(self.pm.projectm_pcm_get_max_samples())

            if probe_bmt:
                self.pm.projectm_load_preset_data(
                    self.pm_handle,
                    BMT_PROBE_MILK.encode("utf-8"),
                    False,
                )
                ok = self.last_load_error is None
            else:
                ok = self.reload_preset("loaded")

            if not ok and verify_seconds is not None:
                emit(f"VERIFY FAIL: {self.last_load_error}")
                exit_code = 2
                return exit_code

            if gpu_timing and self._glGenQueries is not None:
                self._glGenQueries(1, ctypes.byref(query_id))

            if fps_cap > 0.0:
                self.pm.projectm_set_fps(self.pm_handle, int(round(fps_cap)))

            emit("MilkDrop Editor started")
            emit(f"  libprojectM : {self.pm_version}")
            emit(f"  OpenGL      : {self.gl_version} ({self.gl_renderer})")
            emit(f"  Preset      : {'<built-in BMT probe>' if probe_bmt else self.preset_path}")
            emit(
                f"  Window      : {self.width}x{self.height} "
                f"(vsync={self.vsync}, fps_cap={fps_cap:g}, max_seconds={watchdog_limit:g})"
            )
            emit(f"  Audio       : {stim.spec} @ {stim.sample_rate} Hz (max_pcm_samples={max_pcm_samples})")
            emit(f"  LogCallback : {self.pm_log_callback_status}")

            start_time = time.perf_counter()
            last_watch_check = start_time
            next_frame_deadline = start_time
            frames = 0
            gl_errors = 0
            gpu_times_ms: list[float] = []
            pcm_samples_fed = 0
            pcm_prefill = 0
            pending_captures = sorted(capture_schedule) if capture_schedule else []
            capture_idx = 0
            deferred_captures: list[tuple[int, float, float, int, int, bytes]] = []
            # On-the-fly streaming telemetry: keeps ONLY scalar rows + at most 2 extrema frames (< 8 MB)
            t_rows: list[tuple[int, float, float, float, float, float, float]] = []
            t_low = None
            t_high = None

            # Pre-fill one 576-sample window before frame 0 if audio is active
            if stim.active:
                pcm_prefill = min(max_pcm_samples, 576)
                self.pm.projectm_pcm_add_float(
                    self.pm_handle, stim.next_stereo_chunk(pcm_prefill), pcm_prefill, PROJECTM_STEREO
                )
                pcm_samples_fed += pcm_prefill

            while self.running:
                if not self._pump_messages():
                    break

                if watchdog_expired():
                    emit(
                        f"WATCHDOG TIMEOUT: exceeded --max-seconds={watchdog_limit:.1f}s "
                        f"after {frames} frames ({time.perf_counter() - proc_start:.2f}s wall)"
                    )
                    exit_code = 124
                    return exit_code

                if self.pending_resize is not None:
                    new_w, new_h = self.pending_resize
                    self.pending_resize = None
                    if new_w != self.width or new_h != self.height:
                        self.width, self.height = new_w, new_h
                        opengl32.glViewport(0, 0, self.width, self.height)
                        self.pm.projectm_set_window_size(self.pm_handle, self.width, self.height)

                now = time.perf_counter()

                if not probe_bmt and (now - last_watch_check >= 0.25):
                    last_watch_check = now
                    try:
                        mtime = self.preset_path.stat().st_mtime
                        if mtime != self.last_mtime:
                            self.reload_preset("auto-reloaded")
                    except OSError:
                        pass

                # Inject synthetic PCM paced strictly by cumulative elapsed wall-clock time
                if stim.active:
                    target_total = pcm_prefill + int(round((now - start_time) * stim.sample_rate))
                    to_send = max(0, target_total - pcm_samples_fed)
                    while to_send > 0:
                        chunk_frames = min(max_pcm_samples, to_send)
                        pcm_buf = stim.next_stereo_chunk(chunk_frames)
                        self.pm.projectm_pcm_add_float(
                            self.pm_handle, pcm_buf, chunk_frames, PROJECTM_STEREO
                        )
                        pcm_samples_fed += chunk_frames
                        to_send -= chunk_frames

                opengl32.glViewport(0, 0, self.width, self.height)
                if query_id.value:
                    self._glBeginQuery(GL_TIME_ELAPSED, query_id.value)
                self.pm.projectm_opengl_render_frame(self.pm_handle)
                if query_id.value:
                    self._glEndQuery(GL_TIME_ELAPSED)
                    ns = ctypes.c_uint64(0)
                    self._glGetQueryObjectui64v(query_id.value, GL_QUERY_RESULT, ctypes.byref(ns))
                    gpu_times_ms.append(ns.value / 1_000_000.0)

                err = opengl32.glGetError()
                while err != GL_NO_ERROR:
                    gl_errors += 1
                    err = opengl32.glGetError()

                elapsed_now = time.perf_counter() - start_time
                frame_rgba_cache: bytes | None = None

                if telemetry_csv is not None:
                    frame_rgba_cache = self._read_raw_rgba()
                    row, has_t = self._extract_frame_telemetry(
                        frames, elapsed_now, self.width, self.height, frame_rgba_cache
                    )
                    t_rows.append(row)
                    if extrema_dir is not None and has_t:
                        in_win = True if extrema_window is None else (extrema_window[0] <= elapsed_now <= extrema_window[1])
                        if in_win:
                            ba = row[2]
                            if t_low is None or ba < t_low[0]:
                                t_low = (ba, elapsed_now, frames, row[5], row[6], self.width, self.height, frame_rgba_cache)
                            if t_high is None or ba > t_high[0]:
                                t_high = (ba, elapsed_now, frames, row[5], row[6], self.width, self.height, frame_rgba_cache)

                if capture_dir is not None and capture_idx < len(pending_captures) and elapsed_now >= pending_captures[capture_idx]:
                    t_target = pending_captures[capture_idx]
                    raw_snap = self._rgba_to_rgb(frame_rgba_cache) if frame_rgba_cache is not None else self._read_raw_rgb()
                    deferred_captures.append((capture_idx, elapsed_now, t_target, self.width, self.height, raw_snap))
                    capture_idx += 1

                if verify_seconds is not None and elapsed_now >= verify_seconds and frames >= 5:
                    final_raw = self._rgba_to_rgb(frame_rgba_cache) if frame_rgba_cache is not None else self._read_raw_rgb()
                    final_w, final_h = self.width, self.height
                    gdi32.SwapBuffers(self.hdc)
                    elapsed = max(1e-6, time.perf_counter() - start_time)
                    fps = (frames + 1) / elapsed
                    # Close GL context & Win32 window BEFORE offline PNG encoding & stats
                    if query_id.value and self._glDeleteQueries is not None:
                        self._glDeleteQueries(1, ctypes.byref(query_id))
                        query_id = ctypes.c_uint(0)
                    self.cleanup()
                    # Encode scheduled PNG captures offline (check watchdog between captures)
                    for c_idx, c_elap, c_targ, cw, ch, c_raw in deferred_captures:
                        if watchdog_expired():
                            emit(f"WATCHDOG TIMEOUT during PNG capture {c_idx}")
                            exit_code = 124
                            return exit_code
                        cstats = self._compute_rgb_stats(c_raw, cw, ch)
                        cpath = capture_dir / f"cycle_{c_idx:02d}_t{c_targ:04.1f}s.png"
                        write_rgb_png(cpath, cw, ch, c_raw)
                        # Guardrail: check top-left (0,0) in PNG coordinates (y=ch-1 in GL bottom-up)
                        tl_off = (ch - 1) * cw * 3
                        tl_rgb = (c_raw[tl_off], c_raw[tl_off + 1], c_raw[tl_off + 2])
                        emit(
                            f"CAPTURE[{c_idx}] t={c_elap:.2f}s (target {c_targ:.1f}s): "
                            f"pure_black_pct={cstats['pure_black_pct']:.2f}%, "
                            f"near_black_pct={cstats['near_black_pct']:.2f}%, "
                            f"mean_luma={cstats['mean_luma']:.4f}, "
                            f"max_channel={cstats['max_channel']}, "
                            f"top_left={tl_rgb} -> {cpath}"
                        )
                    stats = self._compute_rgb_stats(final_raw, final_w, final_h)
                    if save_png is not None:
                        write_rgb_png(save_png, final_w, final_h, final_raw)
                    expected_pcm = (pcm_prefill + int(round(elapsed * stim.sample_rate))) if stim.active else 0
                    pcm_ratio = (pcm_samples_fed / expected_pcm) if expected_pcm > 0 else 0.0
                    emit(
                        f"VERIFY OK: {frames + 1} frames in {elapsed:.2f}s ({fps:.1f} FPS), "
                        f"GL errors={gl_errors}, framebuffer={stats['width']}x{stats['height']}, "
                        f"max_channel={stats['max_channel']}, "
                        f"pure_black_pct={stats['pure_black_pct']:.2f}%, "
                        f"near_black_pct={stats['near_black_pct']:.2f}%, "
                        f"coverage_pct={stats['coverage_pct']:.2f}%, "
                        f"mean_luma={stats['mean_luma']:.4f}, "
                        f"pcm_samples_fed={pcm_samples_fed}, "
                        f"pcm_expected={expected_pcm} (ratio={pcm_ratio:.4f})"
                    )
                    if save_png is not None:
                        emit(f"PNG SAVED: {save_png}")
                    if telemetry_csv is not None and t_rows:
                        self._write_telemetry_and_extrema(
                            t_rows, t_low, t_high, telemetry_csv, extrema_dir, emit
                        )
                    if gpu_times_ms:
                        sorted_gpu = sorted(gpu_times_ms)
                        mean_ms = sum(sorted_gpu) / len(sorted_gpu)
                        p95_ms = sorted_gpu[min(len(sorted_gpu) - 1, int(len(sorted_gpu) * 0.95))]
                        emit(
                            f"GPU TIMING (provisional, laptop-limited): "
                            f"mean={mean_ms:.3f} ms, p95={p95_ms:.3f} ms, "
                            f"min={sorted_gpu[0]:.3f} ms, max={sorted_gpu[-1]:.3f} ms "
                            f"(n={len(sorted_gpu)})"
                        )
                    if probe_bmt:
                        bands, min_b = self._decode_horizontal_bands(stats["raw"], 8)
                        if min_b < 250:
                            emit(f"PROBE ERROR: comp shader fell back to passthrough (blue_sentinel={min_b})")
                        else:
                            emit(
                                f"BMT READOUT: bass={bands[0]*8.0:.4f}, mid={bands[1]*8.0:.4f}, "
                                f"treb={bands[2]*8.0:.4f} | "
                                f"bass_att={bands[3]*8.0:.4f}, mid_att={bands[4]*8.0:.4f}, "
                                f"treb_att={bands[5]*8.0:.4f} | "
                                f"above(b+m+t,0.01)={bands[6]:.3f} | time={bands[7]*60.0:.2f}s"
                            )
                    elif read_bands > 0:
                        bands, min_b = self._decode_horizontal_bands(stats["raw"], read_bands)
                        formatted = ", ".join(f"b{i}={v:.5f}" for i, v in enumerate(bands))
                        emit(f"BANDS({read_bands}, sentinel_b={min_b}): {formatted}")
                    if self.gl_debug_messages:
                        emit(f"GL DEBUG ({len(self.gl_debug_messages)}): {self.gl_debug_messages[:5]}")
                    exit_code = 0 if (gl_errors == 0 and self.last_load_error is None) else 1
                    return exit_code

                gdi32.SwapBuffers(self.hdc)
                frames += 1

                if fps_cap > 0.0:
                    frame_period = 1.0 / fps_cap
                    next_frame_deadline += frame_period
                    while time.perf_counter() < next_frame_deadline:
                        if not self._pump_messages():
                            break
                        if watchdog_expired():
                            break
                        rem = next_frame_deadline - time.perf_counter()
                        if rem > 0.004:
                            time.sleep(min(0.004, rem - 0.001))
                    if time.perf_counter() - next_frame_deadline > 0.05:
                        next_frame_deadline = time.perf_counter()

            return exit_code
        finally:
            if hard_timer is not None:
                hard_timer.cancel()
            if query_id.value and self._glDeleteQueries is not None:
                self._glDeleteQueries(1, ctypes.byref(query_id))
                query_id = ctypes.c_uint(0)
            self.cleanup()
            if verify_seconds is not None:
                emit(
                    f"RUN SUMMARY: exit_code={exit_code}, "
                    f"wall_s={time.perf_counter() - proc_start:.2f}s, "
                    f"peak_ram_mb={get_peak_rss_mb():.1f}"
                )

    @staticmethod
    def _extract_frame_telemetry(
        fnum: int, t_s: float, w: int, h: int, raw_rgba: bytes
    ) -> tuple[tuple[int, float, float, float, float, float, float], bool]:
        """On-the-fly (~8 ms, zero heap retention) telemetry extraction using C-speed bytes.count."""
        ty = h - 2
        vals = [float("nan"), float("nan"), float("nan")]
        has_telem = True
        for k, tx in enumerate((1, 5, 9)):
            off = (ty * w + tx) * 4
            r, g, b = raw_rgba[off], raw_rgba[off + 1], raw_rgba[off + 2]
            if b < 250:
                has_telem = False
                break
            vals[k] = ((r + g / 255.0) / 255.0) * 4.0
        bass_a, mid_a, treb_a = vals if has_telem else (float("nan"), float("nan"), float("nan"))

        cx, cy = w // 2, h // 2
        nuc_peak_luma = 0.0
        for yy in range(cy - 12, cy + 12):
            row_off = yy * w * 4
            for xx in range(cx - 12, cx + 12):
                off = row_off + xx * 4
                r, g, b = raw_rgba[off], raw_rgba[off + 1], raw_rgba[off + 2]
                lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
                if lum > nuc_peak_luma:
                    nuc_peak_luma = lum

        # Fast C-speed exact pure-black count: because FBO 0 writes alpha=255 on every 4th byte,
        # b"\x00\x00\x00\xff" can only match at 4-byte-aligned pure-black pixels (zero false hits).
        if len(raw_rgba) >= 4 and raw_rgba[3] == 255:
            pure_black_px = raw_rgba.count(b"\x00\x00\x00\xff")
        else:
            mv = memoryview(raw_rgba)
            pure_black_px = sum(1 for r, g, b in zip(mv[0::4], mv[1::4], mv[2::4]) if r == 0 and g == 0 and b == 0)
        nz = (w * h) - pure_black_px
        if has_telem:
            strip_nz = 0
            for yy in range(h - 4, h):
                row_off = yy * w * 4
                for xx in range(0, 12):
                    off = row_off + xx * 4
                    if raw_rgba[off] or raw_rgba[off + 1] or raw_rgba[off + 2]:
                        strip_nz += 1
            nz = max(0, nz - strip_nz)
        nz_pct = 100.0 * nz / (w * h)
        return (fnum, t_s, bass_a, mid_a, treb_a, nuc_peak_luma, nz_pct), has_telem

    def _write_telemetry_and_extrema(
        self,
        rows: list[tuple[int, float, float, float, float, float, float]],
        best_low,
        best_high,
        csv_path: Path,
        extrema_dir: Path | None,
        emit,
    ) -> None:
        """Write collected per-frame telemetry CSV and low/high extrema PNGs."""
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        with csv_path.open("w", encoding="utf-8") as fh:
            fh.write("frame,elapsed_s,bass_att,mid_att,treb_att,nucleus_peak_luma,nonzero_mask_pct\n")
            for fnum, t_s, ba, ma, ta, nl, nz_pct in rows:
                fh.write(f"{fnum},{t_s:.4f},{ba:.4f},{ma:.4f},{ta:.4f},{nl:.5f},{nz_pct:.4f}\n")

        def summary(col: list[float]) -> str:
            valid = [v for v in col if not math.isnan(v)]
            if not valid:
                return "n/a"
            mn = min(valid)
            mx = max(valid)
            mean = sum(valid) / len(valid)
            sd = math.sqrt(sum((v - mean) ** 2 for v in valid) / len(valid))
            return f"min={mn:.4f}, max={mx:.4f}, mean={mean:.4f}, std={sd:.4f}"

        emit(f"TELEMETRY CSV SAVED ({len(rows)} frames): {csv_path}")
        emit(f"  bass_att          : {summary([r[2] for r in rows])}")
        emit(f"  mid_att           : {summary([r[3] for r in rows])}")
        emit(f"  treb_att          : {summary([r[4] for r in rows])}")
        emit(f"  nucleus_peak_luma : {summary([r[5] for r in rows])}")
        emit(f"  nonzero_mask_pct  : {summary([r[6] for r in rows])}")

        if extrema_dir is not None and best_low is not None and best_high is not None:
            extrema_dir.mkdir(parents=True, exist_ok=True)
            for tag, rec in (("low_bass", best_low), ("high_bass", best_high)):
                ba, t_s, fnum, nl, nz_pct, w, h, raw_rgba = rec
                clean = bytearray(self._rgba_to_rgb(raw_rgba))
                for yy in range(h - 4, h):
                    row_off = yy * w * 3
                    for xx in range(0, 12):
                        off = row_off + xx * 3
                        clean[off] = 0
                        clean[off + 1] = 0
                        clean[off + 2] = 0
                out_p = extrema_dir / f"{tag}.png"
                write_rgb_png(out_p, w, h, bytes(clean))
                emit(
                    f"EXTREMA[{tag}] t={t_s:.2f}s (frame {fnum}): "
                    f"bass_att={ba:.4f}, nucleus_peak_luma={nl:.4f}, nonzero_mask_pct={nz_pct:.2f}% -> {out_p}"
                )

    def cleanup(self) -> None:
        if self.pm_handle:
            self.pm.projectm_destroy(self.pm_handle)
            self.pm_handle = 0
        if self.hglrc:
            opengl32.wglMakeCurrent(None, None)
            opengl32.wglDeleteContext(self.hglrc)
            self.hglrc = 0
        if self.hdc and self.hwnd:
            user32.ReleaseDC(self.hwnd, self.hdc)
            self.hdc = 0
        if self.hwnd:
            user32.DestroyWindow(self.hwnd)
            self.hwnd = 0


def write_rgb_png(path: Path, width: int, height: int, bottom_up_rgb: bytes) -> None:
    """Write a bottom-up RGB framebuffer (from glReadPixels) to a PNG using stdlib zlib only."""
    row_bytes = width * 3
    # Flip vertically from OpenGL bottom-up order to PNG top-down order, prefixing filter byte 0
    scanlines = bytearray()
    for y in range(height - 1, -1, -1):
        start = y * row_bytes
        scanlines.append(0)
        scanlines.extend(bottom_up_rgb[start : start + row_bytes])

    def png_chunk(chunk_type: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
        return struct.pack("!I", len(data)) + chunk_type + data + struct.pack("!I", crc)

    ihdr = struct.pack("!IIBBBBB", width, height, 8, 2, 0, 0, 0)  # 8-bit truecolor RGB
    compressed = zlib.compress(bytes(scanlines), level=6)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", compressed)
        + png_chunk(b"IEND", b"")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png_bytes)


def ensure_default_preset(path: Path) -> Path:
    if not path.is_file():
        path.write_text(DEFAULT_BLACK_MILK, encoding="utf-8")
    return path


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Lightweight MilkDrop (.milk) preset viewer and editor."
    )
    parser.add_argument(
        "preset",
        nargs="?",
        default=None,
        help="Path to a .milk preset file (defaults to black.milk next to the app).",
    )
    parser.add_argument("--width", type=int, default=1280, help="Initial window width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Initial window height (default: 720)")
    parser.add_argument(
        "--verify-seconds",
        type=float,
        default=None,
        help="Render for N seconds, check GL errors & framebuffer pixels, print report, and exit.",
    )
    parser.add_argument(
        "--max-seconds",
        type=float,
        default=60.0,
        help="Hard wall-clock watchdog limit in seconds for --verify-seconds runs (default: 60; exits 124).",
    )
    parser.add_argument(
        "--log",
        type=str,
        default=None,
        help="Optional path to write startup and verification output.",
    )
    parser.add_argument(
        "--audio-stimulus",
        type=str,
        default="none",
        help="Inject synthetic stereo float PCM: none, silence, tone:<Hz>[:amp], sweep:<Hz1>-<Hz2>[:amp], impulse[:bpm[:amp]].",
    )
    parser.add_argument(
        "--sample-rate",
        type=int,
        default=48000,
        help="Sample rate in Hz for --audio-stimulus (default: 48000).",
    )
    parser.add_argument(
        "--vsync",
        type=int,
        default=1,
        choices=[0, 1],
        help="VSync swap interval (1=on default, 0=off for GPU timing checks).",
    )
    parser.add_argument(
        "--gpu-timing",
        action="store_true",
        help="Measure per-frame GPU time using OpenGL GL_TIME_ELAPSED queries.",
    )
    parser.add_argument(
        "--probe-bmt",
        action="store_true",
        help="Load built-in diagnostic preset to read out exact bass/mid/treb and _att values.",
    )
    parser.add_argument(
        "--read-bands",
        type=int,
        default=0,
        help="Decode N horizontal 16-bit diagnostic bands from the center row.",
    )
    parser.add_argument(
        "--save-png",
        type=str,
        default=None,
        help="Optional PNG file path to save the final verified framebuffer.",
    )
    parser.add_argument(
        "--capture-schedule",
        type=str,
        default=None,
        help="Comma-separated timestamps in seconds (e.g. '0.5,4,8,12,16,20,24,28') to snapshot during --verify-seconds.",
    )
    parser.add_argument(
        "--capture-dir",
        type=str,
        default=None,
        help="Directory to write --capture-schedule PNG snapshots (encoded after render loop exits).",
    )
    parser.add_argument(
        "--fps-cap",
        type=float,
        default=0.0,
        help="Optional target FPS cap (e.g. 30, 60, 144; use with --vsync 0).",
    )
    parser.add_argument(
        "--telemetry-csv",
        type=str,
        default=None,
        help="Buffer per-frame RGB offline and write bass_att/mid_att/treb_att/nucleus/nonzero CSV.",
    )
    parser.add_argument(
        "--extrema-dir",
        type=str,
        default=None,
        help="Optional directory to save lowest/highest bass_att PNGs from telemetry run.",
    )
    parser.add_argument(
        "--extrema-window",
        type=str,
        default=None,
        help="Optional 'start_s,end_s' time window for --extrema-dir selection.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.preset:
        preset_path = Path(args.preset)
    else:
        preset_path = ensure_default_preset(app_base_dir() / "fixtures" / "black.milk")

    log_path = Path(args.log) if args.log else None
    save_png = Path(args.save_png) if args.save_png else None
    capture_schedule = (
        [float(x.strip()) for x in args.capture_schedule.split(",") if x.strip()]
        if args.capture_schedule
        else None
    )
    capture_dir = Path(args.capture_dir) if args.capture_dir else None
    telemetry_csv = Path(args.telemetry_csv) if args.telemetry_csv else None
    extrema_dir = Path(args.extrema_dir) if args.extrema_dir else None
    extrema_window = None
    if args.extrema_window:
        parts = [float(x.strip()) for x in args.extrema_window.split(",")]
        extrema_window = (parts[0], parts[1])
    try:
        app = MilkDropEditor(
            preset_path,
            width=args.width,
            height=args.height,
            vsync=args.vsync,
        )
        return app.run(
            verify_seconds=args.verify_seconds,
            max_seconds=args.max_seconds,
            log_path=log_path,
            audio_stimulus=args.audio_stimulus,
            sample_rate=args.sample_rate,
            gpu_timing=args.gpu_timing,
            probe_bmt=args.probe_bmt,
            read_bands=args.read_bands,
            save_png=save_png,
            capture_schedule=capture_schedule,
            capture_dir=capture_dir,
            fps_cap=args.fps_cap,
            telemetry_csv=telemetry_csv,
            extrema_dir=extrema_dir,
            extrema_window=extrema_window,
        )
    except Exception as exc:
        msg = f"MilkDrop Editor failed to start:\n\n{exc}"
        if sys.stderr is not None:
            print(f"[FATAL] {exc}", file=sys.stderr, flush=True)
            traceback.print_exc(file=sys.stderr)
        if log_path is not None:
            try:
                with log_path.open("a", encoding="utf-8") as fh:
                    fh.write(f"[FATAL] {exc}\n")
            except OSError:
                pass
        if args.verify_seconds is None:
            user32.MessageBoxW(None, msg, "MilkDrop Editor Error", 0x10)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
