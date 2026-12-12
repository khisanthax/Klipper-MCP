"""Graphical client manager. All file changes require explicit selection."""

import tkinter as tk
from dataclasses import replace
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .clients import configure, custom
from .editor import Editor


class Manager:
    def __init__(self, root, targets, run):
        self.root = root
        self.run = run
        self.clients = {c.key: c for c in targets}
        self.clients.setdefault("other", None)
        self.selected = {}
        self.states = {}
        self.locations = {}
        root.title("Klipper MCP")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)
        head = ttk.Frame(root, padding=(18, 12))
        head.grid(sticky="ew")
        head.columnconfigure(1, weight=1)
        self.profiles = tk.StringVar(value=str(run.profiles))
        ttk.Label(head, text="Shared profiles").grid(row=0, column=0)
        ttk.Entry(head, textvariable=self.profiles, width=54).grid(row=0, column=1, sticky="ew", padx=8)
        ttk.Button(head, text="Browse…", command=self.browse).grid(row=0, column=2)
        self.tabs = ttk.Notebook(root)
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.editor = Editor(self.tabs, self.profiles, self.refresh)
        ttk.Button(head, text="Reload", command=self.reload).grid(row=0, column=3, padx=6)
        self.tabs.add(self.editor, text="   Printers   ")
        box = ttk.Frame(self.tabs, padding=(18, 14))
        self.tabs.add(box, text="   AI clients   ")
        box.columnconfigure(3, weight=1)
        ttk.Label(
            box, text="Connect your AI clients", font=("TkDefaultFont", 18, "bold"), foreground="#13554e"
        ).grid(row=0, column=0, columnspan=5, sticky="w")
        ttk.Label(
            box,
            text="Select the apps to connect to your shared printers. Each app keeps its other settings.",
        ).grid(row=1, column=0, columnspan=5, sticky="w", pady=(2, 14))
        ttk.Separator(box).grid(row=3, column=0, columnspan=5, sticky="ew", pady=12)
        for i, text in enumerate(("Client", "Detection", "Klipper MCP", "Settings file")):
            ttk.Label(box, text=text, font=("TkDefaultFont", 9, "bold")).grid(
                row=4, column=i, sticky="w", padx=(0, 12)
            )
        for row, (key, client) in enumerate(self.clients.items(), 5):
            self.selected[key] = tk.BooleanVar()
            self.states[key] = tk.StringVar()
            self.locations[key] = tk.StringVar()
            ttk.Checkbutton(
                box, text=client.label if client else "Other JSON client", variable=self.selected[key]
            ).grid(row=row, column=0, sticky="w", padx=(0, 15))
            found = (
                "Detected"
                if client and client.detected
                else "Settings found"
                if client and client.path.exists()
                else "Unknown"
                if client
                else "Manual"
            )
            ttk.Label(box, text=found, width=16).grid(row=row, column=1, sticky="w")
            ttk.Label(box, textvariable=self.states[key], width=19).grid(row=row, column=2, sticky="w")
            field = ttk.Entry(box, textvariable=self.locations[key], state="readonly", width=32)
            field.grid(row=row, column=3, sticky="ew", padx=(0, 6))
            ttk.Button(box, text="Choose…", command=lambda k=key: self.choose(k)).grid(
                row=row, column=4, pady=2
            )
        bar = ttk.Frame(box)
        bar.grid(row=row + 1, column=0, columnspan=5, sticky="ew", pady=(14, 0))
        ttk.Button(bar, text="Refresh", command=self.refresh).pack(side="left")
        self.buttons = {}
        for key in ("register", "update", "remove"):
            self.buttons[key] = ttk.Button(
                bar, text=key.capitalize(), command=lambda k=key: self.perform(k)
            )
            self.buttons[key].pack(side="right", padx=(8, 0))
        self.note = tk.StringVar()
        ttk.Label(box, textvariable=self.note, wraplength=740).grid(
            row=row + 2, column=0, columnspan=5, sticky="w", pady=(12, 0)
        )
        self.profiles.trace_add("write", lambda *_: self.refresh())
        self.refresh()

    def reload(self):
        self.editor.reload()
        self.refresh()

    def browse(self):
        path = filedialog.askopenfilename(
            title="Select shared printer profiles", filetypes=[("JSON", "*.json"), ("All", "*")]
        )
        if path:
            self.profiles.set(path)
            self.reload()

    def choose(self, key):
        path = filedialog.asksaveasfilename(
            title="Choose existing or new client settings file", confirmoverwrite=False
        )
        if not path:
            return
        client = self.clients[key]
        self.clients[key] = replace(client, path=Path(path)) if client else custom(path)
        self.selected[key].set(True)
        self.refresh()

    def refresh(self):
        run = replace(self.run, profiles=Path(self.profiles.get()).expanduser().absolute())
        for key, client in self.clients.items():
            self.locations[key].set(str(client.path) if client else "")
            self.states[key].set(client.status(run) if client else "Choose a file")
        if self.editor.db is None or self.editor.db.path != run.profiles.resolve():
            hint = "Choose Reload to check the selected profile file before connecting an app."
        elif not self.editor.db.rows:
            hint = "Open Printers, enter a name and Moonraker URL, then choose Save printer."
        else:
            hint = (
                "Close selected apps. Choose Register for a new connection or Update to change it. "
                "Existing settings are backed up."
            )
        self.note.set(hint)

    def perform(self, operation):
        keys = [key for key, flag in self.selected.items() if flag.get()]
        if not keys or any(not self.clients[k] for k in keys):
            return messagebox.showinfo(
                "Select clients", "Select at least one client and choose its settings file."
            )
        selected = [self.clients[k] for k in keys]
        run = replace(self.run, profiles=Path(self.profiles.get()).expanduser().resolve())
        if operation != "remove" and not run.profiles.is_file():
            return messagebox.showinfo(
                "Set up a printer",
                "Open Printers, enter a name and Moonraker URL and choose Save printer. Or browse to an existing profile file.",
            )
        summary = "\n".join(f"{c.label}  ·  {c.path}" for c in selected)
        details = (
            "Remove only the selected registrations?"
            if operation == "remove"
            else f"Server  ·  {run.script}\nProfiles  ·  {run.profiles}\n\nThese clients can control printers and access configured hosts."
        )
        if not messagebox.askokcancel(operation.capitalize() + " Klipper MCP", summary + "\n\n" + details):
            return
        results, errors = configure(selected, run, operation)
        self.refresh()
        for key in results:
            self.selected[key].set(False)
        show = messagebox.showwarning if errors else messagebox.showinfo
        show(
            "Klipper MCP",
            "\n".join(f"{self.clients[k].label}  ·  {v}" for k, v in {**results, **errors}.items())
            + "\n\nRestart clients whose settings changed.",
        )


def launch(clients, run):
    root = tk.Tk()
    Manager(root, clients, run)
    root.mainloop()
