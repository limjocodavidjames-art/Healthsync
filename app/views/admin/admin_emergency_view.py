import tkinter as tk
from tkinter import messagebox

from app.controllers.auth_controller import (
    get_email,
    get_user_role,
    clear_session,
)

# ─────────────────────────────────────────────
#  Shared design tokens  ← single source of truth
#  (matches medical_records_view.py exactly)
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
F_BRAND = ("Trebuchet MS", "Helvetica", "Arial")
F_BODY  = ("Segoe UI",     "Helvetica", "Arial")


def _font(family, size, *modifiers):
    if isinstance(family, (tuple, list)):
        family = family[0]
    return (family, size) + tuple(modifiers)


def _center(win, w, h):
    win.update_idletasks()
    x = (win.winfo_screenwidth()  - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")


# ─────────────────────────────────────────────
#  Static data  (unchanged)
# ─────────────────────────────────────────────
EMERGENCY_CONTACTS = [
    {
        "title": "Emergency Ambulance",
        "number": "911",
        "description": "Medical emergencies requiring immediate attention",
        "icon": "🚑",
        "color": "#ef4444",
        "dark_bg": "#3b0e0e",
        "icon_bg": "#7f1d1d",
    },
    {
        "title": "Community Health Center",
        "number": "(555) 123-4567",
        "description": "Non-emergency medical assistance and consultations",
        "icon": "🏥",
        "color": "#3b82f6",
        "dark_bg": "#0e1f3b",
        "icon_bg": "#1e3a6e",
    },
    {
        "title": "Poison Control",
        "number": "1-800-222-1222",
        "description": "Poisoning and overdose emergencies",
        "icon": "⚠️",
        "color": "#f97316",
        "dark_bg": "#3b1a00",
        "icon_bg": "#7c2d12",
    },
    {
        "title": "Local Police",
        "number": "911",
        "description": "Security and safety emergencies",
        "icon": "🛡️",
        "color": "#a78bfa",
        "dark_bg": "#1e0b3b",
        "icon_bg": "#4c1d95",
    },
]

HEALTH_TIPS = [
    {
        "title": "Stay Calm",
        "icon": "❤️",
        "color": "#ef4444",
        "bg": "#1a0e0e",          # darkened to match BG_CARD family
        "content": "Take deep breaths and stay as calm as possible. This helps you think clearly.",
    },
    {
        "title": "Provide Clear Information",
        "icon": "📍",
        "color": "#f97316",
        "bg": "#1a1208",
        "content": (
            "When calling emergency services, clearly state your location, "
            "the nature of emergency, and number of people affected."
        ),
    },
    {
        "title": "Follow Instructions",
        "icon": "📋",
        "color": "#eab308",
        "bg": "#181508",
        "content": "Listen carefully to the dispatcher's instructions and follow them exactly.",
    },
    {
        "title": "Don't Hang Up",
        "icon": "📞",
        "color": BLUE,
        "bg": BG_CARD_ALT,
        "content": "Stay on the line until the dispatcher tells you it's okay to hang up.",
    },
]


# ─────────────────────────────────────────────
#  View
# ─────────────────────────────────────────────
class EmergencyView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_ROOT)
        self.controller = controller
        self._build_ui()

    # ══════════════════════════════════════════
    #  Layout skeleton
    # ══════════════════════════════════════════
    def _build_ui(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_main()

    # ══════════════════════════════════════════
    #  Sidebar  (mirrors MedicalRecordsView exactly)
    # ══════════════════════════════════════════
    def _build_sidebar(self):
        sb = tk.Frame(self, bg=BG_SIDEBAR, width=SB_W)
        sb.grid(row=0, column=0, sticky="ns")
        sb.grid_propagate(False)

        # ── Logo ──────────────────────────────
        logo = tk.Frame(sb, bg=BG_SIDEBAR)
        logo.pack(fill="x", padx=20, pady=(28, 24))

        dot = tk.Frame(logo, bg=BLUE, width=32, height=32)
        dot.pack(side="left")
        dot.pack_propagate(False)
        tk.Label(dot, text="♥",
                 font=_font(F_BRAND, 14, "bold"),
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
            ("⊞", "Dashboard",      "AdminDashboardView", False),
            ("▣", "Inventory",       "InventoryView",      False),
            ("⚕", "Medical Records", "MedicalRecordsView", False),
            ("📢", "Announcements",  "AnnouncementsView",  False),
            ("📖", "First Aid",      "FirstAidView",       False),
            ("📞", "Emergency",      "EmergencyView",      True),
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
    #  Main (scrollable)  — logic unchanged
    # ══════════════════════════════════════════
    def _build_main(self):
        outer = tk.Frame(self, bg=BG_MAIN)
        outer.grid(row=0, column=1, sticky="nsew")
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)

        canvas = tk.Canvas(outer, bg=BG_MAIN, highlightthickness=0)
        vsb = tk.Scrollbar(outer, orient="vertical", command=canvas.yview,
                           bg=BG_CARD_ALT, troughcolor=BG_MAIN)
        canvas.configure(yscrollcommand=vsb.set)

        canvas.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        content = tk.Frame(canvas, bg=BG_MAIN)
        win = canvas.create_window((0, 0), window=content, anchor="nw")

        content.bind("<Configure>",
                     lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",
                    lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units"))

        self._build_header(content)
        self._build_notice(content)
        self._build_contact_cards(content)
        self._build_tips(content)
        self._build_health_center_info(content)

    # ══════════════════════════════════════════
    #  Header  (breadcrumb + title — matches MedicalRecordsView topbar)
    # ══════════════════════════════════════════
    def _build_header(self, parent):
        bar = tk.Frame(parent, bg=BG_MAIN)
        bar.pack(fill="x", padx=32, pady=(28, 0))
        bar.columnconfigure(0, weight=1)

        left = tk.Frame(bar, bg=BG_MAIN)
        left.grid(row=0, column=0, sticky="w")

        # Breadcrumb pill
        crumb = tk.Frame(left, bg=BLUE_GLOW)
        crumb.pack(anchor="w", pady=(0, 8))
        tk.Label(crumb, text="📞  Emergency Contacts",
                 font=_font(F_BODY, 8, "bold"),
                 bg=BLUE_GLOW, fg=BLUE,
                 padx=10, pady=4).pack()

        tk.Label(left, text="Emergency Contacts",
                 font=_font(F_BRAND, 22, "bold"),
                 bg=BG_MAIN, fg=TXT_HI).pack(anchor="w")
        tk.Label(left, text="One-tap emergency assistance for your barangay",
                 font=_font(F_BODY, 9),
                 bg=BG_MAIN, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))

        # User info card (right)
        user_card = tk.Frame(bar, bg=BG_CARD,
                             highlightbackground=BORDER_DIM,
                             highlightthickness=1)
        user_card.grid(row=0, column=1, sticky="e")
        inner = tk.Frame(user_card, bg=BG_CARD)
        inner.pack(padx=14, pady=10)
        tk.Label(inner, text=(get_user_role() or "admin").capitalize(),
                 font=_font(F_BODY, 9, "bold"),
                 bg=BG_CARD, fg=TXT_HI).pack(anchor="e")
        tk.Label(inner, text=get_email() or "",
                 font=_font(F_BODY, 8),
                 bg=BG_CARD, fg=TXT_MUTED).pack(anchor="e")

    # ══════════════════════════════════════════
    #  Notice banner  (logic unchanged, styled uniformly)
    # ══════════════════════════════════════════
    def _build_notice(self, parent):
        # Dark red alert toned to match the BG_ROOT family
        NOTICE_BG     = "#1e0c0c"
        NOTICE_BORDER = RED_DK
        NOTICE_TEXT   = "#f9a8a8"

        box = tk.Frame(parent, bg=NOTICE_BG,
                       highlightbackground=NOTICE_BORDER,
                       highlightthickness=1)
        box.pack(fill="x", padx=32, pady=(18, 18))

        tk.Label(
            box,
            text=(
                "⚠  Important: In case of life-threatening emergency, call 911 immediately. "
                "This feature provides quick access to emergency numbers but should not delay critical care."
            ),
            font=_font(F_BODY, 9),
            bg=NOTICE_BG, fg=NOTICE_TEXT,
            wraplength=720, justify="left",
            padx=16, pady=12,
        ).pack(anchor="w")

    # ══════════════════════════════════════════
    #  Emergency contact cards  (logic unchanged)
    # ══════════════════════════════════════════
    def _build_contact_cards(self, parent):
        grid = tk.Frame(parent, bg=BG_MAIN)
        grid.pack(fill="x", padx=32, pady=(0, 18))
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        for idx, contact in enumerate(EMERGENCY_CONTACTS):
            self._contact_card(grid, contact, idx // 2, idx % 2)

    def _contact_card(self, parent, contact, row, col):
        card = tk.Frame(parent, bg=BG_CARD,
                        highlightbackground=BORDER_DIM,
                        highlightthickness=1)
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        # Colored top accent bar
        tk.Frame(card, bg=contact["color"], height=3).pack(fill="x")

        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(fill="both", expand=True, padx=18, pady=16)

        # Icon + title row
        top = tk.Frame(inner, bg=BG_CARD)
        top.pack(fill="x", pady=(0, 10))

        icon_pill = tk.Frame(top, bg=contact["icon_bg"])
        icon_pill.pack(side="left", padx=(0, 14))
        tk.Label(icon_pill, text=contact["icon"],
                 font=_font(F_BODY, 22),
                 bg=contact["icon_bg"], fg="white",
                 width=3, pady=8).pack()

        title_frame = tk.Frame(top, bg=BG_CARD)
        title_frame.pack(side="left", fill="x", expand=True)
        tk.Label(title_frame, text=contact["title"],
                 font=_font(F_BODY, 11, "bold"),
                 bg=BG_CARD, fg=TXT_HI,
                 anchor="w").pack(anchor="w")
        tk.Label(title_frame, text=contact["number"],
                 font=_font(F_BRAND, 17, "bold"),
                 bg=BG_CARD, fg=contact["color"],
                 anchor="w").pack(anchor="w")

        tk.Label(inner, text=contact["description"],
                 font=_font(F_BODY, 9),
                 bg=BG_CARD, fg=TXT_MUTED,
                 anchor="w", wraplength=240).pack(anchor="w", pady=(0, 14))

        # Separator
        tk.Frame(inner, bg=BORDER_DIM, height=1).pack(fill="x", pady=(0, 12))

        # Call button
        btn = tk.Button(
            inner,
            text=f"📞  Call Now  —  {contact['number']}",
            font=_font(F_BODY, 9, "bold"),
            bg=contact["color"], fg="white",
            relief="flat", pady=10,
            cursor="hand2",
            activebackground=contact["color"],
            activeforeground="white",
            command=lambda c=contact: self._handle_call(c["number"], c["title"]),
        )
        btn.pack(fill="x")
        btn.bind("<Enter>", lambda e, b=btn, c=contact: b.config(bg=self._darken(c["color"])))
        btn.bind("<Leave>", lambda e, b=btn, c=contact: b.config(bg=c["color"]))

    def _darken(self, hex_color):
        try:
            r = max(0, int(hex_color[1:3], 16) - 30)
            g = max(0, int(hex_color[3:5], 16) - 30)
            b = max(0, int(hex_color[5:7], 16) - 30)
            return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return hex_color

    def _handle_call(self, number, service):
        confirmed = messagebox.askyesno(
            "Confirm Call",
            f"Are you sure you want to call {service} at {number}?\n\n"
            "This will initiate an emergency call.",
        )
        if confirmed:
            messagebox.showinfo(
                "Calling...",
                f"📞 Initiating call to {service}\nNumber: {number}\n\n"
                f"On a real device this would dial {number} automatically.",
            )

    # ══════════════════════════════════════════
    #  Health tips  (logic unchanged)
    # ══════════════════════════════════════════
    def _build_tips(self, parent):
        card = tk.Frame(parent, bg=BG_CARD,
                        highlightbackground=BORDER_DIM,
                        highlightthickness=1)
        card.pack(fill="x", padx=32, pady=(0, 18))

        tk.Frame(card, bg=BLUE, height=3).pack(fill="x")

        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(fill="x", padx=20, pady=18)

        tk.Label(inner, text="❤️  Quick Health Tips for Emergencies",
                 font=_font(F_BRAND, 13, "bold"),
                 bg=BG_CARD, fg=TXT_HI).pack(anchor="w")
        tk.Label(inner, text="Important information before help arrives",
                 font=_font(F_BODY, 8),
                 bg=BG_CARD, fg=TXT_MUTED).pack(anchor="w", pady=(2, 14))

        for tip in HEALTH_TIPS:
            self._tip_item(inner, tip)

    def _tip_item(self, parent, tip):
        row = tk.Frame(parent, bg=tip["bg"])
        row.pack(fill="x", pady=(0, 8))

        tk.Frame(row, bg=tip["color"], width=4).pack(side="left", fill="y")

        content = tk.Frame(row, bg=tip["bg"])
        content.pack(side="left", fill="x", expand=True, padx=14, pady=12)

        tk.Label(content,
                 text=f"{tip['icon']}  {tip['title']}",
                 font=_font(F_BODY, 10, "bold"),
                 bg=tip["bg"], fg=TXT_HI,
                 anchor="w").pack(anchor="w")
        tk.Label(content,
                 text=tip["content"],
                 font=_font(F_BODY, 9),
                 bg=tip["bg"], fg=TXT_MUTED,
                 anchor="w", justify="left", wraplength=660).pack(anchor="w", pady=(4, 0))

    # ══════════════════════════════════════════
    #  Health center info  (logic unchanged)
    # ══════════════════════════════════════════
    def _build_health_center_info(self, parent):
        card = tk.Frame(parent, bg=BG_CARD,
                        highlightbackground=BLUE,
                        highlightthickness=1)
        card.pack(fill="x", padx=32, pady=(0, 28))

        tk.Frame(card, bg=BLUE, height=4).pack(fill="x")

        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(fill="x", padx=22, pady=20)

        # Title row
        title_row = tk.Frame(inner, bg=BG_CARD)
        title_row.pack(fill="x", pady=(0, 16))

        icon_pill = tk.Frame(title_row, bg=BLUE_GLOW)
        icon_pill.pack(side="left", padx=(0, 14))
        tk.Label(icon_pill, text="🏥",
                 font=_font(F_BODY, 22),
                 bg=BLUE_GLOW, width=3, pady=8).pack()

        tk.Label(title_row, text="Health Center Information",
                 font=_font(F_BRAND, 13, "bold"),
                 bg=BG_CARD, fg=TXT_HI).pack(side="left", anchor="w")

        tk.Frame(inner, bg=BORDER_DIM, height=1).pack(fill="x", pady=(0, 14))

        # Info rows  (logic unchanged)
        def info_row(label, value, value_font=None):
            wrap = tk.Frame(inner, bg=BG_CARD_ALT)
            wrap.pack(fill="x", pady=4)
            tk.Frame(wrap, bg=BLUE, width=4).pack(side="left", fill="y")
            texts = tk.Frame(wrap, bg=BG_CARD_ALT)
            texts.pack(side="left", fill="x", expand=True, padx=14, pady=10)
            tk.Label(texts, text=label,
                     font=_font(F_BODY, 8, "bold"),
                     bg=BG_CARD_ALT, fg=TXT_DIM,
                     anchor="w").pack(anchor="w")
            tk.Label(texts, text=value,
                     font=value_font or _font(F_BODY, 11),
                     bg=BG_CARD_ALT, fg=TXT_HI,
                     anchor="w").pack(anchor="w")

        info_row("ADDRESS", "123 Community Health Drive, Medical District")
        info_row("OPERATING HOURS",
                 "Mon – Fri: 7:00 AM – 8:00 PM     |     Sat – Sun: 8:00 AM – 6:00 PM")
        info_row("EMERGENCY HOTLINE", "(555) 123-4567",
                 value_font=_font(F_BRAND, 18, "bold"))
