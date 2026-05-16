import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

# ─────────────────────────────────────────────
#  Stub imports – replace with your real ones
# ─────────────────────────────────────────────
try:
    from app.services.supabase_client import supabase
    from app.controllers.auth_controller import get_email, get_user_role
except ImportError:
    supabase = None
    def get_email(): return "admin@healthsync.ph"
    def get_user_role(): return "admin"


# ─────────────────────────────────────────────
#  Design tokens  (one place to tweak everything)
# ─────────────────────────────────────────────
# Backgrounds
BG_ROOT     = "#080e18"   # deepest background
BG_SIDEBAR  = "#0c1420"   # sidebar
BG_MAIN     = "#0e1825"   # main content area
BG_CARD     = "#111e2e"   # card surface
BG_CARD_ALT = "#162234"   # alternate row / hover surface
BG_INPUT    = "#0d1a28"   # input fields

# Accents
BLUE        = "#2d7ff9"   # primary
BLUE_DK     = "#1d6fe8"   # hover
BLUE_GLOW   = "#1a4a8a"   # subtle glow ring
TEAL        = "#0ea5a0"   # secondary accent
GREEN       = "#10b981"   # success / add
GREEN_DK    = "#059669"
RED         = "#f44e4e"   # danger
RED_DK      = "#d93f3f"

# Text
TXT_HI      = "#e8f0fe"   # headings
TXT_BODY    = "#a8bbd4"   # body
TXT_MUTED   = "#5a7898"   # placeholders / muted
TXT_DIM     = "#3a5570"   # very dim

# Borders / lines
BORDER_DIM  = "#162032"
BORDER_MED  = "#1d3050"
BORDER_HI   = "#2a4a70"

# Table
TBL_HDR     = "#0a1520"
TBL_ODD     = "#111e2e"
TBL_EVEN    = "#0f1a28"
TBL_SEL     = "#162a45"

# Sidebar geometry
SB_W        = 220

# Fonts  (fallback chain keeps it cross-platform)
F_BRAND  = ("Trebuchet MS", "Helvetica", "Arial")
F_BODY   = ("Segoe UI",     "Helvetica", "Arial")
F_MONO   = ("Consolas",     "Courier New")


# ─────────────────────────────────────────────
#  Controller stubs (replace with real logic)
# ─────────────────────────────────────────────
_DEMO_DATA = [
    {"record_id": 1, "patient_name": "Maria Santos",   "diagnosis": "Hypertension",       "treatment": "Amlodipine 5mg daily",          "record_date": "2025-05-10"},
    {"record_id": 2, "patient_name": "Jose Reyes",     "diagnosis": "Type 2 Diabetes",    "treatment": "Metformin 500mg twice daily",    "record_date": "2025-05-08"},
    {"record_id": 3, "patient_name": "Ana Cruz",       "diagnosis": "Asthma",             "treatment": "Salbutamol inhaler as needed",   "record_date": "2025-05-07"},
    {"record_id": 4, "patient_name": "Pedro Lim",      "diagnosis": "UTI",                "treatment": "Cotrimoxazole 960mg twice daily","record_date": "2025-05-05"},
    {"record_id": 5, "patient_name": "Rosario Dela C.","diagnosis": "Gastroenteritis",    "treatment": "ORS + Zinc supplementation",     "record_date": "2025-05-02"},
]
_NEXT_ID = 6

def get_medical_records():
    if supabase:
        try:
            res = supabase.table("medical_records").select("*").order("record_date", desc=True).execute()
            return True, res.data or []
        except Exception as e:
            return False, str(e)
    return True, list(_DEMO_DATA)

def add_medical_record(patient_name, diagnosis, treatment, record_date):
    global _NEXT_ID
    if supabase:
        try:
            res = supabase.table("medical_records").insert({"patient_name": patient_name, "diagnosis": diagnosis, "treatment": treatment, "record_date": record_date}).execute()
            return True, res.data[0]
        except Exception as e:
            return False, str(e)
    rec = {"record_id": _NEXT_ID, "patient_name": patient_name, "diagnosis": diagnosis, "treatment": treatment, "record_date": record_date}
    _NEXT_ID += 1; _DEMO_DATA.append(rec)
    return True, rec

def update_medical_record(record_id, patient_name, diagnosis, treatment, record_date):
    if supabase:
        try:
            supabase.table("medical_records").update({"patient_name": patient_name, "diagnosis": diagnosis, "treatment": treatment, "record_date": record_date}).eq("record_id", record_id).execute()
            return True, "Updated"
        except Exception as e:
            return False, str(e)
    for r in _DEMO_DATA:
        if r["record_id"] == record_id:
            r.update({"patient_name": patient_name, "diagnosis": diagnosis, "treatment": treatment, "record_date": record_date})
    return True, "Updated"

def delete_medical_record(record_id):
    if supabase:
        try:
            supabase.table("medical_records").delete().eq("record_id", record_id).execute()
            return True, "Deleted"
        except Exception as e:
            return False, str(e)
    global _DEMO_DATA
    _DEMO_DATA = [r for r in _DEMO_DATA if r["record_id"] != record_id]
    return True, "Deleted"


# ─────────────────────────────────────────────
#  Utilities
# ─────────────────────────────────────────────
def _center(win, w, h):
    win.update_idletasks()
    x = (win.winfo_screenwidth()  - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")

def _font(*args):
    """Return a font tuple using the preferred family with fallbacks."""
    families, size, *rest = args[0], args[1], args[2:]
    if isinstance(families, str):
        families = (families,)
    return (families[0], size) + tuple(rest)


# ─────────────────────────────────────────────
#  Reusable widget helpers
# ─────────────────────────────────────────────
class _StyledEntry(tk.Frame):
    """Single-line entry with focus highlight ring."""
    def __init__(self, parent, default="", **kw):
        super().__init__(parent, bg=BG_INPUT,
                         highlightbackground=BORDER_MED,
                         highlightthickness=1)
        self._entry = tk.Entry(self, relief="flat", bd=0,
                               bg=BG_INPUT, fg=TXT_HI,
                               insertbackground=BLUE,
                               font=_font(F_BODY, 10),
                               **kw)
        self._entry.pack(fill="x", padx=10, ipady=9)
        if default:
            self._entry.insert(0, default)
        self._entry.bind("<FocusIn>",  lambda e: self.config(highlightbackground=BLUE, highlightthickness=1))
        self._entry.bind("<FocusOut>", lambda e: self.config(highlightbackground=BORDER_MED, highlightthickness=1))

    def get(self):  return self._entry.get()
    def delete(self, a, b): self._entry.delete(a, b)
    def insert(self, idx, val): self._entry.insert(idx, val)
    def focus_set(self): self._entry.focus_set()


class _StyledText(tk.Frame):
    """Multi-line text widget with focus highlight ring."""
    def __init__(self, parent, height=3, default="", **kw):
        super().__init__(parent, bg=BG_INPUT,
                         highlightbackground=BORDER_MED,
                         highlightthickness=1)
        self._text = tk.Text(self, height=height, relief="flat", bd=0,
                             bg=BG_INPUT, fg=TXT_HI,
                             insertbackground=BLUE,
                             font=_font(F_BODY, 10),
                             wrap="word", **kw)
        self._text.pack(fill="x", padx=10, pady=8)
        if default:
            self._text.insert("1.0", default)
        self._text.bind("<FocusIn>",  lambda e: self.config(highlightbackground=BLUE, highlightthickness=1))
        self._text.bind("<FocusOut>", lambda e: self.config(highlightbackground=BORDER_MED, highlightthickness=1))

    def get(self, a="1.0", b="end"): return self._text.get(a, b)


class _PillLabel(tk.Frame):
    """Rounded badge / pill label."""
    def __init__(self, parent, text, bg, fg, font_size=8):
        super().__init__(parent, bg=bg)
        tk.Label(self, text=text,
                 font=_font(F_BODY, font_size, "bold"),
                 bg=bg, fg=fg,
                 padx=8, pady=2).pack()


# ─────────────────────────────────────────────
#  Main View
# ─────────────────────────────────────────────
class MedicalRecordsView(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent, bg=BG_ROOT)
        self.controller  = controller
        self._all_records = []
        self._row_data    = {}
        self._action_btns = []
        self._build_ui()
        self.load_records()

    # ══════════════════════════════════════════
    #  Layout skeleton
    # ══════════════════════════════════════════
    def _build_ui(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_content()

    # ══════════════════════════════════════════
    #  Sidebar
    # ══════════════════════════════════════════
    def _build_sidebar(self):
        sb = tk.Frame(self, bg=BG_SIDEBAR, width=SB_W)
        sb.grid(row=0, column=0, sticky="ns")
        sb.grid_propagate(False)

        # ── Logo ─────────────────────────────
        logo = tk.Frame(sb, bg=BG_SIDEBAR)
        logo.pack(fill="x", padx=20, pady=(28, 24))

        dot = tk.Frame(logo, bg=BLUE, width=32, height=32)
        dot.pack(side="left")
        dot.pack_propagate(False)
        tk.Label(dot, text="♥", font=_font(F_BRAND, 14, "bold"),
                 bg=BLUE, fg=TXT_HI).place(relx=0.5, rely=0.5, anchor="center")

        name_col = tk.Frame(logo, bg=BG_SIDEBAR)
        name_col.pack(side="left", padx=(10, 0))
        tk.Label(name_col, text="HealthSync",
                 font=_font(F_BRAND, 12, "bold"),
                 bg=BG_SIDEBAR, fg=TXT_HI).pack(anchor="w")
        tk.Label(name_col, text="Barangay Health System",
                 font=_font(F_BODY, 7),
                 bg=BG_SIDEBAR, fg=TXT_MUTED).pack(anchor="w")

        # Divider
        tk.Frame(sb, bg=BORDER_DIM, height=1).pack(fill="x", padx=16, pady=(0, 10))

        # Section label
        tk.Label(sb, text="NAVIGATION",
                 font=_font(F_BODY, 7, "bold"),
                 bg=BG_SIDEBAR, fg=TXT_DIM,
                 anchor="w", padx=20).pack(fill="x", pady=(8, 4))

        nav_items = [
            ("⊞", "Dashboard",       "AdminDashboardView", False),
            ("▣", "Inventory",        "InventoryView",      False),
            ("⚕", "Medical Records",  "MedicalRecordsView", True),
            ("📢","Announcements",    "AnnouncementsView",  False),
            ("📖","First Aid",        "FirstAidView",       False),
            ("📞","Emergency",        "EmergencyView",      False),
        ]
        for icon, label, fname, active in nav_items:
            self._nav_row(sb, icon, label, fname, active)

        # Spacer
        spacer = tk.Frame(sb, bg=BG_SIDEBAR)
        spacer.pack(fill="both", expand=True)

        # User card
        tk.Frame(sb, bg=BORDER_DIM, height=1).pack(fill="x", padx=16)
        user_card = tk.Frame(sb, bg=BG_SIDEBAR)
        user_card.pack(fill="x", padx=16, pady=16)

        avatar = tk.Frame(user_card, bg=BLUE_GLOW, width=34, height=34)
        avatar.pack(side="left")
        avatar.pack_propagate(False)
        initials = (get_email() or "AD")[0:2].upper()
        tk.Label(avatar, text=initials,
                 font=_font(F_BODY, 10, "bold"),
                 bg=BLUE_GLOW, fg=BLUE).place(relx=0.5, rely=0.5, anchor="center")

        info = tk.Frame(user_card, bg=BG_SIDEBAR)
        info.pack(side="left", padx=(10, 0), fill="x", expand=True)
        role = (get_user_role() or "admin").capitalize()
        tk.Label(info, text=role,
                 font=_font(F_BODY, 9, "bold"),
                 bg=BG_SIDEBAR, fg=TXT_BODY, anchor="w").pack(fill="x")
        email_str = (get_email() or "")
        if len(email_str) > 22:
            email_str = email_str[:20] + "…"
        tk.Label(info, text=email_str,
                 font=_font(F_BODY, 7),
                 bg=BG_SIDEBAR, fg=TXT_MUTED, anchor="w").pack(fill="x")

        logout = tk.Label(user_card, text="⇥",
                          font=_font(F_BODY, 13),
                          bg=BG_SIDEBAR, fg=TXT_DIM,
                          cursor="hand2", padx=2)
        logout.pack(side="right")
        logout.bind("<Enter>", lambda e: logout.config(fg=RED))
        logout.bind("<Leave>", lambda e: logout.config(fg=TXT_DIM))
        logout.bind("<Button-1>", lambda e: self._logout())

    def _nav_row(self, parent, icon, label, frame_name, active):
        bg = BG_CARD_ALT if active else BG_SIDEBAR
        fg = TXT_HI      if active else TXT_BODY

        row = tk.Frame(parent, bg=bg, cursor="hand2")
        row.pack(fill="x", pady=1)

        # Left accent stripe
        stripe_color = BLUE if active else bg
        tk.Frame(row, bg=stripe_color, width=3).pack(side="left", fill="y")

        tk.Label(row, text=icon,
                 font=_font(F_BODY, 12),
                 bg=bg, fg=BLUE if active else TXT_DIM,
                 width=3, anchor="center",
                 pady=11).pack(side="left")
        tk.Label(row, text=label,
                 font=_font(F_BODY, 9, "bold" if active else "normal"),
                 bg=bg, fg=fg,
                 anchor="w", pady=11).pack(side="left", fill="x", expand=True)

        if active:
            # Subtle right indicator dot
            tk.Label(row, text="●",
                     font=_font(F_BODY, 6),
                     bg=bg, fg=BLUE,
                     padx=10).pack(side="right")
        else:
            def enter(e, r=row):
                r.config(bg=BG_CARD)
                for c in r.winfo_children(): c.config(bg=BG_CARD)
            def leave(e, r=row):
                r.config(bg=BG_SIDEBAR)
                for c in r.winfo_children(): c.config(bg=BG_SIDEBAR)
            row.bind("<Enter>",    enter)
            row.bind("<Leave>",    leave)
            row.bind("<Button-1>", lambda e, fn=frame_name: self._navigate(fn))
            for ch in row.winfo_children():
                ch.bind("<Enter>",    enter)
                ch.bind("<Leave>",    leave)
                ch.bind("<Button-1>", lambda e, fn=frame_name: self._navigate(fn))

    def _navigate(self, frame_name):
        if self.controller:
            self.controller.show_frame(frame_name)

    def _logout(self):
        if messagebox.askokcancel("Logout", "Are you sure you want to logout?"):
            try:
                from app.controllers.auth_controller import clear_session
                clear_session()
            except ImportError:
                pass
            if self.controller:
                self.controller.show_frame("LandingView")

    # ══════════════════════════════════════════
    #  Main content area
    # ══════════════════════════════════════════
    def _build_content(self):
        wrap = tk.Frame(self, bg=BG_MAIN)
        wrap.grid(row=0, column=1, sticky="nsew")
        wrap.columnconfigure(0, weight=1)
        wrap.rowconfigure(2, weight=1)

        self._build_topbar(wrap)
        self._build_toolbar(wrap)
        self._build_table_area(wrap)

    # ── Top bar (breadcrumb + stats) ──────────
    def _build_topbar(self, parent):
        bar = tk.Frame(parent, bg=BG_MAIN)
        bar.grid(row=0, column=0, sticky="ew", padx=32, pady=(28, 0))
        bar.columnconfigure(0, weight=1)

        left = tk.Frame(bar, bg=BG_MAIN)
        left.grid(row=0, column=0, sticky="w")

        # Breadcrumb pill
        crumb = tk.Frame(left, bg=BLUE_GLOW)
        crumb.pack(anchor="w", pady=(0, 8))
        tk.Label(crumb, text="⚕  Medical Records",
                 font=_font(F_BODY, 8, "bold"),
                 bg=BLUE_GLOW, fg=BLUE,
                 padx=10, pady=4).pack()

        tk.Label(left, text="Medical Records",
                 font=_font(F_BRAND, 22, "bold"),
                 bg=BG_MAIN, fg=TXT_HI).pack(anchor="w")
        tk.Label(left, text="Secure patient data management for your barangay",
                 font=_font(F_BODY, 9),
                 bg=BG_MAIN, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))

        # Stat cards (right side)
        stats = tk.Frame(bar, bg=BG_MAIN)
        stats.grid(row=0, column=1, sticky="e")

        self._stat_total = self._stat_card(stats, "0", "Total Records", BLUE)
        self._stat_today = self._stat_card(stats, "0", "Added Today",   GREEN)

    def _stat_card(self, parent, value, label, accent):
        card = tk.Frame(parent, bg=BG_CARD,
                        highlightbackground=BORDER_DIM,
                        highlightthickness=1)
        card.pack(side="left", padx=(0, 10))

        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(padx=18, pady=12)

        val_lbl = tk.Label(inner, text=value,
                           font=_font(F_BRAND, 20, "bold"),
                           bg=BG_CARD, fg=accent)
        val_lbl.pack(anchor="center")
        tk.Label(inner, text=label,
                 font=_font(F_BODY, 8),
                 bg=BG_CARD, fg=TXT_MUTED).pack(anchor="center")

        card._val_lbl = val_lbl
        return card

    def _update_stats(self, records):
        total = len(records)
        today_str = str(date.today())
        today_count = sum(1 for r in records if r.get("record_date", "") == today_str)
        try:
            self._stat_total._val_lbl.config(text=str(total))
            self._stat_today._val_lbl.config(text=str(today_count))
        except Exception:
            pass

    # ── Toolbar (add + search) ─────────────────
    def _build_toolbar(self, parent):
        bar = tk.Frame(parent, bg=BG_MAIN)
        bar.grid(row=1, column=0, sticky="ew", padx=32, pady=(20, 14))
        bar.columnconfigure(1, weight=1)

        # Add button
        add = tk.Button(bar, text="＋  Add Record",
                        font=_font(F_BODY, 9, "bold"),
                        bg=GREEN, fg="white",
                        relief="flat", padx=18, pady=9,
                        cursor="hand2",
                        activebackground=GREEN_DK,
                        activeforeground="white",
                        command=self.open_add_dialog)
        add.grid(row=0, column=0, padx=(0, 12))
        add.bind("<Enter>", lambda e: add.config(bg=GREEN_DK))
        add.bind("<Leave>", lambda e: add.config(bg=GREEN))

        # Search
        search_frame = tk.Frame(bar, bg=BG_CARD,
                                highlightbackground=BORDER_MED,
                                highlightthickness=1)
        search_frame.grid(row=0, column=1, sticky="ew")
        search_frame.columnconfigure(1, weight=1)

        tk.Label(search_frame, text="🔍",
                 font=_font(F_BODY, 10),
                 bg=BG_CARD, fg=TXT_MUTED,
                 padx=12).grid(row=0, column=0)

        self.search_var = tk.StringVar()
        se = tk.Entry(search_frame, textvariable=self.search_var,
                      font=_font(F_BODY, 10),
                      relief="flat", bd=0,
                      bg=BG_CARD, fg=TXT_HI,
                      insertbackground=BLUE)
        se.grid(row=0, column=1, sticky="ew", ipady=9, padx=(0, 12))
        se.insert(0, "Search by name, diagnosis or treatment…")
        se.config(fg=TXT_DIM)

        def sf_in(e):
            if se.get().startswith("Search"):
                se.delete(0, "end"); se.config(fg=TXT_HI)
            search_frame.config(highlightbackground=BLUE)
        def sf_out(e):
            if not se.get():
                se.insert(0, "Search by name, diagnosis or treatment…")
                se.config(fg=TXT_DIM)
            search_frame.config(highlightbackground=BORDER_MED)

        se.bind("<FocusIn>",  sf_in)
        se.bind("<FocusOut>", sf_out)
        self.search_var.trace_add("write", lambda *_: self._filter())

    # ── Table area ─────────────────────────────
    def _build_table_area(self, parent):
        GRID_LINE = "#1a2f4a"
        card = tk.Frame(parent, bg=GRID_LINE,    # shows as 1px row separators
                        highlightbackground=BORDER_DIM,
                        highlightthickness=1)
        card.grid(row=2, column=0, sticky="nsew",
                  padx=32, pady=(0, 28))
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)

        # Table header bar (colored strip)
        hdr_bar = tk.Frame(card, bg=TBL_HDR)
        hdr_bar.grid(row=0, column=0, columnspan=2, sticky="ew")
        tk.Label(hdr_bar, text="  PATIENT RECORDS",
                 font=_font(F_BODY, 8, "bold"),
                 bg=TBL_HDR, fg=TXT_MUTED,
                 pady=10, anchor="w").pack(side="left", padx=14)

        # Count badge
        self._count_lbl = tk.Label(hdr_bar, text="0 records",
                                   font=_font(F_BODY, 8),
                                   bg=BORDER_DIM, fg=TXT_MUTED,
                                   padx=8, pady=3)
        self._count_lbl.pack(side="right", padx=14, pady=8)

        # ── ttk style ─────────────────────────────────────────────────────
        style = ttk.Style()
        style.theme_use("clam")

        GRID_LINE = "#1a2f4a"   # row/col separator colour

        style.configure("MR.Treeview",
                        background=TBL_ODD,
                        fieldbackground=GRID_LINE,   # shows between rows as separator
                        foreground=TXT_BODY,
                        rowheight=45,                # 45px row + 1px gap from fieldbackground
                        font=_font(F_BODY, 10),
                        borderwidth=0,
                        relief="flat",
                        lightcolor=GRID_LINE,
                        darkcolor=GRID_LINE,
                        bordercolor=GRID_LINE)

        style.configure("MR.Treeview.Heading",
                        font=_font(F_BODY, 8, "bold"),
                        background=TBL_HDR,
                        foreground=TXT_MUTED,
                        relief="flat",
                        borderwidth=0,
                        padding=(8, 10),
                        lightcolor=GRID_LINE,
                        darkcolor=GRID_LINE,
                        bordercolor=GRID_LINE)

        style.map("MR.Treeview",
                  background=[("selected", TBL_SEL)],
                  foreground=[("selected", TXT_HI)])
        style.map("MR.Treeview.Heading",
                  background=[("active", TBL_HDR)])
        style.configure("MR.Vertical.TScrollbar",
                        background=BG_CARD_ALT,
                        troughcolor=BG_CARD,
                        arrowcolor=TXT_DIM,
                        borderwidth=0)

        COLS = ("Patient Name", "Diagnosis", "Treatment", "Date", "Actions")
        self.tree = ttk.Treeview(card, columns=COLS,
                                 show="headings",
                                 selectmode="browse",
                                 style="MR.Treeview")

        col_cfg = [
            ("Patient Name", 170, "w"),
            ("Diagnosis",    155, "w"),
            ("Treatment",    225, "w"),
            ("Date",         105, "center"),
            ("Actions",      155, "center"),
        ]
        for col, w, anchor in col_cfg:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=w, anchor=anchor,
                             minwidth=70, stretch=(col == "Treatment"))

        # Row separator: alternate slightly different bg; underline font on each row
        # gives a visible 1px bottom border on every row.
        self.tree.tag_configure("odd",
                                background=TBL_ODD,
                                foreground=TXT_BODY)
        self.tree.tag_configure("even",
                                background=TBL_EVEN,
                                foreground=TXT_BODY)

        self.tree.configure(style="MR.Treeview")

        vsb = ttk.Scrollbar(card, orient="vertical",
                            command=self.tree.yview,
                            style="MR.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.grid(row=1, column=0, sticky="nsew")
        vsb.grid(row=1, column=1, sticky="ns")

        # ── Column separator lines (tk.Frame widgets, 1px wide) ───────────
        # Placed after grid so geometry is known; redrawn on Configure.
        self._col_sep_frames = []
        self._col_sep_card   = card

        def _place_col_seps(event=None):
            # Remove old separators
            for f in self._col_sep_frames:
                try: f.destroy()
                except Exception: pass
            self._col_sep_frames = []

            self.tree.update_idletasks()
            tree_x = self.tree.winfo_x()
            tree_y = self.tree.winfo_y()
            tree_h = self.tree.winfo_height()

            x_cursor = 0
            cols_list = self.tree["columns"]
            for i, col in enumerate(cols_list[:-1]):   # skip after last col
                x_cursor += self.tree.column(col, option="width")
                sep = tk.Frame(card, bg="#1a2f4a", width=1)
                sep.place(x=tree_x + x_cursor, y=tree_y, width=1, height=tree_h)
                self._col_sep_frames.append(sep)

        self.tree.bind("<Configure>", _place_col_seps)
        card.after(100, _place_col_seps)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Button-1>",          self._on_click)

    # ══════════════════════════════════════════
    #  Data operations
    # ══════════════════════════════════════════
    def load_records(self):
        self._clear_btns()
        ok, data = get_medical_records()
        if not ok:
            messagebox.showerror("Load Error", data)
            return
        self._all_records = data
        self._display(data)

    def _filter(self):
        q = self.search_var.get().lower()
        if q.startswith("search"):
            q = ""
        filtered = [r for r in self._all_records
                    if q in r.get("patient_name", "").lower()
                    or q in r.get("diagnosis",    "").lower()
                    or q in r.get("treatment",    "").lower()]
        self._display(filtered)

    def _display(self, records):
        self._clear_btns()
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        self._row_data.clear()
        self._update_stats(self._all_records)

        try:
            self._count_lbl.config(text=f"{len(records)} record{'s' if len(records) != 1 else ''}")
        except Exception:
            pass

        today = str(date.today())
        for i, rec in enumerate(records):
            tag = "even" if i % 2 == 0 else "odd"
            date_val = rec.get("record_date", "")
            date_disp = "📅 Today" if date_val == today else date_val
            iid = self.tree.insert("", "end",
                                   values=(
                                       rec.get("patient_name", ""),
                                       rec.get("diagnosis",    ""),
                                       rec.get("treatment",    ""),
                                       date_disp,
                                       "",
                                   ),
                                   tags=(tag,))
            self._row_data[iid] = rec

    # ── Row selection ──────────────────────────
    def _on_click(self, event):
        if not self.tree.identify_row(event.y):
            self._clear_btns()

    def _on_select(self, event):
        self._clear_btns()
        sel = self.tree.selection()
        if not sel:
            return
        iid    = sel[0]
        record = self._row_data.get(iid)
        if not record:
            return

        bbox = self.tree.bbox(iid, column="#5")
        if not bbox:
            return
        x, y, w, h = bbox
        cy = y + h // 2

        edit = tk.Button(self.tree, text="✏  Edit",
                         font=_font(F_BODY, 8, "bold"),
                         bg=BLUE, fg="white",
                         relief="flat", padx=10, pady=0,
                         cursor="hand2",
                         activebackground=BLUE_DK,
                         activeforeground="white",
                         command=lambda r=record: self._do_edit(r))
        edit.place(x=x + 4, y=cy - 14, height=28, width=70)
        edit.bind("<Enter>", lambda e: edit.config(bg=BLUE_DK))
        edit.bind("<Leave>", lambda e: edit.config(bg=BLUE))

        delete = tk.Button(self.tree, text="🗑  Del",
                           font=_font(F_BODY, 8, "bold"),
                           bg=RED, fg="white",
                           relief="flat", padx=10, pady=0,
                           cursor="hand2",
                           activebackground=RED_DK,
                           activeforeground="white",
                           command=lambda r=record: self._do_delete(r))
        delete.place(x=x + 82, y=cy - 14, height=28, width=70)
        delete.bind("<Enter>", lambda e: delete.config(bg=RED_DK))
        delete.bind("<Leave>", lambda e: delete.config(bg=RED))

        self._action_btns = [edit, delete]

    def _clear_btns(self):
        for w in self._action_btns:
            try: w.destroy()
            except Exception: pass
        self._action_btns = []

    def _do_edit(self, record):
        self._clear_btns()
        self._record_dialog(record)

    def _do_delete(self, record):
        self._clear_btns()
        self._confirm_delete(record)

    # ══════════════════════════════════════════
    #  Add / Edit dialog
    # ══════════════════════════════════════════
    def open_add_dialog(self):  self._record_dialog(None)
    def open_edit_dialog(self, record): self._record_dialog(record)

    def _record_dialog(self, record):
        is_edit = record is not None

        # Dim overlay
        overlay = tk.Toplevel(self)
        overlay.overrideredirect(True)
        overlay.attributes("-alpha", 0.65)
        overlay.configure(bg="#000000")
        overlay.geometry(f"{self.winfo_screenwidth()}x{self.winfo_screenheight()}+0+0")
        overlay.lift()

        dlg = tk.Toplevel(self)
        dlg.title("")
        dlg.overrideredirect(True)
        dlg.configure(bg=BG_CARD)
        dlg.attributes("-topmost", True)
        dlg.grab_set()

        W, H = 480, 560
        _center(dlg, W, H)

        def close():
            overlay.destroy()
            dlg.destroy()

        overlay.bind("<Button-1>", lambda e: close())

        # Top colour bar
        accent = BLUE if is_edit else GREEN
        tk.Frame(dlg, bg=accent, height=4).pack(fill="x")

        # Outer border
        border = tk.Frame(dlg, bg=BORDER_MED, padx=1, pady=1)
        border.pack(fill="both", expand=True)
        body = tk.Frame(border, bg=BG_CARD)
        body.pack(fill="both", expand=True)

        # ── Dialog header ─────────────────────
        h_frame = tk.Frame(body, bg=BG_CARD)
        h_frame.pack(fill="x", padx=28, pady=(22, 0))

        icon_bg = BLUE_GLOW if is_edit else "#0a2e1e"
        icon_fg = BLUE      if is_edit else GREEN
        icon_box = tk.Frame(h_frame, bg=icon_bg, width=44, height=44)
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        tk.Label(icon_box, text="✏️" if is_edit else "⊕",
                 font=_font(F_BODY, 18),
                 bg=icon_bg, fg=icon_fg).place(relx=0.5, rely=0.5, anchor="center")

        title_col = tk.Frame(h_frame, bg=BG_CARD)
        title_col.pack(side="left", padx=(14, 0), expand=True, fill="x")
        tk.Label(title_col,
                 text="Edit Medical Record" if is_edit else "New Medical Record",
                 font=_font(F_BRAND, 13, "bold"),
                 bg=BG_CARD, fg=TXT_HI).pack(anchor="w")
        tk.Label(title_col,
                 text="Update the patient details below" if is_edit else "Fill in the patient details below",
                 font=_font(F_BODY, 8),
                 bg=BG_CARD, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))

        x_lbl = tk.Label(h_frame, text="✕",
                         font=_font(F_BODY, 14),
                         bg=BG_CARD, fg=TXT_DIM,
                         cursor="hand2")
        x_lbl.pack(side="right", anchor="n")
        x_lbl.bind("<Enter>", lambda e: x_lbl.config(fg=RED))
        x_lbl.bind("<Leave>", lambda e: x_lbl.config(fg=TXT_DIM))
        x_lbl.bind("<Button-1>", lambda e: close())

        # Divider
        tk.Frame(body, bg=BORDER_DIM, height=1).pack(fill="x", padx=28, pady=(16, 0))

        # ── Form ─────────────────────────────
        form = tk.Frame(body, bg=BG_CARD)
        form.pack(fill="x", padx=28, pady=(12, 0))
        form.columnconfigure(0, weight=1)

        def field(label, row, default="", multiline=False):
            tk.Label(form, text=label,
                     font=_font(F_BODY, 7, "bold"),
                     bg=BG_CARD, fg=TXT_MUTED,
                     anchor="w").grid(row=row * 2, column=0, sticky="w",
                                      pady=(10, 3))
            if multiline:
                w = _StyledText(form, height=3, default=default)
            else:
                w = _StyledEntry(form, default=default)
            w.grid(row=row * 2 + 1, column=0, sticky="ew")
            return w

        name_w  = field("PATIENT NAME", 0, record["patient_name"] if record else "")
        diag_w  = field("DIAGNOSIS",    1, record["diagnosis"]    if record else "")
        treat_w = field("TREATMENT",    2, record["treatment"]    if record else "", multiline=True)
        date_w  = field("DATE (YYYY-MM-DD)", 3, record["record_date"] if record else str(date.today()))

        # Error label
        err = tk.Label(body, text="",
                       font=_font(F_BODY, 8),
                       bg=BG_CARD, fg=RED)
        err.pack(pady=(10, 0))

        # ── Buttons ───────────────────────────
        btn_row = tk.Frame(body, bg=BG_CARD)
        btn_row.pack(pady=(6, 24))

        cancel = tk.Button(btn_row, text="Cancel",
                           font=_font(F_BODY, 9),
                           bg=BG_CARD_ALT, fg=TXT_BODY,
                           relief="flat", padx=22, pady=9,
                           cursor="hand2",
                           activebackground=BG_INPUT,
                           activeforeground=TXT_HI,
                           command=close)
        cancel.pack(side="left", padx=(0, 12))
        cancel.bind("<Enter>", lambda e: cancel.config(bg=BG_INPUT, fg=TXT_HI))
        cancel.bind("<Leave>", lambda e: cancel.config(bg=BG_CARD_ALT, fg=TXT_BODY))

        save_color = BLUE if is_edit else GREEN
        save_hover = BLUE_DK if is_edit else GREEN_DK
        save_text  = "  Update Record  " if is_edit else "  Add Record  "

        save = tk.Button(btn_row, text=save_text,
                         font=_font(F_BODY, 9, "bold"),
                         bg=save_color, fg="white",
                         relief="flat", padx=22, pady=9,
                         cursor="hand2",
                         activebackground=save_hover,
                         activeforeground="white")
        save.pack(side="left")
        save.bind("<Enter>", lambda e: save.config(bg=save_hover))
        save.bind("<Leave>", lambda e: save.config(bg=save_color))

        def submit():
            name  = name_w.get().strip()
            diag  = diag_w.get().strip()
            treat = treat_w.get("1.0", "end").strip() if hasattr(treat_w, '_text') else treat_w.get().strip()
            dt    = date_w.get().strip()
            if not all([name, diag, treat, dt]):
                err.config(text="⚠  All fields are required.")
                return
            if record:
                ok, msg = update_medical_record(record["record_id"], name, diag, treat, dt)
            else:
                ok, msg = add_medical_record(name, diag, treat, dt)
            if ok:
                close()
                self.load_records()
            else:
                err.config(text=f"⚠  {msg}")

        save.config(command=submit)
        dlg.bind("<Return>", lambda e: submit())
        dlg.bind("<Escape>", lambda e: close())
        name_w.focus_set()

    # ══════════════════════════════════════════
    #  Delete confirm
    # ══════════════════════════════════════════
    def _confirm_delete(self, record):
        if messagebox.askyesno(
            "Delete Record",
            f"Delete record for  '{record['patient_name']}'?\n\nThis action cannot be undone.",
            icon="warning",
        ):
            ok, msg = delete_medical_record(record["record_id"])
            if ok:
                self.load_records()
            else:
                messagebox.showerror("Error", msg)


# ─────────────────────────────────────────────
#  Standalone launcher for quick preview
# ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    root.title("HealthSync – Medical Records")
    root.configure(bg=BG_ROOT)
    _center(root, 1160, 720)
    root.minsize(900, 600)

    view = MedicalRecordsView(root, controller=None)
    view.pack(fill="both", expand=True)
    root.mainloop()