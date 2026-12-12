"""One Tk interpreter per session. A new top-level window isolates each test."""

import os
import sys

import pytest


@pytest.fixture(scope="session")
def tk_session():
    if sys.platform.startswith("linux") and not os.environ.get("DISPLAY"):
        pytest.skip("Tk needs a display")
    tk = pytest.importorskip("tkinter")
    root = tk.Tk()
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def tk_window(tk_session):
    import tkinter as tk

    window = tk.Toplevel(tk_session)
    window.withdraw()
    return window
