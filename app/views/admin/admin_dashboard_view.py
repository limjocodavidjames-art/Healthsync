import tkinter as tk
from tkinter import messagebox
import json
from datetime import date

from app.services.supabase_client import supabase
from app.controllers.auth_controller import (
    get_email,
    get_user_role,
    clear_session,
)

# ─────────────────────────────────────────────
#  Design tokens — unified with MedicalRecordsView
# ─────────────────────────────────────────────
# Backgrounds
BG_ROOT     = "#080e18"
BG_SIDEBAR  = "#0c1420"
BG_MAIN     = "#0e1825"
BG_CARD     = "#111e2e"
BG_CARD_ALT = "#162234"
BG_INPUT    = "#0d1a28"

# Accents
BLUE        = "#2d7ff9"
BLUE_DK     = "#1d6fe8"
BLUE_GLOW   = "#1a4a8a"
TEAL        = "#0ea5a0"
GREEN       = "#10b981"
GREEN_DK    = "#059669"
RED         = "#f44e4e"
RED_DK      = "#d93f3f"
ORANGE      = "#f59e0b"
PURPLE      = "#a78bfa"

# Text
TXT_HI      = "#e8f0fe"
TXT_BODY    = "#a8bbd4"
TXT_MUTED   = "#5a7898"
TXT_DIM     = "#3a5570"

# Borders
BORDER_DIM  = "#162032"
BORDER_MED  = "#1d3050"
BORDER_HI   = "#2a4a70"

# Sidebar geometry
SB_W        = 220

# Fonts
F_BRAND  = ("Trebuchet MS", "Helvetica", "Arial")
F_BODY   = ("Segoe UI",     "Helvetica", "Arial")
F_MONO   = ("Consolas",     "Courier New")

# ── Stat colours keyed by title ──────────────
STAT_COLORS = {
    "Total Patients":  BLUE,
    "Active Cases":    RED,
    "Inventory Items": ORANGE,
    "Today's Visits":  GREEN,
}

ACTIVITY_ICONS = {
    "blue":   ("🩺", BLUE),
    "green":  ("✅", GREEN),
    "yellow": ("✏️",  ORANGE),
    "red":    ("🗑",  RED),
    "orange": ("📦", ORANGE),
    "purple": ("📢", PURPLE),
}

CARD_KEY_MAP = {
    "Total Patients":  "total_patients",
    "Active Cases":    "active_cases",
    "Inventory Items": "inventory_items",
    "Today's Visits":  "todays_visits",
}


# ─────────────────────────────────────────────
#  Font helper (same as MedicalRecordsView)
# ─────────────────────────────────────────────
def _font(*args):
    families, size, *rest = args[0], args[1], args[2:]
    if isinstance(families, str):
        families = (families,)
    return (families[0], size) + tuple(rest)


# ─────────────────────────────────────────────
#  Center helper
# ─────────────────────────────────────────────
def _center(win, w, h):
    win.update_idletasks()
    x = (win.winfo_screenwidth()  - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")


# ─────────────────────────────────────────────
#  Data helpers  (unchanged)
# ─────────────────────────────────────────────
def get_dashboard_data():
    today = date.today().isoformat()
    result = {"total_patients": 0, "active_cases": 0,
              "inventory_items": 0, "todays_visits": 0}
    try:
        res = supabase.table("medical_records").select("*", count="exact").execute()
        result["total_patients"] = res.count if res.count is not None else len(res.data or [])
    except Exception as e:
        print(f"[Dashboard] total_patients error: {e}")
    result["active_cases"] = result["total_patients"]
    try:
        res = supabase.table("inventory").select("*", count="exact").execute()
        result["inventory_items"] = res.count if res.count is not None else len(res.data or [])
    except Exception as e:
        print(f"[Dashboard] inventory_items error: {e}")
    try:
        res = (supabase.table("medical_records")
               .select("*", count="exact")
               .eq("record_date", today)
               .execute())
        result["todays_visits"] = res.count if res.count is not None else len(res.data or [])
    except Exception as e:
        print(f"[Dashboard] todays_visits error: {e}")
    return result


def _fmt_time(ts):
    if not ts:
        return "—"
    return ts[:16].replace("T", "  ")


def get_activities():
    items = []

    try:
        res = (supabase.table("activities")
               .select("*")
               .order("created_at", desc=True)
               .limit(15)
               .execute())
        rows = res.data or []
        if rows and all(not r.get("created_at") for r in rows):
            res = (supabase.table("activities")
                   .select("*")
                   .order("id", desc=True)
                   .limit(15)
                   .execute())
            rows = res.data or []
        for r in rows:
            text  = r.get("text", "")
            ts    = r.get("created_at") or ""
            atype = r.get("type", "blue")
            tl    = text.lower()
            if "announcement" in tl:
                atype = "purple"
            elif any(k in tl for k in (
                    "inventory", "item", "medicine", "vaccine",
                    "supply", "added inventory", "updated inventory",
                    "deleted inventory")):
                atype = "orange"
            elif "patient" in tl or "medical" in tl or "record" in tl:
                atype = "blue"
            items.append({"text": text, "time": _fmt_time(ts),
                          "sort": ts or "0", "type": atype})
    except Exception as e:
        print(f"[Dashboard] activities table error: {e}")

    try:
        res = (supabase.table("inventory")
               .select("item_name, category, quantity, last_restocked, created_at")
               .order("created_at", desc=True)
               .limit(5)
               .execute())
        for r in (res.data or []):
            ts   = r.get("created_at") or r.get("last_restocked") or ""
            name = r.get("item_name", "Unknown")
            cat  = r.get("category", "")
            qty  = r.get("quantity", "")
            items.append({"text": f"Inventory: {name} ({cat}) — {qty} units",
                          "time": _fmt_time(ts), "sort": ts or "0", "type": "orange"})
    except Exception as e:
        print(f"[Dashboard] inventory direct read error: {e}")

    try:
        res = (supabase.table("medical_records")
               .select("patient_name, diagnosis, created_at")
               .order("created_at", desc=True)
               .limit(5)
               .execute())
        for r in (res.data or []):
            ts = r.get("created_at") or ""
            items.append({
                "text": f"Patient added: {r.get('patient_name', 'Unknown')} — {r.get('diagnosis', 'N/A')}",
                "time": _fmt_time(ts), "sort": ts or "0", "type": "blue"})
    except Exception as e:
        print(f"[Dashboard] medical_records activity error: {e}")

    try:
        res = (supabase.table("announcements")
               .select("title, priority, created_at")
               .order("created_at", desc=True)
               .limit(5)
               .execute())
        for r in (res.data or []):
            ts    = r.get("created_at") or ""
            title = r.get("title", "Untitled")
            pri   = r.get("priority", "normal")
            items.append({
                "text": f"Announcement: {title}" + ("  🔴 URGENT" if pri == "urgent" else ""),
                "time": _fmt_time(ts), "sort": ts or "0", "type": "purple"})
    except Exception as e:
        print(f"[Dashboard] announcements activity error: {e}")

    seen, unique = set(), []
    for it in items:
        key = (it["type"], it["text"][:40], it["sort"][:10])
        if key not in seen:
            seen.add(key)
            unique.append(it)
    unique.sort(key=lambda x: x["sort"], reverse=True)
    return unique[:10]


def update_stat(stat_name, value):
    valid = {"total_patients", "active_cases", "inventory_items", "todays_visits"}
    if stat_name not in valid:
        return {"success": False, "message": "Invalid stat name"}
    try:
        supabase.table("dashboard_stats").upsert(
            {"stat_name": stat_name, "value": int(value)}).execute()
        return {"success": True}
    except Exception as e:
        return {"success": False, "message": str(e)}


# ─────────────────────────────────────────────
#  Canvas rounded-rectangle helper  (unchanged)
# ─────────────────────────────────────────────
def _round_rect(canvas, x1, y1, x2, y2, r=10, **kw):
    canvas.create_arc(x1,       y1,       x1+2*r, y1+2*r, start=90,  extent=90,  style="pieslice", **kw)
    canvas.create_arc(x2-2*r,   y1,       x2,     y1+2*r, start=0,   extent=90,  style="pieslice", **kw)
    canvas.create_arc(x1,       y2-2*r,   x1+2*r, y2,     start=180, extent=90,  style="pieslice", **kw)
    canvas.create_arc(x2-2*r,   y2-2*r,   x2,     y2,     start=270, extent=90,  style="pieslice", **kw)
    canvas.create_rectangle(x1+r, y1,     x2-r,  y2,      **kw)
    canvas.create_rectangle(x1,   y1+r,   x2,    y2-r,    **kw)


# ─────────────────────────────────────────────
#  View
# ─────────────────────────────────────────────
class AdminDashboardView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_ROOT)
        self.controller  = controller
        self.stat_labels = {}
        self._build_layout()

    # ── Layout ───────────────────────────────
    def _build_layout(self):
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_main()

    # ══════════════════════════════════════════
    #  Sidebar  — matches MedicalRecordsView exactly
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
            ("⊞", "Dashboard",       "AdminDashboardView", True),
            ("▣", "Inventory",        "InventoryView",      False),
            ("⚕", "Medical Records",  "MedicalRecordsView", False),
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
        logout.bind("<Button-1>", lambda e: self._handle_logout())

    def _nav_row(self, parent, icon, label, frame_name, active):
        bg = BG_CARD_ALT if active else BG_SIDEBAR
        fg = TXT_HI      if active else TXT_BODY

        row = tk.Frame(parent, bg=bg, cursor="hand2")
        row.pack(fill="x", pady=1)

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

    def _handle_logout(self):
        if messagebox.askokcancel("Logout", "Are you sure you want to logout?"):
            clear_session()
            self.controller.current_user = None
            self.controller.show_frame("LandingView")

    # ══════════════════════════════════════════
    #  Main content area
    # ══════════════════════════════════════════
    def _build_main(self):
        main = tk.Frame(self, bg=BG_MAIN)
        main.grid(row=0, column=1, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(2, weight=1)
        self._build_header(main)
        self._build_stat_cards(main)
        self._build_bottom_row(main)

    # ── Header ───────────────────────────────
    def _build_header(self, parent):
        bar = tk.Frame(parent, bg=BG_MAIN)
        bar.grid(row=0, column=0, sticky="ew", padx=32, pady=(28, 0))
        bar.columnconfigure(0, weight=1)

        left = tk.Frame(bar, bg=BG_MAIN)
        left.grid(row=0, column=0, sticky="w")

        # Breadcrumb pill
        crumb = tk.Frame(left, bg=BLUE_GLOW)
        crumb.pack(anchor="w", pady=(0, 8))
        tk.Label(crumb, text="⊞  Dashboard",
                 font=_font(F_BODY, 8, "bold"),
                 bg=BLUE_GLOW, fg=BLUE,
                 padx=10, pady=4).pack()

        tk.Label(left, text="Dashboard Overview",
                 font=_font(F_BRAND, 22, "bold"),
                 bg=BG_MAIN, fg=TXT_HI).pack(anchor="w")
        tk.Label(left, text="Welcome to Barangay HealthSync",
                 font=_font(F_BODY, 9),
                 bg=BG_MAIN, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))



    def _refresh_all(self):
        data = get_dashboard_data()
        for title, (canvas, item_id) in self.stat_labels.items():
            key = CARD_KEY_MAP.get(title)
            if key:
                canvas.itemconfig(item_id, text=str(data.get(key, 0)))
        self._reload_activities()

    def _reload_activities(self):
        if not hasattr(self, "_activities_body"):
            return
        for w in self._activities_body.winfo_children():
            w.destroy()
        activities = get_activities()
        if activities:
            for act in activities:
                self._activity_row(self._activities_body, act)
        else:
            self._empty_activities(self._activities_body)

    # ── Stat cards ───────────────────────────
    def _build_stat_cards(self, parent):
        frame = tk.Frame(parent, bg=BG_MAIN)
        frame.grid(row=1, column=0, sticky="ew", padx=32, pady=(20, 14))
        for i in range(4):
            frame.columnconfigure(i, weight=1)

        data = get_dashboard_data()
        cards = [
            ("Total Patients",  data["total_patients"],  "📋"),
            ("Active Cases",    data["active_cases"],    "🔴"),
            ("Inventory Items", data["inventory_items"], "📦"),
            ("Today's Visits",  data["todays_visits"],   "📅"),
        ]
        for col, (title, value, icon) in enumerate(cards):
            self._stat_card(frame, col, title, value, icon)

    def _stat_card(self, parent, col, title, value, icon):
        accent = STAT_COLORS.get(title, BLUE)

        card = tk.Frame(parent, bg=BG_CARD,
                        highlightbackground=BORDER_DIM,
                        highlightthickness=1)
        card.grid(row=0, column=col, padx=(0, 10), sticky="ew")

        # Top accent stripe
        tk.Frame(card, bg=accent, height=3).pack(fill="x")

        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(fill="x", padx=16, pady=14)

        # Icon bubble + title row
        top = tk.Frame(inner, bg=BG_CARD)
        top.pack(fill="x")

        icon_bg = tk.Frame(top, bg=BG_CARD_ALT, width=34, height=34)
        icon_bg.pack(side="left")
        icon_bg.pack_propagate(False)
        tk.Label(icon_bg, text=icon, font=_font(F_BODY, 14),
                 bg=BG_CARD_ALT, fg=accent).place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(top, text=title,
                 font=_font(F_BODY, 8),
                 bg=BG_CARD, fg=TXT_MUTED,
                 anchor="w").pack(side="left", padx=(10, 0))

        # Value label
        val_lbl = tk.Label(inner, text=str(value),
                           font=_font(F_BRAND, 24, "bold"),
                           bg=BG_CARD, fg=accent)
        val_lbl.pack(anchor="w", pady=(8, 0))

        # Store reference for refresh
        card._val_lbl = val_lbl
        # Keep canvas-based API compatible: wrap as a fake (card, id) pair
        # by storing a sentinel canvas that itemconfig delegates to val_lbl
        class _Compat:
            def __init__(self, lbl):
                self._lbl = lbl
            def itemconfig(self, item_id, text=""):
                self._lbl.config(text=text)

        self.stat_labels[title] = (_Compat(val_lbl), 0)

    # ── Bottom row ────────────────────────────
    def _build_bottom_row(self, parent):
        row = tk.Frame(parent, bg=BG_MAIN)
        row.grid(row=2, column=0, sticky="nsew", padx=32, pady=(0, 28))
        row.columnconfigure(0, weight=3)
        row.columnconfigure(1, weight=2)
        row.rowconfigure(0, weight=1)
        self._build_activities(row)
        self._build_quick_actions(row)

    # ── Recent Activities ─────────────────────
    def _build_activities(self, parent):
        card = tk.Frame(parent, bg=BG_CARD,
                        highlightbackground=BORDER_DIM,
                        highlightthickness=1)
        card.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)

        # Card header bar
        hdr_bar = tk.Frame(card, bg=BG_CARD)
        hdr_bar.grid(row=0, column=0, sticky="ew", padx=0, pady=0)

        hdr_inner = tk.Frame(hdr_bar, bg=BG_CARD)
        hdr_inner.pack(fill="x", padx=18, pady=(16, 0))
        hdr_inner.columnconfigure(0, weight=1)

        tk.Label(hdr_inner, text="Recent Activities",
                 font=_font(F_BRAND, 13, "bold"),
                 bg=BG_CARD, fg=TXT_HI).grid(row=0, column=0, sticky="w")

        # Colour-coded legend
        legend = tk.Frame(hdr_inner, bg=BG_CARD)
        legend.grid(row=0, column=1, sticky="e")
        for lbl_text, color in [("Patient", BLUE), ("Inventory", ORANGE), ("Announcement", PURPLE)]:
            chip = tk.Frame(legend, bg=BG_CARD)
            chip.pack(side="left", padx=(8, 0))
            dot_cv = tk.Canvas(chip, width=8, height=8, bg=BG_CARD, highlightthickness=0)
            dot_cv.pack(side="left")
            dot_cv.create_oval(0, 0, 8, 8, fill=color, outline="")
            tk.Label(chip, text=lbl_text,
                     font=_font(F_BODY, 8),
                     bg=BG_CARD, fg=TXT_MUTED).pack(side="left", padx=(3, 0))

        tk.Frame(card, bg=BORDER_DIM, height=1).grid(row=0, column=0, sticky="ew",
                                                      padx=18, pady=(12, 0))

        # Scrollable body
        body_wrap = tk.Frame(card, bg=BG_CARD)
        body_wrap.grid(row=1, column=0, sticky="nsew")
        body_wrap.columnconfigure(0, weight=1)
        body_wrap.rowconfigure(0, weight=1)

        canvas = tk.Canvas(body_wrap, bg=BG_CARD, highlightthickness=0)
        vsb = tk.Scrollbar(body_wrap, orient="vertical", command=canvas.yview,
                           bg=BG_CARD_ALT, troughcolor=BG_CARD)
        canvas.configure(yscrollcommand=vsb.set)

        canvas.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        self._activities_body = tk.Frame(canvas, bg=BG_CARD)
        win_id = canvas.create_window((0, 0), window=self._activities_body, anchor="nw")

        self._activities_body.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfig(win_id, width=e.width))
        canvas.bind_all(
            "<MouseWheel>",
            lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units"))

        activities = get_activities()
        if activities:
            for act in activities:
                self._activity_row(self._activities_body, act)
        else:
            self._empty_activities(self._activities_body)

    def _empty_activities(self, parent):
        wrap = tk.Frame(parent, bg=BG_CARD)
        wrap.pack(pady=40)
        tk.Label(wrap, text="📋", font=_font(F_BODY, 28),
                 bg=BG_CARD, fg=TXT_MUTED).pack()
        tk.Label(wrap, text="No recent activities yet",
                 font=_font(F_BODY, 10),
                 bg=BG_CARD, fg=TXT_MUTED).pack(pady=(6, 0))

    def _activity_row(self, parent, act):
        atype = act.get("type", "blue")
        icon_char, dot_color = ACTIVITY_ICONS.get(atype, ("•", BLUE))

        badge_labels = {
            "blue":   "Patient",
            "green":  "Added",
            "yellow": "Updated",
            "red":    "Deleted",
            "orange": "Inventory",
            "purple": "Announcement",
        }
        badge_text = badge_labels.get(atype, atype.capitalize())

        row = tk.Frame(parent, bg=BG_CARD, cursor="hand2")
        row.pack(fill="x")

        # Left colour bar (3 px, matches nav stripe style)
        tk.Frame(row, bg=dot_color, width=3).pack(side="left", fill="y")

        inner = tk.Frame(row, bg=BG_CARD, padx=12, pady=10)
        inner.pack(side="left", fill="x", expand=True)

        # Icon bubble
        icon_cv = tk.Canvas(inner, width=34, height=34,
                            bg=BG_CARD_ALT, highlightthickness=0)
        icon_cv.pack(side="left", padx=(0, 12))
        icon_cv.create_text(17, 17, text=icon_char,
                            font=_font(F_BODY, 14), fill=dot_color)

        # Text block
        text_block = tk.Frame(inner, bg=BG_CARD)
        text_block.pack(side="left", fill="x", expand=True)
        tk.Label(text_block, text=act.get("text", ""),
                 font=_font(F_BODY, 10),
                 bg=BG_CARD, fg=TXT_HI,
                 anchor="w", wraplength=320, justify="left").pack(anchor="w")
        tk.Label(text_block, text=act.get("time", ""),
                 font=_font(F_BODY, 8),
                 bg=BG_CARD, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))

        # Badge pill
        badge = tk.Frame(inner, bg=dot_color)
        badge.pack(side="right", padx=(8, 0), anchor="center")
        tk.Label(badge, text=badge_text,
                 font=_font(F_BODY, 7, "bold"),
                 bg=dot_color, fg="white",
                 padx=7, pady=3).pack()

        # Hover
        hover_targets = [row, inner, text_block]

        def on_enter(e):
            for w in hover_targets:
                w.config(bg=BG_CARD_ALT)
            for ch in text_block.winfo_children():
                try: ch.config(bg=BG_CARD_ALT)
                except Exception: pass

        def on_leave(e):
            for w in hover_targets:
                w.config(bg=BG_CARD)
            for ch in text_block.winfo_children():
                try: ch.config(bg=BG_CARD)
                except Exception: pass

        for w in hover_targets + list(text_block.winfo_children()):
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)

        tk.Frame(parent, bg=BORDER_DIM, height=1).pack(fill="x", padx=16)

    # ── Navigate and open dialog  (unchanged logic) ───────────────────────
    def _navigate_and_open(self, frame_name, method_name):
        self.controller.show_frame(frame_name)
        frame = None
        if hasattr(self.controller, "frames"):
            frames = self.controller.frames
            if isinstance(frames, dict):
                frame = frames.get(frame_name)
        if frame is None:
            def _find(widget):
                if type(widget).__name__ == frame_name:
                    return widget
                for child in widget.winfo_children():
                    r = _find(child)
                    if r:
                        return r
                return None
            frame = _find(self.controller)
        if frame and hasattr(frame, method_name):
            frame.after(80, getattr(frame, method_name))

    # ── Quick Actions ─────────────────────────
    def _build_quick_actions(self, parent):
        card = tk.Frame(parent, bg=BG_CARD,
                        highlightbackground=BORDER_DIM,
                        highlightthickness=1)
        card.grid(row=0, column=1, padx=(10, 0), sticky="nsew")

        # Card header
        hdr = tk.Frame(card, bg=BG_CARD)
        hdr.pack(fill="x", padx=18, pady=(16, 0))
        tk.Label(hdr, text="Quick Actions",
                 font=_font(F_BRAND, 13, "bold"),
                 bg=BG_CARD, fg=TXT_HI).pack(anchor="w")
        tk.Label(hdr, text="Shortcuts to common tasks",
                 font=_font(F_BODY, 8),
                 bg=BG_CARD, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))
        tk.Frame(card, bg=BORDER_DIM, height=1).pack(fill="x", padx=18, pady=(12, 8))

        actions = [
            ("📦", "Add Inventory",     "Add medicine or supplies",
             lambda: self._navigate_and_open("InventoryView",      "open_add_dialog"),
             ORANGE),
            ("👤", "New Patient",       "Register a patient record",
             lambda: self._navigate_and_open("MedicalRecordsView", "open_add_dialog"),
             BLUE),
            ("📢", "Post Announcement", "Broadcast a community notice",
             lambda: self._navigate_and_open("AnnouncementsView",  "open_create_dialog"),
             PURPLE),
            ("📞", "Emergency",         "Initiate an emergency alert",
             self._emergency,
             RED),
        ]
        for icon, label, subtitle, cmd, color in actions:
            self._action_btn(card, icon, label, subtitle, cmd, color)

    def _action_btn(self, parent, icon, label, subtitle, command, accent=BLUE):
        outer = tk.Frame(parent, bg=BG_CARD, padx=12, pady=3)
        outer.pack(fill="x")

        inner = tk.Frame(outer, bg=BG_CARD_ALT,
                         highlightbackground=BORDER_DIM,
                         highlightthickness=1,
                         padx=14, pady=11, cursor="hand2")
        inner.pack(fill="x")

        # Left accent stripe
        tk.Frame(inner, bg=accent, width=3).pack(side="left", fill="y")

        # Icon bubble
        icon_bg = tk.Frame(inner, bg=BG_CARD, width=36, height=36)
        icon_bg.pack(side="left", padx=(8, 14))
        icon_bg.pack_propagate(False)
        tk.Label(icon_bg, text=icon, font=_font(F_BODY, 16),
                 bg=BG_CARD, fg=accent).place(relx=0.5, rely=0.5, anchor="center")

        # Labels
        txt = tk.Frame(inner, bg=BG_CARD_ALT)
        txt.pack(side="left", fill="x", expand=True)
        tk.Label(txt, text=label,
                 font=_font(F_BODY, 10, "bold"),
                 bg=BG_CARD_ALT, fg=TXT_HI, anchor="w").pack(anchor="w")
        tk.Label(txt, text=subtitle,
                 font=_font(F_BODY, 8),
                 bg=BG_CARD_ALT, fg=TXT_MUTED, anchor="w").pack(anchor="w")

        # Arrow
        arrow = tk.Label(inner, text="›",
                         font=_font(F_BODY, 18, "bold"),
                         bg=BG_CARD_ALT, fg=TXT_DIM)
        arrow.pack(side="right")

        # Hover
        hover_all = [inner, txt, arrow] + list(txt.winfo_children())

        def on_enter(e):
            inner.config(bg=BG_CARD, highlightbackground=BORDER_MED)
            txt.config(bg=BG_CARD)
            arrow.config(bg=BG_CARD, fg=accent)
            for ch in txt.winfo_children():
                try: ch.config(bg=BG_CARD)
                except Exception: pass

        def on_leave(e):
            inner.config(bg=BG_CARD_ALT, highlightbackground=BORDER_DIM)
            txt.config(bg=BG_CARD_ALT)
            arrow.config(bg=BG_CARD_ALT, fg=TXT_DIM)
            for ch in txt.winfo_children():
                try: ch.config(bg=BG_CARD_ALT)
                except Exception: pass

        for w in hover_all:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            w.bind("<Button-1>", lambda e, cmd=command: cmd())
        inner.bind("<Enter>", on_enter)
        inner.bind("<Leave>", on_leave)
        inner.bind("<Button-1>", lambda e, cmd=command: cmd())

    def _emergency(self):
        messagebox.showwarning("Emergency", "🚨 Emergency call initiated!")

    # ── Public API  (unchanged) ───────────────
    def api_get_dashboard_data(self):
        return json.dumps(get_dashboard_data(), indent=2)

    def api_get_activities(self):
        return json.dumps(get_activities(), indent=2)

    def api_update_stat(self, stat_name, value):
        result = update_stat(stat_name, value)
        if result["success"]:
            for title, (compat, _) in self.stat_labels.items():
                if CARD_KEY_MAP.get(title) == stat_name:
                    compat.itemconfig(0, text=str(value))
        return result