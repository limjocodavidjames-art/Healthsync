import tkinter as tk


# ─────────────────────────────────────────────
#  Shared design tokens  (matches all other views)
# ─────────────────────────────────────────────
BG_ROOT     = "#080e18"
BG_SIDEBAR  = "#0c1420"
BG_MAIN     = "#0e1825"
BG_CARD     = "#111e2e"
BG_CARD_ALT = "#162234"

BLUE        = "#2d7ff9"
BLUE_DK     = "#1d6fe8"
BLUE_GLOW   = "#1a4a8a"
GREEN       = "#10b981"
RED         = "#f44e4e"
YELLOW      = "#f59e0b"
PURPLE      = "#8b5cf6"
TEAL        = "#0ea5a0"

TXT_HI      = "#e8f0fe"
TXT_BODY    = "#a8bbd4"
TXT_MUTED   = "#5a7898"
TXT_DIM     = "#3a5570"

BORDER_DIM  = "#162032"
BORDER_MED  = "#1d3050"

F_BRAND = ("Trebuchet MS", "Helvetica", "Arial")
F_BODY  = ("Segoe UI",     "Helvetica", "Arial")


def _font(family, size, *modifiers):
    if isinstance(family, (tuple, list)):
        family = family[0]
    return (family, size) + tuple(modifiers)


class LandingView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_ROOT)
        self.controller = controller
        self._build()

    def _build(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        # Scrollable canvas so all content is always reachable
        canvas = tk.Canvas(self, bg=BG_ROOT, highlightthickness=0)
        vsb = tk.Scrollbar(self, orient="vertical", command=canvas.yview,
                           bg=BG_CARD_ALT, troughcolor=BG_ROOT)
        canvas.configure(yscrollcommand=vsb.set)
        canvas.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        page = tk.Frame(canvas, bg=BG_ROOT)
        page.columnconfigure(0, weight=1)
        win_id = canvas.create_window((0, 0), window=page, anchor="nw")

        page.bind("<Configure>",
                  lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",
                    lambda e: canvas.itemconfig(win_id, width=e.width))
        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units"))

        self._build_navbar(page)
        self._build_hero(page)
        self._build_features(page)

    # ── Navbar ────────────────────────────────
    def _build_navbar(self, page):
        nav = tk.Frame(page, bg=BG_ROOT, height=64)
        nav.pack(fill="x")
        nav.pack_propagate(False)

        logo_frame = tk.Frame(nav, bg=BG_ROOT)
        logo_frame.place(relx=0.5, rely=0.5, anchor="center")

        dot = tk.Frame(logo_frame, bg=BLUE, width=28, height=28)
        dot.pack(side="left")
        dot.pack_propagate(False)
        tk.Label(dot, text="♥",
                 font=_font(F_BRAND, 13, "bold"),
                 bg=BLUE, fg=TXT_HI).place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(logo_frame, text="HealthSync",
                 font=_font(F_BRAND, 13, "bold"),
                 fg=TXT_HI, bg=BG_ROOT).pack(side="left", padx=(10, 0))

        tk.Frame(page, bg=BORDER_DIM, height=1).pack(fill="x")

    # ── Hero ──────────────────────────────────
    def _build_hero(self, page):
        hero = tk.Frame(page, bg=BG_ROOT)
        hero.pack(fill="x", pady=(60, 60))

        inner = tk.Frame(hero, bg=BG_ROOT)
        inner.pack(anchor="center")

        crumb = tk.Frame(inner, bg=BLUE_GLOW)
        crumb.pack(pady=(0, 20))
        tk.Label(crumb,
                 text="  🏥  Barangay Health Management  ",
                 font=_font(F_BODY, 9),
                 fg=BLUE, bg=BLUE_GLOW,
                 pady=4).pack()

        tk.Label(inner,
                 text="Community Health\nMonitoring System",
                 font=_font(F_BRAND, 34, "bold"),
                 fg=TXT_HI, bg=BG_ROOT,
                 justify="center").pack()

        tk.Frame(inner, bg=BLUE, height=3, width=60).pack(pady=12)

        tk.Label(inner,
                 text="Empowering barangays with digital tools for rapid emergency\n"
                      "response, health education, and real-time community health updates.",
                 font=_font(F_BODY, 11),
                 fg=TXT_BODY, bg=BG_ROOT,
                 justify="center").pack(pady=(0, 28))

        cta_frame = tk.Frame(inner, bg=BG_ROOT)
        cta_frame.pack()

        get_started = tk.Button(
            cta_frame, text="Get Started →",
            font=_font(F_BODY, 11, "bold"),
            bg=BLUE, fg="white",
            relief="flat", padx=24, pady=10,
            cursor="hand2",
            command=lambda: self.controller.show_frame("RegisterView"),
        )
        get_started.pack(side="left", padx=(0, 12))
        get_started.bind("<Enter>", lambda e: get_started.config(bg=BLUE_DK))
        get_started.bind("<Leave>", lambda e: get_started.config(bg=BLUE))

        login_cta = tk.Button(
            cta_frame, text="Login to Dashboard",
            font=_font(F_BODY, 11),
            bg=BG_CARD, fg=TXT_MUTED,
            relief="flat", padx=24, pady=10,
            cursor="hand2",
            command=lambda: self.controller.show_frame("LoginView"),
        )
        login_cta.pack(side="left")
        login_cta.bind("<Enter>", lambda e: login_cta.config(fg=TXT_HI, bg=BG_CARD_ALT))
        login_cta.bind("<Leave>", lambda e: login_cta.config(fg=TXT_MUTED, bg=BG_CARD))

    # ── Features ──────────────────────────────
    def _build_features(self, page):
        section = tk.Frame(page, bg=BG_MAIN)
        section.pack(fill="x")
        section.columnconfigure(0, weight=1)

        hdr = tk.Frame(section, bg=BG_MAIN)
        hdr.pack(pady=(32, 4))

        tk.Label(hdr, text="Our Key Features",
                 font=_font(F_BRAND, 18, "bold"),
                 fg=TXT_HI, bg=BG_MAIN).pack()
        tk.Label(hdr,
                 text="Built to improve community health and emergency response",
                 font=_font(F_BODY, 10),
                 fg=TXT_DIM, bg=BG_MAIN).pack(pady=(4, 0))

        features = [
            ("📖", "First Aid Guides", "Learn proper first aid procedures.", BLUE),
            ("📞", "Emergency Call",   "Instant emergency contact.",         RED),
            ("📢", "Announcements",    "Barangay updates & alerts.",         YELLOW),
            ("📦", "Inventory",        "Monitor medical supplies.",          GREEN),
            ("⚕",  "Medical Records", "Secure patient data.",               PURPLE),
        ]

        # 6-col grid: top row cols 0,2,4 | bottom row cols 1,3
        # → 3 cards on top, 2 cards centered below
        grid = tk.Frame(section, bg=BG_MAIN)
        grid.pack(pady=(20, 40), padx=40, fill="x")
        for c in range(6):
            grid.columnconfigure(c, weight=1)

        positions = [(0, 0), (0, 2), (0, 4), (1, 1), (1, 3)]
        for (row_idx, col_idx), feat in zip(positions, features):
            card = tk.Frame(grid, bg=BG_CARD,
                            highlightbackground=BORDER_DIM,
                            highlightthickness=1)
            card.grid(row=row_idx, column=col_idx, columnspan=2,
                      padx=10, pady=10, sticky="ew")
            self._make_card(card, *feat)

    def _make_card(self, card, icon, title, desc, accent):
        tk.Frame(card, bg=accent, height=3).pack(fill="x")

        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(padx=20, pady=16, fill="x")

        tk.Label(inner, text=icon,
                 font=_font(F_BODY, 24),
                 bg=BG_CARD, fg=accent).pack(anchor="w")
        tk.Label(inner, text=title,
                 font=_font(F_BODY, 11, "bold"),
                 fg=TXT_HI, bg=BG_CARD).pack(anchor="w", pady=(8, 2))
        tk.Label(inner, text=desc,
                 font=_font(F_BODY, 9),
                 fg=TXT_MUTED, bg=BG_CARD).pack(anchor="w")

        def _enter(e, c=card, a=accent):
            c.config(highlightbackground=a)
        def _leave(e, c=card):
            c.config(highlightbackground=BORDER_DIM)
        card.bind("<Enter>", _enter)
        card.bind("<Leave>", _leave)
        for child in card.winfo_children():
            child.bind("<Enter>", _enter)
            child.bind("<Leave>", _leave)