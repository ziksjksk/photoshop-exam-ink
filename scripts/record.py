"""Optional silent Windows capture of one explicit Photoshop window. No desktop fallback."""
import argparse
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import sys
import time

import numpy as np
import threading

from render import Movie
from verify import video


def window(document=None):
    if sys.platform != "win32":
        raise SystemExit("Window capture requires Windows. Use render.py for offline video.")
    api = ctypes.WinDLL("user32")
    api.GetForegroundWindow.restype = wintypes.HWND
    hwnd = api.GetForegroundWindow()
    if document:
        api.FindWindowW.restype = wintypes.HWND
        hwnd = api.FindWindowW("Photoshop", None)
        title = ctypes.create_unicode_buffer(512)
        if not hwnd or not api.GetWindowTextW(wintypes.HWND(hwnd), title, len(title)) or document not in title.value:
            raise RuntimeError("Expected Photoshop document is not active")
    if not hwnd:
        raise RuntimeError("No foreground window")
    name = ctypes.create_unicode_buffer(256)
    api.GetClassNameW(wintypes.HWND(hwnd), name, len(name))
    if name.value != "Photoshop" or api.IsIconic(wintypes.HWND(hwnd)):
        raise RuntimeError("Focus the main Photoshop window. Capture stopped.")
    return hwnd


def capture(path, seconds, delay, fps, document=None):
    if path.exists() or path.suffix.lower() != ".mp4":
        raise ValueError("Choose an unused .mp4 path")
    if not (0 < seconds <= 14400 and 0 <= delay <= 60 and 24 <= fps <= 60):
        raise ValueError("Check duration, delay and FPS")
    if sys.platform != "win32":
        raise SystemExit("Windows only")
    print("Focus Photoshop. Hide private tabs. Recording starts in",delay,"seconds.",flush=True)
    time.sleep(delay)
    hwnd = window(document)
    try:
        from windows_capture import WindowsCapture
    except ImportError:
        raise SystemExit("Install optional windows-capture 2.0.1+ for real window capture.")
    backend = WindowsCapture(window_hwnd=hwnd, cursor_capture=False)
    ready = threading.Event()
    closed = threading.Event()
    latest = [None]

    @backend.event
    def on_frame_arrived(frame, capture_control):
        latest[0] = frame.frame_buffer.copy()
        ready.set()

    @backend.event
    def on_closed():
        closed.set()

    movie = None
    repeated = 0
    previous = None
    target = max(1, round(seconds*fps))
    control = backend.start_free_threaded()
    try:
        if not ready.wait(8):
            raise RuntimeError("No frames from Windows Graphics Capture")
        start = time.monotonic()
        while movie is None or movie.count < target:
            if closed.is_set() or window(document)!=hwnd:
                raise RuntimeError("Window changed")
            frame = latest[0]
            h,w = (v//2*2 for v in frame.shape[:2])
            if w<320 or h<200:
                raise RuntimeError("Window too small")
            if movie is None:
                size = (w,h)
                movie = Movie(path,w,h,fps)
            if size!=(w,h):
                raise RuntimeError("Window resized during recording")
            current = np.ascontiguousarray(frame[:h,:w,2::-1])
            if current[h//3:2*h//3:8,w//3:2*w//3:8].max()<12:
                raise RuntimeError("Black canvas. Check GPU and document visibility.")
            due = min(target, int((time.monotonic()-start)*fps)+1)
            missed = max(0,due-movie.count-1)
            if missed:
                movie.send(previous if previous is not None else current,missed)
                repeated += missed
            previous = current
            movie.send(current)
            time.sleep(max(0,start+movie.count/fps-time.monotonic()))
    finally:
        control.stop()
        if movie:
            movie.close()
    stats = video(path,target)
    stats.update(mode="Photoshop window", repeated_frames=repeated)
    print(json.dumps(stats))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--seconds",type=float,required=True)
    parser.add_argument("--delay",type=float,default=5)
    parser.add_argument("--fps",type=int,default=30)
    parser.add_argument("--document", help="Lock capture to a Photoshop document title substring")
    args=parser.parse_args()
    capture(args.output,args.seconds,args.delay,args.fps,args.document)
