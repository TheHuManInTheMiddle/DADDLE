# main.py
# -*- coding: utf-8 -*-
"""
D.A.D.D.L.E. — Drag And Drop Detect Launch Event

    python main.py
"""

from __future__ import annotations

import os
import socket
import sys
import threading

from core.crashsite import Crashsite
from gui import DaddleGUI
from gui_frame import GUIFrame

SINGLE_INSTANCE_HOST = "127.0.0.1"
SINGLE_INSTANCE_PORT = 47291


def _acquire_single_instance_lock() -> socket.socket | None:
    """
    Binder en lokal TCP-socket som instanslås.
    Returnerar socketen om detta är den enda instansen, annars None (efter att
    den befintliga instansen fått en signal om att visa sig).
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)

    try:
        sock.bind((SINGLE_INSTANCE_HOST, SINGLE_INSTANCE_PORT))
        sock.listen(5)
        return sock
    except OSError:
        sock.close()
        try:
            with socket.create_connection(
                (SINGLE_INSTANCE_HOST, SINGLE_INSTANCE_PORT), timeout=0.5
            ) as client:
                client.sendall(b"RAISE\n")
        except OSError:
            pass
        return None


def _listen_for_raise(lock_sock: socket.socket, frame: GUIFrame) -> None:
    """Lyssnar på lokala RAISE-signaler och lyfter befintligt fönster till förgrunden."""
    def _bring_to_front():
        try:
            frame.deiconify()
            frame.lift()
            frame.attributes("-topmost", True)
            frame.after(150, lambda: frame.attributes("-topmost", False))
            frame.focus_force()
        except Exception:
            pass

    while True:
        try:
            conn, _ = lock_sock.accept()
            with conn:
                data = conn.recv(64)
                if b"RAISE" in data:
                    frame.after(0, _bring_to_front)
        except OSError:
            break


def main():
    lock_sock = _acquire_single_instance_lock()
    if lock_sock is None:
        print("[D.A.D.D.L.E.] Redan igång — lyfter befintligt fönster och avslutar.")
        sys.exit(0)

    try:
        frame = GUIFrame()
        site = Crashsite()
        frame.content = DaddleGUI(frame, site)
        threading.Thread(
            target=_listen_for_raise, args=(lock_sock, frame), daemon=True
        ).start()
        print(f"[D.A.D.D.L.E.] Crashsite: {site.root}")
        frame.mainloop()
    finally:
        lock_sock.close()


if __name__ == "__main__":
    main()
