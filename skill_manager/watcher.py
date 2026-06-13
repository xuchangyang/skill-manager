"""File system watcher for real-time updates.

Uses watchdog on macOS (FSEvents) with a polling fallback.
"""

from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Callable, Optional

from .config import load_settings, resolve_path

ChangeCallback = Callable[[], None]

_watcher_thread: Optional[threading.Thread] = None
_stop_event = threading.Event()
_callbacks: list[ChangeCallback] = []
_lock = threading.Lock()


def register_callback(cb: ChangeCallback) -> None:
    with _lock:
        if cb not in _callbacks:
            _callbacks.append(cb)


def unregister_callback(cb: ChangeCallback) -> None:
    with _lock:
        if cb in _callbacks:
            _callbacks.remove(cb)


def start(interval: float = 3.0) -> None:
    global _watcher_thread, _stop_event

    if _watcher_thread and _watcher_thread.is_alive():
        return

    _stop_event.clear()

    try:
        from watchdog.observers import Observer
        from watchdog.events import FileSystemEventHandler

        _start_watchdog(Observer, FileSystemEventHandler, interval)
    except ImportError:
        _start_polling(interval)


def _start_watchdog(
    Observer: type,
    FileSystemEventHandler: type,
    interval: float,
) -> None:
    global _watcher_thread

    class Handler(FileSystemEventHandler):  # type: ignore
        def __init__(self):
            super().__init__()
            self._last_trigger = 0.0

        def on_any_event(self, event):
            now = time.time()
            if now - self._last_trigger < 2.0:
                return
            self._last_trigger = now
            _notify()

    settings = load_settings()
    handler = Handler()
    observer = Observer()

    for path_str in settings.scan_paths:
        path = resolve_path(path_str)
        if path.exists():
            observer.schedule(handler, str(path), recursive=True)

    def _run():
        observer.start()
        _stop_event.wait()
        observer.stop()
        observer.join()

    _watcher_thread = threading.Thread(target=_run, daemon=True)
    _watcher_thread.start()


def _start_polling(interval: float) -> None:
    global _watcher_thread

    def _poll():
        mtimes: dict[str, float] = {}
        while not _stop_event.is_set():
            changed = False
            settings = load_settings()
            for path_str in settings.scan_paths:
                path = resolve_path(path_str)
                if not path.exists():
                    continue
                new_mtimes = _scan_mtimes(path, mtimes)
                for p, mt in new_mtimes.items():
                    old = mtimes.get(p)
                    if old is None or abs(mt - old) > 0.1:
                        changed = True
                        break
                mtimes.update(new_mtimes)
            if changed:
                _notify()
            _stop_event.wait(interval)

    _watcher_thread = threading.Thread(target=_poll, daemon=True)
    _watcher_thread.start()


def _scan_mtimes(path: Path, existing: dict[str, float]) -> dict[str, float]:
    mtimes: dict[str, float] = {}
    try:
        for entry in path.rglob("*"):
            if entry.is_file() and not entry.name.startswith("."):
                try:
                    mtimes[str(entry)] = entry.stat().st_mtime
                except OSError:
                    pass
    except (PermissionError, OSError):
        pass
    return mtimes


def _notify() -> None:
    with _lock:
        cbs = list(_callbacks)
    for cb in cbs:
        try:
            cb()
        except Exception:
            pass


def stop() -> None:
    _stop_event.set()
