"""Printer tab for the shared desktop manager."""

import asyncio
import tkinter as tk
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
from tkinter import messagebox, ttk

from fleet.locking import Busy

from .profiles import FIELDS, ProfileError, Profiles, probe


class Editor(ttk.Frame):
    def __init__(self, master, path, on_change):
        super().__init__(master, padding=(22, 16))
        self.path, self.on_change = path, on_change
        self.selected = None
        self.db = None
        self.fields = {}
        self.generation = 0
        self.columnconfigure(1, weight=1)
        ttk.Label(self, text="Printers", font=("TkDefaultFont", 17, "bold"), foreground="#13554e").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(self, text="Add a printer or select one to edit. Test before you save.").grid(
            row=0, column=1, sticky="w"
        )
        sidebar = ttk.Frame(self)
        sidebar.grid(row=1, column=0, sticky="nsew", padx=(0, 22), pady=(12, 0))
        self.list = tk.Listbox(
            sidebar,
            width=21,
            height=15,
            exportselection=False,
            relief="flat",
            borderwidth=6,
            activestyle="none",
            selectbackground="#14594d",
        )
        self.list.pack(fill="both", expand=True)
        self.list.bind("<<ListboxSelect>>", lambda e: self.load_selected())
        ttk.Button(sidebar, text="+  Add printer", command=self.new).pack(fill="x", pady=(8, 3))
        ttk.Button(sidebar, text="Remove selected", command=self.remove).pack(fill="x")
        form = ttk.Frame(self)
        form.grid(row=1, column=1, sticky="nsew", pady=(10, 0))
        form.columnconfigure(1, weight=1)
        sections = {
            "api_key_env": "Authentication   ·   Optional, enter variable names only",
            "ssh": "OpenSSH   ·   Optional, use existing aliases",
            "config_entry": "Advanced   ·   Leave blank to use printer.cfg",
        }
        r = 0
        for key, label in {"name": "Printer name", **FIELDS}.items():
            if key in sections:
                ttk.Label(form, text=sections[key], font=("TkDefaultFont", 9, "bold")).grid(
                    row=r, column=0, columnspan=2, sticky="w", pady=(12, 4)
                )
                r += 1
            val = self.fields[key] = tk.StringVar()
            val.trace_add("write", self.dirty)
            ttk.Label(form, text=label).grid(row=r, column=0, sticky="w", padx=(0, 18))
            ttk.Entry(form, textvariable=val, width=40).grid(row=r, column=1, sticky="ew", pady=3)
            r += 1
        bar = ttk.Frame(form)
        bar.grid(row=r, column=0, columnspan=2, sticky="ew", pady=(15, 0))
        self.buttons = {}
        for label, cmd in (
            ("Test & discover", self.test),
            ("Test SSH", lambda: self.test(True)),
            ("Save printer", self.save),
        ):
            btn = self.buttons[label] = ttk.Button(bar, text=label, command=cmd)
            btn.pack(side="right" if label.startswith("Save") else "left", padx=2)
        self.note = tk.StringVar()
        ttk.Label(self, textvariable=self.note, wraplength=680, justify="left").grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(12, 0)
        )
        self.path.trace_add("write", self.invalidated)
        self.reload()

    def dirty(self, *args):
        self.generation += 1
        if hasattr(self, "note"):
            self.note.set("Test checks Moonraker without saving. Leave optional fields blank if unused.")

    def invalidated(self, *args):
        self.db = None
        self.list.delete(0, "end")
        self.new()
        self.note.set("File path changed. Choose Reload to read the selected file.")

    def reload(self, name=None):
        self.invalidated()
        try:
            self.db = Profiles(Path(self.path.get()))
        except (OSError, ValueError):
            self.note.set(
                "Cannot open profiles. Check the file format, names and permissions. No changes made."
            )
            return
        for item in self.db.rows:
            self.list.insert("end", item)
        if self.db.rows:
            index = list(self.db.rows).index(name) if name in self.db.rows else 0
            self.list.selection_set(index)
            self.load_selected()
        else:
            self.note.set("Start with a name and the Moonraker address, such as http://printer.local:7125")

    def new(self):
        self.list.selection_clear(0, "end")
        self.selected = None
        for v in self.fields.values():
            v.set("")

    def load_selected(self):
        if not self.list.curselection():
            return
        self.selected = self.list.get(self.list.curselection()[0])
        for key, var in self.fields.items():
            var.set(self.selected if key == "name" else self.db.rows[self.selected].get(key, ""))

    def draft(self):
        if self.db is None:
            raise ProfileError("Reload the file first.")
        row = dict(self.db.rows.get(self.selected, {}))
        for key in FIELDS:
            value = self.fields[key].get().strip()
            if value:
                row[key] = value
            else:
                row.pop(key, None)
        return self.fields["name"].get().strip(), row

    def save(self, remove=False):
        try:
            name, row = (None, None) if remove else self.draft()
            self.db.change(self.selected, name, row)
            self.reload(name)
            self.on_change()
            self.note.set(
                "Profile removed." if remove else "Saved. Select the AI clients tab to connect your apps."
            )
        except (ProfileError, Busy) as e:
            self.note.set(str(e))
        except (OSError, ValueError):
            self.note.set("Cannot save this file. Check its location and permissions.")

    def remove(self):
        if self.selected and messagebox.askyesno(
            "Remove printer",
            f"Remove {self.selected} from the shared file? This only removes the local profile.",
        ):
            self.save(True)

    def test(self, ssh=False):
        try:
            name, row = self.draft()
        except ProfileError as e:
            self.note.set(str(e))
            return
        self.dirty()
        seq = self.generation
        queue = Queue()
        self.note.set("Checking the SSH route…" if ssh else "Reading Moonraker and Klipper capabilities…")

        def worker():
            try:
                queue.put(asyncio.run(probe(name, row, ssh=ssh)))
            except ProfileError as e:
                queue.put(str(e))
            except Exception:
                queue.put(
                    "Could not connect. Check SSH and keys."
                    if ssh
                    else "Connection failed. Verify the URL, printer power, network and authentication."
                )

        def show():
            if seq != self.generation:
                return
            try:
                self.note.set(queue.get_nowait())
            except Empty:
                self.after(90, show)

        Thread(target=worker, daemon=True).start()
        self.after(90, show)
