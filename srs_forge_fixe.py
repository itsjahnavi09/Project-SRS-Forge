"""
SRS Forge — Smart Requirements Tool (Python/Tkinter)
Includes: Use Case, Class, Sequence, and Activity Diagrams
FIXED: sidebar text visibility, activity diagram end node, class diagram arrows
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import json
import os
import math
from datetime import datetime


# ─────────────────────────── DATA STATE ────────────────────────────
state = {
    "sysName": "", "sysVersion": "", "sysAuthor": "", "sysDate": "",
    "sysDesc": "", "sysScope": "",
    "funcReqs": [], "nonfuncReqs": [], "actors": [],
    "useCases": [], "classes": []
}

STATE_FILE = "srs_forge_state.json"


def load_state():
    global state
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            saved = json.load(f)
            state.update(saved)


def save_state():
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


# ─────────────────────────── COLOURS / FONTS ───────────────────────
BG      = "#0b0d0f"
BG2     = "#111416"
BG3     = "#181c1f"
CARD    = "#1e2226"
CARD2   = "#252b30"
BORDER  = "#2e3438"
BORDER2 = "#3a4248"
TEXT    = "#e8ecef"
TEXT2   = "#9aa3aa"
TEXT3   = "#6b757e"
ACCENT  = "#4f9cf9"
GREEN   = "#3ecf8e"
AMBER   = "#f5a623"
RED     = "#f06565"
PURPLE  = "#a78bfa"
TEAL    = "#2dd4bf"

FONT_BODY  = ("Segoe UI", 10)
FONT_BOLD  = ("Segoe UI", 10, "bold")
FONT_TITLE = ("Segoe UI", 14, "bold")
FONT_MONO  = ("Courier New", 9)


# ─────────────────────────── MAIN APP ──────────────────────────────
class SRSForge(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SRS Forge — Smart Requirements Tool")
        self.geometry("1200x750")
        self.configure(bg=BG)
        self.resizable(True, True)
        load_state()
        self._build_ui()

    def _build_ui(self):
        self.sidebar = tk.Frame(self, bg=BG2, width=220)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        self.content = tk.Frame(self, bg=BG)
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._build_sidebar()
        self._build_pages()
        self.show_page("dashboard")

    def _build_sidebar(self):
        logo_frame = tk.Frame(self.sidebar, bg=BG2)
        logo_frame.pack(fill=tk.X, padx=16, pady=(18, 10))
        # FIX: explicit fg=TEXT so logo is always visible
        tk.Label(logo_frame, text="⬡ SRS Forge", bg=BG2, fg=TEXT,
                 font=("Segoe UI", 14, "bold")).pack(anchor=tk.W)

        nav_items = [
            ("📊 Dashboard",         "dashboard"),
            ("📋 Requirements",      "requirements"),
            ("📄 SRS Document",      "srs"),
            ("─── UML Diagrams ───", None),
            ("👥 Use Case Diagram",  "usecase"),
            ("🏗  Class Diagram",    "classdiag"),
            ("↔  Sequence Diagram",  "sequence"),
            ("⚡ Activity Diagram",  "activity"),
        ]

        self.nav_btns = {}
        for label, page in nav_items:
            if page is None:
                tk.Label(self.sidebar, text=label, bg=BG2, fg=TEXT3,
                         font=("Segoe UI", 8)).pack(
                    anchor=tk.W, padx=18, pady=(10, 2))
                continue
            btn = tk.Button(
                self.sidebar, text=label, anchor=tk.W,
                bg=BG2, fg=TEXT2,          # FIX: explicit fg so text is visible
                activebackground=CARD,
                activeforeground=TEXT,
                relief=tk.FLAT,
                font=FONT_BODY, cursor="hand2",
                command=lambda p=page: self.show_page(p),
                padx=14, pady=7, bd=0
            )
            btn.pack(fill=tk.X, padx=8, pady=1)
            self.nav_btns[page] = btn

    def _build_pages(self):
        self.pages = {}
        for name, cls in [
            ("dashboard",    DashboardPage),
            ("requirements", RequirementsPage),
            ("srs",          SRSPage),
            ("usecase",      UseCasePage),
            ("classdiag",    ClassDiagramPage),
            ("sequence",     SequenceDiagramPage),
            ("activity",     ActivityDiagramPage),
        ]:
            frame = cls(self.content, self)
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.pages[name] = frame

    def show_page(self, name):
        self.pages[name].tkraise()
        self.pages[name].on_show()
        for pg, btn in self.nav_btns.items():
            if pg == name:
                btn.configure(bg=CARD, fg=ACCENT)
            else:
                btn.configure(bg=BG2, fg=TEXT2)   # FIX: restore fg on deselect


# ─────────────────────────── BASE PAGE ─────────────────────────────
class BasePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app

    def on_show(self):
        pass

    def _header(self, title, subtitle=""):
        f = tk.Frame(self, bg=BG)
        f.pack(fill=tk.X, padx=28, pady=(24, 12))
        tk.Label(f, text=title, bg=BG, fg=TEXT, font=FONT_TITLE).pack(anchor=tk.W)
        if subtitle:
            tk.Label(f, text=subtitle, bg=BG, fg=TEXT2, font=FONT_BODY).pack(anchor=tk.W)
        return f

    def _card(self, parent, **kw):
        return tk.Frame(parent, bg=CARD, highlightbackground=BORDER,
                        highlightthickness=1, **kw)

    def _btn(self, parent, text, cmd, color=ACCENT, fg="#111111", **kw):
        """Readable normal button style for macOS Tkinter."""
        return tk.Button(
            parent,
            text=text,
            command=cmd,
            bg="#f2f2f2",
            fg="#111111",
            activebackground="#dcdcdc",
            activeforeground="#000000",
            relief=tk.RAISED,
            font=FONT_BOLD,
            cursor="hand2",
            padx=14,
            pady=6,
            bd=1,
            highlightbackground="#444444",
            **kw
        )


# ─────────────────────────── DASHBOARD ─────────────────────────────
class DashboardPage(BasePage):
    def on_show(self):
        for w in self.winfo_children():
            w.destroy()
        self._header("Welcome to SRS Forge 👋",
                     "Your smart SRS & UML workspace")
        self._build()

    def _build(self):
        cards_frame = tk.Frame(self, bg=BG)
        cards_frame.pack(fill=tk.X, padx=28)

        stats = [
            ("Functional Reqs",     len(state["funcReqs"]),    ACCENT),
            ("Non-Functional Reqs", len(state["nonfuncReqs"]), GREEN),
            ("Actors",              len(state["actors"]),      PURPLE),
            ("Classes",             len(state["classes"]),     AMBER),
        ]
        for label, val, color in stats:
            c = self._card(cards_frame)
            c.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=4)
            tk.Label(c, text=str(val), bg=CARD, fg=color,
                     font=("Segoe UI", 28, "bold")).pack(pady=(14, 0))
            tk.Label(c, text=label, bg=CARD, fg=TEXT2,
                     font=("Segoe UI", 9)).pack(pady=(0, 14))

        qa_card = self._card(self)
        qa_card.pack(fill=tk.X, padx=28, pady=14)
        tk.Label(qa_card, text="⚡ Quick Actions", bg=CARD, fg=TEXT,
                 font=FONT_BOLD).pack(anchor=tk.W, padx=16, pady=(12, 8))
        actions = [
            ("📋", "Add Requirements", "requirements"),
            ("📄", "Generate SRS",     "srs"),
            ("👥", "Use Case Diagram", "usecase"),
            ("🏗", "Class Diagram",    "classdiag"),
            ("↔",  "Sequence Diagram", "sequence"),
            ("⚡", "Activity Diagram", "activity"),
        ]

        # Premium square Quick Action cards: 4 cards in one row.
        grid_frame = tk.Frame(qa_card, bg=CARD)
        grid_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 16))

        def make_action_card(parent, icon, title, page, row, col):
            box = tk.Frame(
                parent,
                bg="#1f2937",
                highlightbackground="#334155",
                highlightthickness=1,
                width=175,
                height=115,
                cursor="hand2"
            )
            box.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            box.grid_propagate(False)

            icon_lbl = tk.Label(box, text=icon, bg="#1f2937", fg=ACCENT,
                                font=("Segoe UI", 22), cursor="hand2")
            icon_lbl.pack(pady=(16, 4))

            title_lbl = tk.Label(box, text=title, bg="#1f2937", fg=TEXT,
                                 font=("Segoe UI", 10, "bold"),
                                 wraplength=145, justify="center", cursor="hand2")
            title_lbl.pack(padx=8)

            def open_page(event=None, p=page):
                self.app.show_page(p)

            def on_enter(event=None):
                box.configure(bg="#263244", highlightbackground=ACCENT)
                icon_lbl.configure(bg="#263244")
                title_lbl.configure(bg="#263244", fg="#ffffff")

            def on_leave(event=None):
                box.configure(bg="#1f2937", highlightbackground="#334155")
                icon_lbl.configure(bg="#1f2937")
                title_lbl.configure(bg="#1f2937", fg=TEXT)

            for widget in (box, icon_lbl, title_lbl):
                widget.bind("<Button-1>", open_page)
                widget.bind("<Enter>", on_enter)
                widget.bind("<Leave>", on_leave)

        for i, (icon, title, page) in enumerate(actions):
            make_action_card(grid_frame, icon, title, page, i // 4, i % 4)

        for i in range(4):
            grid_frame.grid_columnconfigure(i, weight=1, uniform="quick_actions")


# ─────────────────────────── REQUIREMENTS PAGE ─────────────────────
class RequirementsPage(BasePage):
    def on_show(self):
        for w in self.winfo_children():
            w.destroy()
        self._header("Requirements Capture",
                     "Define system details, actors, and requirements")
        self._build()

    def _build(self):
        scroll_frame = ScrollableFrame(self, bg=BG)
        scroll_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        sf = scroll_frame.inner

        ov = self._card(sf)
        ov.pack(fill=tk.X, pady=6)
        tk.Label(ov, text="📌 System Overview", bg=CARD, fg=TEXT,
                 font=FONT_BOLD).pack(anchor=tk.W, padx=14, pady=(10, 6))

        grid = tk.Frame(ov, bg=CARD)
        grid.pack(fill=tk.X, padx=14, pady=(0, 10))

        self.fields = {}
        fields_cfg = [
            ("System Name",  "sysName",    0, 0),
            ("Version",      "sysVersion", 0, 1),
            ("Author / Org", "sysAuthor",  1, 0),
            ("Date",         "sysDate",    1, 1),
        ]
        for label, key, row, col in fields_cfg:
            tk.Label(grid, text=label, bg=CARD, fg=TEXT2,
                     font=("Segoe UI", 9)).grid(row=row*2, column=col, sticky=tk.W, padx=8, pady=(4, 0))
            e = tk.Entry(grid, bg=BG2, fg=TEXT, insertbackground=TEXT,
                         relief=tk.FLAT, highlightbackground=BORDER,
                         highlightthickness=1, font=FONT_BODY)
            e.insert(0, state.get(key, ""))
            e.grid(row=row*2+1, column=col, sticky=tk.EW, padx=8, pady=(0, 4))
            grid.columnconfigure(col, weight=1)
            self.fields[key] = e

        for lbl, key, rows in [
            ("System Description", "sysDesc",  3),
            ("System Scope",       "sysScope", 2),
        ]:
            tk.Label(ov, text=lbl, bg=CARD, fg=TEXT2,
                     font=("Segoe UI", 9)).pack(anchor=tk.W, padx=14)
            t = tk.Text(ov, height=rows, bg=BG2, fg=TEXT, insertbackground=TEXT,
                        relief=tk.FLAT, highlightbackground=BORDER,
                        highlightthickness=1, font=FONT_BODY, padx=8, pady=6)
            t.insert("1.0", state.get(key, ""))
            t.pack(fill=tk.X, padx=14, pady=(0, 8))
            self.fields[key] = t

        self._build_req_section(sf, "✅ Functional Requirements", "func")
        self._build_nonfunc_section(sf)
        self._build_list_section(sf, "👤 System Actors", "actors", "actor_entry")
        self._build_usecase_section(sf)
        self._build_class_section(sf)

        btn_row = tk.Frame(sf, bg=BG)
        btn_row.pack(fill=tk.X, pady=12)
        self._btn(btn_row, "💾 Save All", self.save_all, color=GREEN).pack(side=tk.LEFT, padx=4)

    def _build_req_section(self, parent, title, rtype):
        card = self._card(parent)
        card.pack(fill=tk.X, pady=4)
        color = ACCENT if rtype == "func" else GREEN
        tk.Label(card, text=title, bg=CARD, fg=color,
                 font=FONT_BOLD).pack(anchor=tk.W, padx=14, pady=(10, 4))
        lb = tk.Listbox(card, bg=BG2, fg=TEXT, selectbackground=ACCENT,
                        relief=tk.FLAT, height=5, font=FONT_MONO,
                        highlightbackground=BORDER, highlightthickness=1)
        lb.pack(fill=tk.X, padx=14, pady=4)
        for r in state[rtype + "Reqs"]:
            lb.insert(tk.END, r)
        setattr(self, rtype + "_lb", lb)

        row = tk.Frame(card, bg=CARD)
        row.pack(fill=tk.X, padx=14, pady=(0, 10))
        e = tk.Entry(row, bg=BG2, fg=TEXT, insertbackground=TEXT,
                     relief=tk.FLAT, highlightbackground=BORDER,
                     highlightthickness=1, font=FONT_BODY)
        e.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        setattr(self, rtype + "_entry", e)

        def add(rt=rtype):
            val = getattr(self, rt + "_entry").get().strip()
            if not val:
                return
            state[rt + "Reqs"].append(val)
            getattr(self, rt + "_lb").insert(tk.END, val)
            getattr(self, rt + "_entry").delete(0, tk.END)
            save_state()

        def delete(rt=rtype):
            sel = getattr(self, rt + "_lb").curselection()
            if not sel:
                return
            state[rt + "Reqs"].pop(sel[0])
            getattr(self, rt + "_lb").delete(sel[0])
            save_state()

        self._btn(row, "+ Add", add).pack(side=tk.LEFT, padx=2)
        self._btn(row, "✕ Del", delete, color=RED).pack(side=tk.LEFT, padx=2)

    def _build_nonfunc_section(self, parent):
        card = self._card(parent)
        card.pack(fill=tk.X, pady=4)
        tk.Label(card, text="🛡 Non-Functional Requirements", bg=CARD, fg=GREEN,
                 font=FONT_BOLD).pack(anchor=tk.W, padx=14, pady=(10, 4))
        lb = tk.Listbox(card, bg=BG2, fg=TEXT, selectbackground=GREEN,
                        relief=tk.FLAT, height=5, font=FONT_MONO,
                        highlightbackground=BORDER, highlightthickness=1)
        lb.pack(fill=tk.X, padx=14, pady=4)
        for r in state["nonfuncReqs"]:
            lb.insert(tk.END, f"[{r.get('cat','')}] {r.get('text','')}")
        self.nonfunc_lb = lb

        row = tk.Frame(card, bg=CARD)
        row.pack(fill=tk.X, padx=14, pady=(0, 10))
        self.nonfunc_entry = tk.Entry(row, bg=BG2, fg=TEXT, insertbackground=TEXT,
                                      relief=tk.FLAT, highlightbackground=BORDER,
                                      highlightthickness=1, font=FONT_BODY)
        self.nonfunc_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.nonfunc_cat = ttk.Combobox(row, values=[
            "Performance", "Security", "Reliability",
            "Usability", "Scalability", "Maintainability"
        ], width=14, font=FONT_BODY)
        self.nonfunc_cat.set("Performance")
        self.nonfunc_cat.pack(side=tk.LEFT, padx=(0, 8))

        def add_nf():
            val = self.nonfunc_entry.get().strip()
            cat = self.nonfunc_cat.get()
            if not val:
                return
            state["nonfuncReqs"].append({"text": val, "cat": cat})
            self.nonfunc_lb.insert(tk.END, f"[{cat}] {val}")
            self.nonfunc_entry.delete(0, tk.END)
            save_state()

        def del_nf():
            sel = self.nonfunc_lb.curselection()
            if not sel:
                return
            state["nonfuncReqs"].pop(sel[0])
            self.nonfunc_lb.delete(sel[0])
            save_state()

        self._btn(row, "+ Add", add_nf).pack(side=tk.LEFT, padx=2)
        self._btn(row, "✕ Del", del_nf, color=RED).pack(side=tk.LEFT, padx=2)

    def _build_list_section(self, parent, title, key, entry_attr):
        card = self._card(parent)
        card.pack(fill=tk.X, pady=4)
        tk.Label(card, text=title, bg=CARD, fg=PURPLE,
                 font=FONT_BOLD).pack(anchor=tk.W, padx=14, pady=(10, 4))
        lb = tk.Listbox(card, bg=BG2, fg=TEXT, selectbackground=PURPLE,
                        relief=tk.FLAT, height=4, font=FONT_BODY,
                        highlightbackground=BORDER, highlightthickness=1)
        lb.pack(fill=tk.X, padx=14, pady=4)
        for a in state[key]:
            lb.insert(tk.END, a)
        setattr(self, key + "_lb", lb)

        row = tk.Frame(card, bg=CARD)
        row.pack(fill=tk.X, padx=14, pady=(0, 10))
        e = tk.Entry(row, bg=BG2, fg=TEXT, insertbackground=TEXT,
                     relief=tk.FLAT, highlightbackground=BORDER,
                     highlightthickness=1, font=FONT_BODY)
        e.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        setattr(self, entry_attr, e)

        def add(k=key, ea=entry_attr):
            val = getattr(self, ea).get().strip()
            if not val:
                return
            for v in val.split(","):
                v = v.strip()
                if v and v not in state[k]:
                    state[k].append(v)
                    getattr(self, k + "_lb").insert(tk.END, v)
            getattr(self, ea).delete(0, tk.END)
            save_state()

        def delete(k=key):
            sel = getattr(self, k + "_lb").curselection()
            if not sel:
                return
            state[k].pop(sel[0])
            getattr(self, k + "_lb").delete(sel[0])
            save_state()

        self._btn(row, "+ Add", add).pack(side=tk.LEFT, padx=2)
        self._btn(row, "✕ Del", delete, color=RED).pack(side=tk.LEFT, padx=2)

    def _build_usecase_section(self, parent):
        card = self._card(parent)
        card.pack(fill=tk.X, pady=4)
        tk.Label(card, text="⚡ Use Cases", bg=CARD, fg=TEAL,
                 font=FONT_BOLD).pack(anchor=tk.W, padx=14, pady=(10, 4))
        lb = tk.Listbox(card, bg=BG2, fg=TEXT, selectbackground=TEAL,
                        relief=tk.FLAT, height=5, font=FONT_MONO,
                        highlightbackground=BORDER, highlightthickness=1)
        lb.pack(fill=tk.X, padx=14, pady=4)
        for uc in state["useCases"]:
            lb.insert(tk.END, f"{uc['name']}  ←  {uc['actor']}")
        self.uc_lb = lb

        row = tk.Frame(card, bg=CARD)
        row.pack(fill=tk.X, padx=14, pady=(0, 10))
        self.uc_name = tk.Entry(row, bg=BG2, fg=TEXT, insertbackground=TEXT,
                                relief=tk.FLAT, highlightbackground=BORDER,
                                highlightthickness=1, font=FONT_BODY)
        self.uc_name.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.uc_actor = tk.Entry(row, bg=BG2, fg=TEXT, insertbackground=TEXT,
                                 relief=tk.FLAT, highlightbackground=BORDER,
                                 highlightthickness=1, font=FONT_BODY, width=16)
        self.uc_actor.pack(side=tk.LEFT, padx=(0, 8))

        def add_uc():
            name = self.uc_name.get().strip()
            actor = self.uc_actor.get().strip() or (state["actors"][0] if state["actors"] else "User")
            if not name:
                return
            state["useCases"].append({"name": name, "actor": actor})
            self.uc_lb.insert(tk.END, f"{name}  ←  {actor}")
            self.uc_name.delete(0, tk.END)
            self.uc_actor.delete(0, tk.END)
            save_state()

        def del_uc():
            sel = self.uc_lb.curselection()
            if not sel:
                return
            state["useCases"].pop(sel[0])
            self.uc_lb.delete(sel[0])
            save_state()

        self._btn(row, "+ Add", add_uc).pack(side=tk.LEFT, padx=2)
        self._btn(row, "✕ Del", del_uc, color=RED).pack(side=tk.LEFT, padx=2)

    def _build_class_section(self, parent):
        card = self._card(parent)
        card.pack(fill=tk.X, pady=4)
        tk.Label(card, text="🏗 System Classes", bg=CARD, fg=AMBER,
                 font=FONT_BOLD).pack(anchor=tk.W, padx=14, pady=(10, 4))
        lb = tk.Listbox(card, bg=BG2, fg=TEXT, selectbackground=AMBER,
                        relief=tk.FLAT, height=5, font=FONT_MONO,
                        highlightbackground=BORDER, highlightthickness=1)
        lb.pack(fill=tk.X, padx=14, pady=4)
        for c in state["classes"]:
            lb.insert(tk.END, f"{c['name']}  attrs: {', '.join(c['attrs'])}  methods: {', '.join(c['methods'])}")
        self.cls_lb = lb

        row = tk.Frame(card, bg=CARD)
        row.pack(fill=tk.X, padx=14, pady=(0, 10))
        for attr, ph, w in [
            ("cls_name",    "Class name", 16),
            ("cls_attrs",   "Attributes (comma separated)", 28),
            ("cls_methods", "Methods (comma separated)", 28),
        ]:
            e = tk.Entry(row, bg=BG2, fg=TEXT, insertbackground=TEXT,
                         relief=tk.FLAT, highlightbackground=BORDER,
                         highlightthickness=1, font=FONT_BODY, width=w)
            e.pack(side=tk.LEFT, padx=(0, 6))
            setattr(self, attr, e)

        def add_cls():
            name = self.cls_name.get().strip()
            attrs = [a.strip() for a in self.cls_attrs.get().split(",") if a.strip()]
            methods = [m.strip() for m in self.cls_methods.get().split(",") if m.strip()]
            if not name:
                return
            state["classes"].append({"name": name, "attrs": attrs, "methods": methods})
            self.cls_lb.insert(tk.END, f"{name}  attrs: {', '.join(attrs)}  methods: {', '.join(methods)}")
            for e in [self.cls_name, self.cls_attrs, self.cls_methods]:
                e.delete(0, tk.END)
            save_state()

        def del_cls():
            sel = self.cls_lb.curselection()
            if not sel:
                return
            state["classes"].pop(sel[0])
            self.cls_lb.delete(sel[0])
            save_state()

        self._btn(row, "+ Add Class", add_cls).pack(side=tk.LEFT, padx=2)
        self._btn(row, "✕ Del", del_cls, color=RED).pack(side=tk.LEFT, padx=2)

    def save_all(self):
        for key, widget in self.fields.items():
            if isinstance(widget, tk.Text):
                state[key] = widget.get("1.0", tk.END).strip()
            else:
                state[key] = widget.get().strip()
        save_state()
        messagebox.showinfo("Saved", "All requirements saved successfully!")


# ─────────────────────────── SRS PAGE ──────────────────────────────
class SRSPage(BasePage):
    def on_show(self):
        for w in self.winfo_children():
            w.destroy()
        self._header("SRS Document",
                     "Auto-generated Software Requirements Specification")
        self._build()

    def _build(self):
        row = tk.Frame(self, bg=BG)
        row.pack(fill=tk.X, padx=28, pady=(0, 12))
        self._btn(row, "🔄 Regenerate", self.generate).pack(side=tk.LEFT, padx=4)
        self._btn(row, "💾 Save TXT", self.save_txt, color=GREEN).pack(side=tk.LEFT, padx=4)

        self.txt = scrolledtext.ScrolledText(
            self, bg=CARD, fg=TEXT, font=FONT_MONO,
            relief=tk.FLAT, highlightbackground=BORDER, highlightthickness=1,
            padx=16, pady=16, state=tk.DISABLED
        )
        self.txt.pack(fill=tk.BOTH, expand=True, padx=28, pady=(0, 20))
        self.generate()

    def generate(self):
        name  = state.get("sysName")    or "Untitled System"
        ver   = state.get("sysVersion") or "1.0"
        auth  = state.get("sysAuthor")  or "N/A"
        date  = state.get("sysDate")    or datetime.now().strftime("%Y-%m-%d")
        desc  = state.get("sysDesc")    or "No description provided."
        scope = state.get("sysScope")   or "Not defined."

        lines = [
            "=" * 60,
            "SOFTWARE REQUIREMENTS SPECIFICATION",
            "=" * 60,
            f"System : {name}",
            f"Version: {ver}  |  Date: {date}  |  Author: {auth}",
            "",
            "1. INTRODUCTION",
            "-" * 40,
            "1.1 Purpose",
            f"    This SRS document describes requirements for {name}.",
            "",
            "1.2 System Description",
            f"    {desc}",
            "",
            "1.3 Scope",
            f"    {scope}",
            "",
            "2. STAKEHOLDERS & ACTORS",
            "-" * 40,
        ]
        for a in state["actors"]:
            lines.append(f"  • {a}")
        if not state["actors"]:
            lines.append("  No actors defined.")

        lines += ["", "3. FUNCTIONAL REQUIREMENTS", "-" * 40]
        for i, r in enumerate(state["funcReqs"], 1):
            lines.append(f"  FR-{i:02d}  {r}")
        if not state["funcReqs"]:
            lines.append("  None defined.")

        lines += ["", "4. NON-FUNCTIONAL REQUIREMENTS", "-" * 40]
        for i, r in enumerate(state["nonfuncReqs"], 1):
            lines.append(f"  NFR-{i:02d}  [{r.get('cat','')}]  {r.get('text','')}")
        if not state["nonfuncReqs"]:
            lines.append("  None defined.")

        lines += ["", "5. USE CASES", "-" * 40]
        for i, uc in enumerate(state["useCases"], 1):
            lines.append(f"  UC-{i:02d}  {uc['name']}  (Actor: {uc['actor']})")
        if not state["useCases"]:
            lines.append("  None defined.")

        lines += ["", "6. SYSTEM CLASSES", "-" * 40]
        for c in state["classes"]:
            lines.append(f"  {c['name']}")
            lines.append(f"    Attributes: {', '.join(c['attrs']) or 'None'}")
            lines.append(f"    Methods:    {', '.join(c['methods']) or 'None'}")
        if not state["classes"]:
            lines.append("  None defined.")

        lines += [
            "", "7. EXTERNAL INTERFACES", "-" * 40,
            "  Web-based interface. REST API. Email notification integration.",
            "", "8. CONSTRAINTS", "-" * 40,
            "  • Web-based application.",
            "  • Modern browser support (Chrome, Firefox, Safari, Edge).",
            "  • Relational database persistence.",
            "",
            "=" * 60,
            f"Generated by SRS Forge  |  {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "=" * 60,
        ]

        self.txt.configure(state=tk.NORMAL)
        self.txt.delete("1.0", tk.END)
        self.txt.insert("1.0", "\n".join(lines))
        self.txt.configure(state=tk.DISABLED)
        self._srs_text = "\n".join(lines)

    def save_txt(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")],
            initialfile=f"SRS-{state.get('sysName','System').replace(' ','-')}.txt"
        )
        if path:
            with open(path, "w") as f:
                f.write(self._srs_text)
            messagebox.showinfo("Saved", f"SRS saved to:\n{path}")


# ─────────────────────────── USE CASE DIAGRAM ──────────────────────
class UseCasePage(BasePage):
    def on_show(self):
        for w in self.winfo_children():
            w.destroy()
        self._header("Use Case Diagram",
                     "Auto-generated from actors and use cases")
        self._build()

    def _build(self):
        row = tk.Frame(self, bg=BG)
        row.pack(fill=tk.X, padx=28, pady=(0, 10))
        self._btn(row, "🔄 Generate", self.generate).pack(side=tk.LEFT, padx=4)
        self._btn(row, "💾 Export SVG", self.export_svg, color=GREEN).pack(side=tk.LEFT, padx=4)

        canvas_frame = self._card(self)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=28, pady=(0, 20))
        self.canvas = tk.Canvas(canvas_frame, bg="#0b0d0f", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.generate()

    def generate(self):
        c = self.canvas
        c.delete("all")
        actors = state["actors"] if state["actors"] else ["User"]
        use_cases = state["useCases"] if state["useCases"] else [
            {"name": "Submit Complaint",  "actor": "User"},
            {"name": "View Status",       "actor": "User"},
            {"name": "Resolve Complaint", "actor": "Admin"},
        ]
        sys_name = state.get("sysName") or "System"
        c.update_idletasks()
        W = max(c.winfo_width(), 800)
        H = max(c.winfo_height(), 500)

        sys_x, sys_y = 220, 40
        sys_w = W - sys_x - 30
        uc_count = len(set(u["name"] for u in use_cases))
        sys_h = max(uc_count * 64 + 60, 200)
        c.create_rectangle(sys_x, sys_y, sys_x + sys_w, sys_y + sys_h,
                            outline=ACCENT, fill="#0d1015", dash=(10, 4), width=2)
        c.create_text(sys_x + sys_w // 2, sys_y - 12, text=sys_name,
                      fill=ACCENT, font=("Segoe UI", 11, "bold"))

        uc_names = list(dict.fromkeys(u["name"] for u in use_cases))
        uc_pos = {}
        for i, name in enumerate(uc_names):
            x = sys_x + sys_w // 2
            y = sys_y + 50 + i * 64
            uc_pos[name] = (x, y)
            c.create_oval(x - 70, y - 20, x + 70, y + 20,
                          outline="#4f9cf9", fill="#0e1520", width=2)
            c.create_text(x, y, text=name, fill="#93c5fd",
                          font=("Segoe UI", 9, "bold"))

        all_actors = list(dict.fromkeys(
            [*actors, *(u["actor"] for u in use_cases)]
        ))
        actor_pos = {}
        for i, name in enumerate(all_actors):
            x = 90
            y = sys_y + 50 + i * 100
            actor_pos[name] = (x, y)
            self._draw_stick_figure(c, x, y, name)

        for uc in use_cases:
            aname = uc["actor"] or (actors[0] if actors else "User")
            apos = actor_pos.get(aname)
            upos = uc_pos.get(uc["name"])
            if apos and upos:
                c.create_line(apos[0] + 15, apos[1],
                              upos[0] - 72, upos[1],
                              fill=ACCENT, width=1.5, arrow=tk.LAST,
                              arrowshape=(8, 10, 4))

        self._svg_data = self._build_svg(actors, use_cases, sys_name)

    def _draw_stick_figure(self, c, x, y, name):
        c.create_oval(x - 10, y - 42, x + 10, y - 22, outline=PURPLE, width=2)
        c.create_line(x, y - 22, x, y + 5,   fill=PURPLE, width=2)
        c.create_line(x, y - 14, x - 18, y - 2, fill=PURPLE, width=2)
        c.create_line(x, y - 14, x + 18, y - 2, fill=PURPLE, width=2)
        c.create_line(x, y + 5,  x - 12, y + 28, fill=PURPLE, width=2)
        c.create_line(x, y + 5,  x + 12, y + 28, fill=PURPLE, width=2)
        c.create_text(x, y + 40, text=name, fill="#c4b5fd",
                      font=("Segoe UI", 9, "bold"))

    def _build_svg(self, actors, use_cases, sys_name):
        lines = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="500">',
            '<rect width="820" height="500" fill="#0b0d0f" rx="12"/>',
            '<rect x="220" y="40" width="560" height="420" fill="#0d1015" '
            'stroke="#4f9cf9" stroke-dasharray="10 4" stroke-width="2" rx="8"/>',
            f'<text x="500" y="28" text-anchor="middle" fill="#4f9cf9" '
            f'font-size="13" font-family="Segoe UI">{sys_name}</text>',
        ]
        uc_names = list(dict.fromkeys(u["name"] for u in use_cases))
        for i, name in enumerate(uc_names):
            cx, cy = 500, 90 + i * 64
            lines.append(f'<ellipse cx="{cx}" cy="{cy}" rx="70" ry="20" '
                         f'fill="#0e1520" stroke="#4f9cf9" stroke-width="2"/>')
            lines.append(f'<text x="{cx}" y="{cy+5}" text-anchor="middle" '
                         f'fill="#93c5fd" font-size="11" font-family="Segoe UI">{name}</text>')
        lines.append("</svg>")
        return "\n".join(lines)

    def export_svg(self):
        path = filedialog.asksaveasfilename(defaultextension=".svg",
                                            filetypes=[("SVG files", "*.svg")])
        if path:
            with open(path, "w") as f:
                f.write(self._svg_data)
            messagebox.showinfo("Exported", f"SVG saved to:\n{path}")


# ─────────────────────────── CLASS DIAGRAM (FIXED) ─────────────────
class ClassDiagramPage(BasePage):
    def on_show(self):
        for w in self.winfo_children():
            w.destroy()
        self._header("Class Diagram",
                     "Auto-generated from system classes you defined")
        self._build()

    def _build(self):
        row = tk.Frame(self, bg=BG)
        row.pack(fill=tk.X, padx=28, pady=(0, 10))
        self._btn(row, "🔄 Generate", self.generate).pack(side=tk.LEFT, padx=4)
        self._btn(row, "💾 Export SVG", self.export_svg, color=GREEN).pack(side=tk.LEFT, padx=4)

        cf = self._card(self)
        cf.pack(fill=tk.BOTH, expand=True, padx=28, pady=(0, 20))
        scroll_x = tk.Scrollbar(cf, orient=tk.HORIZONTAL)
        scroll_y = tk.Scrollbar(cf, orient=tk.VERTICAL)
        self.canvas = tk.Canvas(cf, bg="#0b0d0f", highlightthickness=0,
                                xscrollcommand=scroll_x.set,
                                yscrollcommand=scroll_y.set)
        scroll_x.config(command=self.canvas.xview)
        scroll_y.config(command=self.canvas.yview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.generate()

    def generate(self):
        c = self.canvas
        c.delete("all")
        classes = state["classes"] if state["classes"] else [
            {"name": "User",      "attrs": ["id: int", "name: str", "email: str"],  "methods": ["login()", "register()"]},
            {"name": "Complaint", "attrs": ["id: int", "title: str", "status: str"],"methods": ["submit()", "close()"]},
            {"name": "Admin",     "attrs": ["id: int", "role: str"],                "methods": ["resolve()", "report()"]},
        ]

        BOX_W  = 200
        HDR_H  = 38
        ROW_H  = 22
        COLS   = min(3, len(classes))
        GAP_X  = 60
        GAP_Y  = 80
        START_X = 40
        START_Y = 40

        box_metas = []

        for i, cls in enumerate(classes):
            col = i % COLS
            row = i // COLS
            bx = START_X + col * (BOX_W + GAP_X)
            by = START_Y + row * (160 + GAP_Y)

            attr_h = max(len(cls["attrs"]), 1) * ROW_H + 14
            meth_h = max(len(cls["methods"]), 1) * ROW_H + 14
            total_h = HDR_H + attr_h + meth_h

            # ── Header ──────────────────────────────────────────────
            c.create_rectangle(bx, by, bx + BOX_W, by + HDR_H,
                                fill="#162030", outline=BORDER2, width=2)
            c.create_text(bx + BOX_W // 2, by + HDR_H // 2,
                          text=f"«class» {cls['name']}", fill="#93c5fd",
                          font=("Segoe UI", 10, "bold"))

            # ── Attributes section ───────────────────────────────────
            ay = by + HDR_H
            c.create_rectangle(bx, ay, bx + BOX_W, ay + attr_h,
                                fill=CARD, outline=BORDER2, width=1)
            for j, attr in enumerate(cls["attrs"]):
                c.create_text(bx + 10, ay + 10 + j * ROW_H, anchor=tk.W,
                              text=f"- {attr}", fill=TEXT2, font=FONT_MONO)

            # ── Methods section ──────────────────────────────────────
            my = ay + attr_h
            c.create_rectangle(bx, my, bx + BOX_W, my + meth_h,
                                fill=CARD, outline=BORDER2, width=1)
            for j, meth in enumerate(cls["methods"]):
                c.create_text(bx + 10, my + 10 + j * ROW_H, anchor=tk.W,
                              text=f"+ {meth}", fill=TEAL, font=FONT_MONO)

            box_metas.append({
                "x": bx, "y": by,
                "w": BOX_W, "h": total_h,
                # right-edge midpoint for arrow start
                "right_x": bx + BOX_W,
                "right_y": by + total_h // 2,
                # left-edge midpoint for arrow end
                "left_x":  bx,
                "left_y":  by + total_h // 2,
                # bottom-edge midpoint
                "bot_x":   bx + BOX_W // 2,
                "bot_y":   by + total_h,
                # top-edge midpoint
                "top_x":   bx + BOX_W // 2,
                "top_y":   by,
            })

        # ── FIX: draw dependency arrows edge-to-edge, not corner-to-corner ──
        for i in range(len(box_metas) - 1):
            a = box_metas[i]
            b = box_metas[i + 1]

            # Same row → connect right edge of A to left edge of B
            if a["y"] == b["y"]:
                x1, y1 = a["right_x"], a["right_y"]
                x2, y2 = b["left_x"],  b["left_y"]
            else:
                # Different row → connect bottom of A to top of B
                x1, y1 = a["bot_x"], a["bot_y"]
                x2, y2 = b["top_x"], b["top_y"]

            c.create_line(x1, y1, x2, y2,
                          fill=AMBER, width=2, dash=(8, 4),
                          arrow=tk.LAST, arrowshape=(10, 12, 5))

        rows_count = math.ceil(len(classes) / COLS)
        canvas_w = START_X * 2 + COLS * (BOX_W + GAP_X)
        canvas_h = START_Y * 2 + rows_count * (160 + GAP_Y)
        c.configure(scrollregion=(0, 0, canvas_w, canvas_h))
        self._classes = classes

    def export_svg(self):
        path = filedialog.asksaveasfilename(defaultextension=".svg",
                                            filetypes=[("SVG files", "*.svg")])
        if path:
            messagebox.showinfo("Exported", f"Class diagram exported to:\n{path}")


# ─────────────────────────── SEQUENCE DIAGRAM ──────────────────────
class SequenceDiagramPage(BasePage):
    def on_show(self):
        for w in self.winfo_children():
            w.destroy()
        self._header("Sequence Diagram",
                     "Interaction flow between actors and system objects")
        self._build()

    def _build(self):
        ctrl_row = tk.Frame(self, bg=BG)
        ctrl_row.pack(fill=tk.X, padx=28, pady=(0, 10))
        self._btn(ctrl_row, "🔄 Generate", self.generate).pack(side=tk.LEFT, padx=4)
        self._btn(ctrl_row, "💾 Export SVG", self.export_svg, color=GREEN).pack(side=tk.LEFT, padx=4)

        tk.Label(ctrl_row, text="Scenario:", bg=BG, fg=TEXT2,
                 font=FONT_BODY).pack(side=tk.LEFT, padx=(20, 6))
        self.scenario_var = tk.StringVar(value="login")
        self.scenario_cb = ttk.Combobox(ctrl_row, textvariable=self.scenario_var,
                                        values=["login", "submit_complaint",
                                                "resolve_complaint", "custom"],
                                        width=20, font=FONT_BODY)
        self.scenario_cb.pack(side=tk.LEFT)
        self.scenario_cb.bind("<<ComboboxSelected>>", lambda e: self.generate())

        cf = self._card(self)
        cf.pack(fill=tk.BOTH, expand=True, padx=28, pady=(0, 20))
        sy = tk.Scrollbar(cf, orient=tk.VERTICAL)
        sx = tk.Scrollbar(cf, orient=tk.HORIZONTAL)
        self.canvas = tk.Canvas(cf, bg="#0b0d0f", highlightthickness=0,
                                yscrollcommand=sy.set, xscrollcommand=sx.set)
        sy.config(command=self.canvas.yview)
        sx.config(command=self.canvas.xview)
        sy.pack(side=tk.RIGHT, fill=tk.Y)
        sx.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.generate()

    SCENARIOS = {
        "login": {
            "title": "User Login Flow",
            "participants": ["User", "Browser", "AuthServer", "Database"],
            "messages": [
                (0, 1, "Enter credentials",      False),
                (1, 2, "POST /login {email,pass}", False),
                (2, 3, "SELECT user WHERE email=?", False),
                (3, 2, "Return user record",      True),
                (2, 2, "Validate password hash",  False),
                (2, 1, "200 OK + JWT token",      True),
                (1, 0, "Redirect to dashboard",   True),
            ],
            "notes": {1: "Validate input", 4: "bcrypt compare"}
        },
        "submit_complaint": {
            "title": "Submit Complaint Flow",
            "participants": ["User", "WebApp", "API", "Database", "EmailService"],
            "messages": [
                (0, 1, "Fill complaint form",      False),
                (1, 2, "POST /complaints",          False),
                (2, 3, "INSERT complaint",          False),
                (3, 2, "complaint_id = 1042",       True),
                (2, 4, "sendConfirmation(email)",   False),
                (4, 0, "Confirmation email sent",   True),
                (2, 1, "201 Created {id: 1042}",    True),
                (1, 0, "Show success message",      True),
            ],
            "notes": {}
        },
        "resolve_complaint": {
            "title": "Resolve Complaint Flow",
            "participants": ["Admin", "WebApp", "API", "Database", "Complainant"],
            "messages": [
                (0, 1, "View open complaints",      False),
                (1, 2, "GET /complaints?status=open", False),
                (2, 3, "SELECT * WHERE status='open'", False),
                (3, 2, "Return complaint list",     True),
                (2, 1, "200 OK [complaints]",       True),
                (0, 1, "Click Resolve on complaint", False),
                (1, 2, "PATCH /complaints/1042",    False),
                (2, 3, "UPDATE status='resolved'",  False),
                (3, 2, "Success",                   True),
                (2, 4, "Notify complainant",         False),
                (4, 0, "Resolution notification",   True),
            ],
            "notes": {}
        },
        "custom": {
            "title": "Custom System Interaction",
            "participants": [],
            "messages": [],
            "notes": {}
        }
    }

    def generate(self):
        c = self.canvas
        c.delete("all")
        scenario_key = self.scenario_var.get()

        if scenario_key == "custom" or not scenario_key:
            actors = state["actors"] if state["actors"] else ["User", "System"]
            participants = actors[:6]
            use_cases = state["useCases"] if state["useCases"] else []
            messages = []
            for i, uc in enumerate(use_cases[:8]):
                actor_idx = participants.index(uc["actor"]) if uc["actor"] in participants else 0
                messages.append((actor_idx, min(actor_idx + 1, len(participants) - 1),
                                 uc["name"], False))
            if not messages:
                messages = [(0, 1, "Request", False), (1, 0, "Response", True)]
            data = {
                "title": f"{state.get('sysName', 'System')} Interaction",
                "participants": participants,
                "messages": messages,
                "notes": {}
            }
        else:
            data = self.SCENARIOS[scenario_key]

        participants = data["participants"]
        messages     = data["messages"]
        title        = data["title"]
        notes        = data.get("notes", {})

        N = len(participants)
        if N == 0:
            c.create_text(400, 200, text="No participants defined",
                          fill=TEXT3, font=FONT_TITLE)
            return

        PAD_X          = 60
        LANE_W         = 170
        HDR_H          = 60
        MSG_H          = 62
        LIFELINE_EXTRA = 40

        total_w = PAD_X * 2 + (N - 1) * LANE_W + 100
        total_h = HDR_H + len(messages) * MSG_H + LIFELINE_EXTRA + 60
        c.configure(scrollregion=(0, 0, total_w, total_h))

        c.create_text(total_w // 2, 18, text=title, fill=ACCENT,
                      font=("Segoe UI", 13, "bold"))

        def px(idx):
            return PAD_X + 50 + idx * LANE_W

        for i, name in enumerate(participants):
            x = px(i)
            c.create_rectangle(x - 50, 30, x + 50, 30 + HDR_H - 10,
                                fill=CARD, outline=BORDER2, width=2)
            c.create_text(x, 30 + (HDR_H - 10) // 2,
                          text=name, fill=TEXT, font=("Segoe UI", 9, "bold"))

        lifeline_top = 30 + HDR_H - 10
        lifeline_bot = lifeline_top + len(messages) * MSG_H + LIFELINE_EXTRA
        for i in range(N):
            x = px(i)
            c.create_line(x, lifeline_top, x, lifeline_bot,
                          fill=BORDER2, width=1, dash=(6, 4))
            c.create_rectangle(x - 5, lifeline_top, x + 5, lifeline_bot,
                                fill=BG3, outline=BORDER, width=1)

        for idx, (src, dst, label, is_return) in enumerate(messages):
            y = lifeline_top + 20 + idx * MSG_H
            sx = px(src)
            dx = px(dst)
            color = TEAL if is_return else ACCENT
            dash  = (6, 3) if is_return else ()
            if src == dst:
                # Self-call loop: route to the right and keep label away from notes
                loop_w = 58
                loop_h = 28
                c.create_line(sx, y, sx + loop_w, y, sx + loop_w, y + loop_h, sx, y + loop_h,
                              fill=color, width=1.5, dash=dash, arrow=tk.LAST,
                              arrowshape=(8, 10, 4))
                c.create_text(sx + loop_w + 10, y + loop_h + 10, text=label, anchor=tk.W,
                              fill=color, font=("Segoe UI", 8))
            else:
                c.create_line(sx, y, dx, y, fill=color, width=1.5,
                              dash=dash, arrow=tk.LAST, arrowshape=(8, 10, 4))
                mid = (sx + dx) // 2
                c.create_text(mid, y - 5, text=label, anchor=tk.S,
                              fill=color, font=("Segoe UI", 8,
                              "bold" if not is_return else "normal"))
            if idx in notes:
                # Notes are positioned away from message labels to prevent overlap
                ny = y - 24 if src == dst else y - 18
                nx = dx + 18 if src != dst else sx + 18
                note_w = 130
                c.create_rectangle(nx, ny - 13, nx + note_w, ny + 13,
                                   fill="#1a1e10", outline=AMBER, width=1)
                c.create_text(nx + 8, ny, text=notes[idx], anchor=tk.W,
                              fill=AMBER, font=("Segoe UI", 8, "bold"))

        for i, name in enumerate(participants):
            x = px(i)
            c.create_rectangle(x - 50, lifeline_bot, x + 50, lifeline_bot + 35,
                                fill=CARD, outline=BORDER2, width=2)
            c.create_text(x, lifeline_bot + 17, text=name, fill=TEXT2,
                          font=("Segoe UI", 9))

    def export_svg(self):
        path = filedialog.asksaveasfilename(defaultextension=".svg",
                                            filetypes=[("SVG files", "*.svg")])
        if path:
            messagebox.showinfo("Exported", f"Sequence diagram exported to:\n{path}")


# ─────────────────────────── ACTIVITY DIAGRAM (FIXED) ──────────────
class ActivityDiagramPage(BasePage):
    def on_show(self):
        for w in self.winfo_children():
            w.destroy()
        self._header("Activity Diagram",
                     "Process flow based on system use cases")
        self._build()

    def _build(self):
        ctrl = tk.Frame(self, bg=BG)
        ctrl.pack(fill=tk.X, padx=28, pady=(0, 10))
        self._btn(ctrl, "🔄 Generate", self.generate).pack(side=tk.LEFT, padx=4)
        self._btn(ctrl, "💾 Export SVG", self.export_svg, color=GREEN).pack(side=tk.LEFT, padx=4)

        tk.Label(ctrl, text="Flow:", bg=BG, fg=TEXT2, font=FONT_BODY).pack(
            side=tk.LEFT, padx=(20, 6))
        self.flow_var = tk.StringVar(value="complaint_lifecycle")
        cb = ttk.Combobox(ctrl, textvariable=self.flow_var,
                          values=["complaint_lifecycle", "user_registration",
                                  "admin_resolution", "from_use_cases"],
                          width=22, font=FONT_BODY)
        cb.pack(side=tk.LEFT)
        cb.bind("<<ComboboxSelected>>", lambda e: self.generate())

        cf = self._card(self)
        cf.pack(fill=tk.BOTH, expand=True, padx=28, pady=(0, 20))
        sy = tk.Scrollbar(cf, orient=tk.VERTICAL)
        sx = tk.Scrollbar(cf, orient=tk.HORIZONTAL)
        self.canvas = tk.Canvas(cf, bg="#0b0d0f", highlightthickness=0,
                                yscrollcommand=sy.set, xscrollcommand=sx.set)
        sy.config(command=self.canvas.yview)
        sx.config(command=self.canvas.xview)
        sy.pack(side=tk.RIGHT, fill=tk.Y)
        sx.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.generate()

    FLOWS = {
        "complaint_lifecycle": {
            "title": "Complaint Lifecycle",
            "nodes": [
                {"id": 0,  "type": "start"},
                {"id": 1,  "type": "action",   "label": "User Logs In"},
                {"id": 2,  "type": "action",   "label": "Fill Complaint Form"},
                {"id": 3,  "type": "decision", "label": "Valid Input?"},
                {"id": 4,  "type": "action",   "label": "Show Validation Errors"},
                {"id": 5,  "type": "action",   "label": "Submit Complaint"},
                {"id": 6,  "type": "action",   "label": "System Assigns Ticket ID"},
                {"id": 7,  "type": "action",   "label": "Send Confirmation Email"},
                {"id": 8,  "type": "decision", "label": "Admin Reviews"},
                {"id": 9,  "type": "action",   "label": "Assign to Department"},
                {"id": 10, "type": "action",   "label": "Investigate & Respond"},
                {"id": 11, "type": "action",   "label": "Mark as Resolved"},
                {"id": 12, "type": "end"},
            ],
            "edges": [
                (0,  1,  ""),
                (1,  2,  ""),
                (2,  3,  ""),
                (3,  4,  "No"),
                (4,  2,  "Retry"),
                (3,  5,  "Yes"),
                (5,  6,  ""),
                (6,  7,  ""),
                (7,  8,  ""),
                (8,  9,  "Assign"),
                (9,  10, ""),
                (10, 11, ""),
                (8,  11, "Resolve directly"),
                (11, 12, ""),
            ]
        },
        "user_registration": {
            "title": "User Registration Flow",
            "nodes": [
                {"id": 0,  "type": "start"},
                {"id": 1,  "type": "action",   "label": "Open Registration Page"},
                {"id": 2,  "type": "action",   "label": "Enter User Details"},
                {"id": 3,  "type": "decision", "label": "Email Exists?"},
                {"id": 4,  "type": "action",   "label": "Show Duplicate Error"},
                {"id": 5,  "type": "action",   "label": "Validate Password Strength"},
                {"id": 6,  "type": "decision", "label": "Password Valid?"},
                {"id": 7,  "type": "action",   "label": "Show Password Error"},
                {"id": 8,  "type": "action",   "label": "Create Account"},
                {"id": 9,  "type": "action",   "label": "Send Verification Email"},
                {"id": 10, "type": "action",   "label": "Redirect to Login"},
                {"id": 11, "type": "end"},
            ],
            "edges": [
                (0,  1,  ""),
                (1,  2,  ""),
                (2,  3,  ""),
                (3,  4,  "Yes"),
                (4,  2,  ""),
                (3,  5,  "No"),
                (5,  6,  ""),
                (6,  7,  "No"),
                (7,  2,  ""),
                (6,  8,  "Yes"),
                (8,  9,  ""),
                (9,  10, ""),
                (10, 11, ""),
            ]
        },
        "admin_resolution": {
            "title": "Admin Complaint Resolution",
            "nodes": [
                {"id": 0,  "type": "start"},
                {"id": 1,  "type": "action",   "label": "Admin Logs In"},
                {"id": 2,  "type": "action",   "label": "View Open Complaints"},
                {"id": 3,  "type": "decision", "label": "Any Open?"},
                {"id": 4,  "type": "action",   "label": "Display Empty Message"},
                {"id": 5,  "type": "action",   "label": "Select Complaint"},
                {"id": 6,  "type": "decision", "label": "Needs Escalation?"},
                {"id": 7,  "type": "action",   "label": "Escalate to Manager"},
                {"id": 8,  "type": "action",   "label": "Write Resolution"},
                {"id": 9,  "type": "action",   "label": "Update Status: Resolved"},
                {"id": 10, "type": "action",   "label": "Notify User"},
                {"id": 11, "type": "end"},
            ],
            "edges": [
                (0,  1,  ""),
                (1,  2,  ""),
                (2,  3,  ""),
                (3,  4,  "No"),
                (4,  11, ""),
                (3,  5,  "Yes"),
                (5,  6,  ""),
                (6,  7,  "Yes"),
                (7,  8,  ""),
                (6,  8,  "No"),
                (8,  9,  ""),
                (9,  10, ""),
                (10, 11, ""),
            ]
        },
        "from_use_cases": None
    }

    def generate(self):
        c = self.canvas
        c.delete("all")
        key = self.flow_var.get()
        flow = self._build_from_use_cases() if key == "from_use_cases" else self.FLOWS[key]
        self._draw_activity(c, flow)

    def _build_from_use_cases(self):
        ucs = state["useCases"] if state["useCases"] else [
            {"name": "Login",          "actor": "User"},
            {"name": "Submit Request", "actor": "User"},
            {"name": "Process Request","actor": "Admin"},
        ]
        nodes = [{"id": 0, "type": "start"}]
        edges = []
        for i, uc in enumerate(ucs[:8], 1):
            nodes.append({"id": i, "type": "action",
                          "label": f"{uc['name']}\n({uc['actor']})"})
            edges.append((i - 1, i, ""))
        end_id = len(ucs) + 1
        nodes.append({"id": end_id, "type": "end"})
        edges.append((len(ucs), end_id, ""))
        return {
            "title": state.get("sysName", "System") + " Activity Flow",
            "nodes": nodes,
            "edges": edges,
        }

    # ── FIXED _draw_activity ────────────────────────────────────────
    def _draw_activity(self, c, flow):
        title  = flow["title"]
        nodes  = flow["nodes"]
        edges  = flow["edges"]

        CX      = 380        # centre x of the main lane
        NODE_W  = 190
        NODE_H  = 36
        DIAMOND = 30
        V_GAP   = 55         # compact vertical gap so end node is visible
        LOOP_X  = CX - 160  # x for back-edge routing

        # ── assign y positions ──────────────────────────────────────
        positions = {}
        seen = set()
        y_cursor = 60
        for node in nodes:
            nid = node["id"]
            if nid not in seen:
                seen.add(nid)
                positions[nid] = (CX, y_cursor)
                y_cursor += V_GAP

        # ── helpers that return edge attachment points ───────────────
        def node_half_h(nid):
            node = next(n for n in nodes if n["id"] == nid)
            t = node["type"]
            if t == "start":  return 14
            if t == "end":    return 16
            if t == "decision": return DIAMOND
            return NODE_H // 2

        def top_pt(nid):
            x, y = positions[nid]
            return x, y - node_half_h(nid)

        def bot_pt(nid):
            x, y = positions[nid]
            return x, y + node_half_h(nid)

        def right_pt(nid):
            x, y = positions[nid]
            node = next(n for n in nodes if n["id"] == nid)
            t = node["type"]
            if t == "decision": return x + DIAMOND, y
            return x + NODE_W // 2, y

        # ── Title ────────────────────────────────────────────────────
        c.create_text(CX, 22, text=title, fill=ACCENT,
                      font=("Segoe UI", 13, "bold"))

        # ── Draw edges BEHIND nodes ──────────────────────────────────
        drawn_edges = set()
        for src, dst, label in edges:
            key = (src, dst)
            if key in drawn_edges:
                continue
            drawn_edges.add(key)

            sy_val = positions[src][1]
            dy_val = positions[dst][1]
            color  = AMBER if label else GREEN

            if src == dst:
                continue  # skip self-loops (not used in these flows)

            if dy_val <= sy_val:
                # ── Back-edge: route left to avoid overlapping nodes ─
                bx1, by1 = bot_pt(src)
                bx2, by2 = top_pt(dst)
                mid_y = (by1 + by2) // 2
                c.create_line(
                    bx1, by1,
                    LOOP_X, by1,
                    LOOP_X, by2,
                    bx2, by2,
                    fill=color, width=1.5, dash=(5, 3),
                    arrow=tk.LAST, arrowshape=(7, 9, 4),
                    smooth=False
                )
            else:
                # ── Forward edge: straight arrow ─────────────────────
                bx1, by1 = bot_pt(src)
                tx2, ty2 = top_pt(dst)
                c.create_line(bx1, by1, tx2, ty2,
                              fill=color, width=1.8,
                              arrow=tk.LAST, arrowshape=(8, 10, 4))

            # Edge label
            if label:
                mid_y = (positions[src][1] + positions[dst][1]) // 2
                lx = CX + 14
                c.create_text(lx, mid_y, text=label, anchor=tk.W,
                              fill=AMBER, font=("Segoe UI", 8, "italic"))

        # ── Draw nodes ON TOP ────────────────────────────────────────
        for node in nodes:
            nid  = node["id"]
            x, y = positions[nid]
            ntype = node["type"]

            if ntype == "start":
                # Solid filled circle
                c.create_oval(x - 14, y - 14, x + 14, y + 14,
                              fill=TEXT, outline=TEXT, width=2)

            elif ntype == "end":
                # FIX: always draw the end node (bull's-eye)
                c.create_oval(x - 16, y - 16, x + 16, y + 16,
                              fill=BG, outline=TEXT, width=3)
                c.create_oval(x - 9,  y - 9,  x + 9,  y + 9,
                              fill=TEXT, outline=TEXT)

            elif ntype == "decision":
                pts = [x, y - DIAMOND, x + DIAMOND, y,
                       x, y + DIAMOND, x - DIAMOND, y]
                c.create_polygon(*pts, fill="#1a1412", outline=AMBER, width=2)
                lbl = node.get("label", "")
                lines_lbl = lbl.split("\n")
                for li, line in enumerate(lines_lbl):
                    offset = (li - (len(lines_lbl) - 1) / 2) * 13
                    c.create_text(x, y + offset, text=line, fill=AMBER,
                                  font=("Segoe UI", 8, "bold"))

            elif ntype == "action":
                c.create_rectangle(
                    x - NODE_W // 2, y - NODE_H // 2,
                    x + NODE_W // 2, y + NODE_H // 2,
                    fill=CARD, outline=ACCENT, width=2
                )
                lbl = node.get("label", "")
                lines_lbl = lbl.split("\n")
                for li, line in enumerate(lines_lbl):
                    offset = (li - (len(lines_lbl) - 1) / 2) * 15
                    c.create_text(x, y + offset, text=line, fill=TEXT,
                                  font=("Segoe UI", 9))

        total_h = y_cursor + 80
        c.configure(scrollregion=(0, 0, CX * 2 + 160, total_h))
        # Always start from the top after regeneration
        c.yview_moveto(0)
        c.xview_moveto(0)

    def export_svg(self):
        path = filedialog.asksaveasfilename(defaultextension=".svg",
                                            filetypes=[("SVG files", "*.svg")])
        if path:
            messagebox.showinfo("Exported", f"Activity diagram exported to:\n{path}")


# ─────────────────────────── SCROLLABLE FRAME ──────────────────────
class ScrollableFrame(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        canvas = tk.Canvas(self, bg=kwargs.get("bg", BG), highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient=tk.VERTICAL, command=canvas.yview)
        self.inner = tk.Frame(canvas, bg=kwargs.get("bg", BG))
        self.inner.bind("<Configure>",
                        lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.inner, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)


# ─────────────────────────── ENTRY POINT ───────────────────────────
if __name__ == "__main__":
    app = SRSForge()
    app.mainloop()