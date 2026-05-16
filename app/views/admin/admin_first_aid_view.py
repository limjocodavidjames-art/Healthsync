import tkinter as tk
from tkinter import messagebox, ttk

from app.controllers.auth_controller import (
    get_email,
    get_user_role,
    clear_session,
)

# ─────────────────────────────────────────────
#  Design tokens  — unified HealthSync palette
# ─────────────────────────────────────────────
BG_ROOT     = "#080e18"
BG_SIDEBAR  = "#0c1420"
BG_MAIN     = "#0e1825"
BG_CARD     = "#111e2e"
BG_CARD_ALT = "#162234"
BG_INPUT    = "#0d1a28"

BLUE        = "#2d7ff9"
BLUE_DK     = "#1d6fe8"
BLUE_GLOW   = "#1a4a8a"
TEAL        = "#0ea5a0"
GREEN       = "#10b981"
GREEN_DK    = "#059669"
RED         = "#f44e4e"
RED_DK      = "#d93f3f"
AMBER       = "#f59e0b"
AMBER_BG    = "#1e1400"

TXT_HI      = "#e8f0fe"
TXT_BODY    = "#a8bbd4"
TXT_MUTED   = "#5a7898"
TXT_DIM     = "#3a5570"

BORDER_DIM  = "#162032"
BORDER_MED  = "#1d3050"
BORDER_HI   = "#2a4a70"

SB_W = 220

F_BRAND = ("Trebuchet MS", "Helvetica", "Arial")
F_BODY  = ("Segoe UI",     "Helvetica", "Arial")


def _font(families, size, *rest):
    if isinstance(families, str):
        families = (families,)
    return (families[0], size) + tuple(rest)


# ─────────────────────────────────────────────
#  Severity mapping  (unchanged logic)
# ─────────────────────────────────────────────
SEVERITY_COLORS = {
    "critical": RED,
    "moderate": AMBER,
}
SEVERITY_BG = {
    "critical": "#1a0808",
    "moderate": "#1a1000",
}
ICON_BG = {
    "critical": "#2a0e0e",
    "moderate": "#1e1400",
}

# ─────────────────────────────────────────────
#  Guide data  (completely unchanged)
# ─────────────────────────────────────────────
GUIDES = [
    {
        "title": "CPR (Cardiopulmonary Resuscitation)",
        "icon": "❤️",
        "category": "Emergency",
        "severity": "critical",
        "search": "cpr cardiopulmonary resuscitation emergency critical heart",
        "steps": [
            "Check for responsiveness. Tap the person's shoulder and shout 'Are you okay?'",
            "Call 911 immediately if unresponsive. Put your phone on speaker if alone.",
            "Position the person on their back on a firm surface. Kneel beside them.",
            "Place the heel of one hand on the center of the chest, between the nipples.",
            "Place your other hand on top and interlock fingers. Keep arms straight.",
            "Push hard and fast at least 2 inches deep at 100-120 compressions per minute.",
            "After 30 compressions, give 2 rescue breaths if trained. Tilt head back, lift chin, pinch nose.",
            "Continue cycles of 30 compressions and 2 breaths until help arrives or person recovers.",
        ],
        "warnings": [
            "Do not stop CPR until professional help arrives or the person shows signs of life.",
            "Push hard enough: Compressions should be at least 2 inches deep for adults.",
            "Minimize interruptions: Try not to stop compressions for more than 10 seconds.",
            "Use AED if available: Automated External Defibrillator can significantly improve survival chances.",
        ],
    },
    {
        "title": "Choking Relief (Heimlich Maneuver)",
        "icon": "✋",
        "category": "Emergency",
        "severity": "critical",
        "search": "choking heimlich maneuver emergency critical airway",
        "steps": [
            "Ask 'Are you choking?' If they can't speak or cough, begin Heimlich maneuver.",
            "Stand behind the person and wrap your arms around their waist.",
            "Make a fist with one hand and place it just above the person's navel.",
            "Grasp your fist with your other hand and press with quick, upward thrusts.",
            "Perform 5 abdominal thrusts. Check if object is expelled.",
            "Repeat cycles of 5 thrusts until object is dislodged or person becomes unconscious.",
            "If person becomes unconscious, lower them to the ground and begin CPR.",
        ],
        "warnings": [
            "Call 911 immediately if choking cannot be relieved.",
            "Modified technique for pregnant/obese: Place hands at base of breastbone instead of abdomen.",
            "For infants: Use back blows and chest thrusts, NOT abdominal thrusts.",
            "Seek medical attention even after successful relief as internal injuries may occur.",
        ],
    },
    {
        "title": "Severe Bleeding Control",
        "icon": "🩸",
        "category": "Injury",
        "severity": "critical",
        "search": "bleeding severe injury critical wound hemorrhage",
        "steps": [
            "Call 911 immediately for severe bleeding.",
            "Wear gloves if available to protect yourself from bloodborne pathogens.",
            "Have the person lie down and elevate the injured area above the heart if possible.",
            "Remove any obvious debris from the wound, but don't remove embedded objects.",
            "Apply firm, direct pressure to the wound using a clean cloth or bandage.",
            "Maintain pressure for at least 10-15 minutes without checking if bleeding has stopped.",
            "If blood soaks through, add more cloth on top and continue pressure. Don't remove the first cloth.",
            "Once bleeding slows, apply a pressure bandage and keep the area elevated.",
        ],
        "warnings": [
            "Never remove embedded objects from wounds as this may cause more bleeding.",
            "Tourniquets: Only use as last resort for life-threatening limb bleeding.",
            "Watch for shock: Pale skin, rapid pulse, shallow breathing, confusion.",
            "Wash hands thoroughly after providing first aid to prevent infection.",
        ],
    },
    {
        "title": "Burns Treatment",
        "icon": "🔥",
        "category": "Injury",
        "severity": "moderate",
        "search": "burns injury moderate fire heat thermal",
        "steps": [
            "Remove the person from the source of the burn immediately.",
            "For minor burns, cool with cool (not cold) running water for 10-20 minutes.",
            "Remove jewelry, belts, and tight clothing before swelling begins.",
            "Do not break blisters. If they break, gently clean with mild soap and water.",
            "Apply antibiotic ointment to prevent infection.",
            "Cover the burn with a sterile, non-stick bandage or clean cloth.",
            "Take over-the-counter pain reliever if needed (ibuprofen or acetaminophen).",
            "For severe burns (deep, larger than 3 inches, or on face/joints), seek immediate medical care.",
        ],
        "warnings": [
            "Never apply ice directly to burns as it can cause further tissue damage.",
            "Don't use butter, oil, or ointments on severe burns before medical evaluation.",
            "Third-degree burns: Don't remove stuck clothing. Cover with cool, moist cloth.",
            "Watch for infection: Increased pain, redness, swelling, or pus requires medical attention.",
        ],
    },
    {
        "title": "High Fever Management",
        "icon": "🌡️",
        "category": "Illness",
        "severity": "moderate",
        "search": "fever high temperature illness moderate sick",
        "steps": [
            "Take temperature accurately. Fever is 100.4°F (38°C) or higher.",
            "Give appropriate dose of fever reducer (acetaminophen or ibuprofen) based on age and weight.",
            "Remove excess clothing and blankets. Dress in light, breathable clothing.",
            "Encourage drinking plenty of fluids (water, clear broth, ice pops).",
            "Rest in a comfortable, cool room. Use a fan if needed.",
            "Apply cool, damp washcloth to forehead and back of neck.",
            "Take lukewarm (not cold) bath or sponge bath if fever is very high.",
            "Monitor temperature every 2-4 hours and watch for other symptoms.",
        ],
        "warnings": [
            "Seek immediate care if: Fever above 103°F (39.4°C), lasts more than 3 days, or has severe symptoms.",
            "For infants under 3 months: Any fever requires immediate medical attention.",
            "Warning signs: Seizures, severe headache, stiff neck, difficulty breathing, persistent vomiting, or rash.",
            "Never give aspirin to children under 18 due to risk of Reye's syndrome.",
        ],
    },
    {
        "title": "Poisoning Response",
        "icon": "☠️",
        "category": "Emergency",
        "severity": "critical",
        "search": "poisoning emergency critical toxic substance ingestion",
        "steps": [
            "Call Poison Control immediately at 1-800-222-1222 or 911 for severe symptoms.",
            "Try to identify what was ingested/inhaled and how much.",
            "If person is unconscious, having seizures, or not breathing, call 911 immediately.",
            "For skin contact: Remove contaminated clothing and rinse skin with water for 15-20 minutes.",
            "For eye contact: Flush eyes with lukewarm water for 15-20 minutes.",
            "For inhalation: Move person to fresh air immediately.",
            "Save container, label, or sample of substance for medical personnel.",
            "Follow Poison Control or emergency services instructions exactly.",
        ],
        "warnings": [
            "Never induce vomiting unless specifically instructed by Poison Control or medical personnel.",
            "Don't give activated charcoal without professional guidance.",
            "Don't try home remedies like milk or oil without medical advice.",
            "Time is critical: Quick action and professional guidance can save lives.",
        ],
    },
    {
        "title": "Fracture (Broken Bone) Care",
        "icon": "🦴",
        "category": "Injury",
        "severity": "moderate",
        "search": "fracture broken bone injury moderate orthopedic",
        "steps": [
            "Call 911 for severe fractures, especially if bone protrudes or spine/neck may be injured.",
            "Don't try to realign the bone. Keep the injured area as still as possible.",
            "Stop any bleeding by applying firm pressure with clean cloth.",
            "Apply ice packs wrapped in cloth to reduce swelling and pain (20 min on, 20 off).",
            "Immobilize the injured area using splints or padding. Include joints above and below fracture.",
            "For splinting, use rigid materials (cardboard, wood, rolled newspaper) padded with cloth.",
            "Secure splint with bandages or tape, but not too tight to restrict blood flow.",
            "Elevate the injured limb if possible to reduce swelling.",
        ],
        "warnings": [
            "Don't move the person if you suspect neck or back injury. Wait for emergency services.",
            "Check circulation: Ensure fingers/toes below injury remain warm, pink, and can move.",
            "Shock signs: Watch for pale skin, rapid pulse, confusion. Keep person warm and calm.",
            "All suspected fractures need medical evaluation and X-rays for proper treatment.",
        ],
    },
]


# ─────────────────────────────────────────────
#  View
# ─────────────────────────────────────────────
class FirstAidView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_ROOT)
        self.controller = controller
        self._guide_widgets = []
        self._build_ui()

    def _build_ui(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_main()

    # ── Sidebar ──────────────────────────────────────────────────────────
    def _build_sidebar(self):
        sb = tk.Frame(self, bg=BG_SIDEBAR, width=SB_W)
        sb.grid(row=0, column=0, sticky="ns")
        sb.grid_propagate(False)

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

        tk.Frame(sb, bg=BORDER_DIM, height=1).pack(fill="x", padx=16, pady=(0, 10))

        tk.Label(sb, text="NAVIGATION",
                 font=_font(F_BODY, 7, "bold"),
                 bg=BG_SIDEBAR, fg=TXT_DIM,
                 anchor="w", padx=20).pack(fill="x", pady=(8, 4))

        nav_items = [
            ("⊞", "Dashboard",       "AdminDashboardView", False),
            ("▣", "Inventory",        "InventoryView",      False),
            ("⚕", "Medical Records",  "MedicalRecordsView", False),
            ("📢", "Announcements",   "AnnouncementsView",  False),
            ("📖", "First Aid",       "FirstAidView",       True),
            ("📞", "Emergency",       "EmergencyView",      False),
        ]
        for icon, label, fname, active in nav_items:
            self._nav_row(sb, icon, label, fname, active)

        spacer = tk.Frame(sb, bg=BG_SIDEBAR)
        spacer.pack(fill="both", expand=True)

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
                 width=3, anchor="center", pady=11).pack(side="left")
        tk.Label(row, text=label,
                 font=_font(F_BODY, 9, "bold" if active else "normal"),
                 bg=bg, fg=fg,
                 anchor="w", pady=11).pack(side="left", fill="x", expand=True)

        if active:
            tk.Label(row, text="●",
                     font=_font(F_BODY, 6),
                     bg=bg, fg=BLUE, padx=10).pack(side="right")
        else:
            def enter(e, r=row):
                r.config(bg=BG_CARD)
                for c in r.winfo_children(): c.config(bg=BG_CARD)
            def leave(e, r=row):
                r.config(bg=BG_SIDEBAR)
                for c in r.winfo_children(): c.config(bg=BG_SIDEBAR)
            row.bind("<Enter>",    enter)
            row.bind("<Leave>",    leave)
            row.bind("<Button-1>", lambda e, fn=frame_name: self.controller.show_frame(fn))
            for ch in row.winfo_children():
                ch.bind("<Enter>",    enter)
                ch.bind("<Leave>",    leave)
                ch.bind("<Button-1>", lambda e, fn=frame_name: self.controller.show_frame(fn))

    def _handle_logout(self):
        if messagebox.askokcancel("Logout", "Are you sure you want to logout?"):
            clear_session()
            self.controller.current_user = None
            self.controller.show_frame("LandingView")

    # ── Main ─────────────────────────────────────────────────────────────
    def _build_main(self):
        main = tk.Frame(self, bg=BG_MAIN)
        main.grid(row=0, column=1, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(3, weight=1)

        self._build_topbar(main)
        self._build_disclaimer(main)
        self._build_search(main)
        self._build_guides_scroll(main)

    # ── Top bar ───────────────────────────────────────────────────────────
    def _build_topbar(self, parent):
        bar = tk.Frame(parent, bg=BG_MAIN)
        bar.grid(row=0, column=0, sticky="ew", padx=32, pady=(28, 0))
        bar.columnconfigure(0, weight=1)

        left = tk.Frame(bar, bg=BG_MAIN)
        left.grid(row=0, column=0, sticky="w")

        crumb = tk.Frame(left, bg=BLUE_GLOW)
        crumb.pack(anchor="w", pady=(0, 8))
        tk.Label(crumb, text="📖  First Aid Guides",
                 font=_font(F_BODY, 8, "bold"),
                 bg=BLUE_GLOW, fg=BLUE,
                 padx=10, pady=4).pack()

        tk.Label(left, text="First Aid Guides",
                 font=_font(F_BRAND, 22, "bold"),
                 bg=BG_MAIN, fg=TXT_HI).pack(anchor="w")
        tk.Label(left, text="Emergency procedures and medical guidelines for your barangay",
                 font=_font(F_BODY, 9),
                 bg=BG_MAIN, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))



    # ── Disclaimer banner ──────────────────────────────────────────────────
    def _build_disclaimer(self, parent):
        box = tk.Frame(parent, bg="#1a0808",
                       highlightbackground=RED_DK,
                       highlightthickness=1)
        box.grid(row=1, column=0, sticky="ew", padx=32, pady=(18, 0))

        # Red top accent stripe
        tk.Frame(box, bg=RED, height=3).pack(fill="x")

        inner = tk.Frame(box, bg="#1a0808")
        inner.pack(fill="x", padx=16, pady=12)

        top = tk.Frame(inner, bg="#1a0808")
        top.pack(fill="x")
        tk.Label(top, text="⚠",
                 font=_font(F_BODY, 12),
                 bg="#1a0808", fg=RED).pack(side="left", padx=(0, 8))
        tk.Label(top, text="Emergency Disclaimer",
                 font=_font(F_BODY, 10, "bold"),
                 bg="#1a0808", fg=RED).pack(side="left")

        tk.Label(
            inner,
            text=(
                "These guides are for reference only. In a serious emergency, always call "
                "emergency services (911 or your local number) immediately. First aid should "
                "only be administered by trained individuals when possible."
            ),
            font=_font(F_BODY, 9),
            bg="#1a0808", fg="#f8a0a0",
            wraplength=720, justify="left",
        ).pack(anchor="w", pady=(6, 0))

    # ── Search box ─────────────────────────────────────────────────────────
    def _build_search(self, parent):
        box = tk.Frame(parent, bg=BG_CARD,
                       highlightbackground=BORDER_DIM,
                       highlightthickness=1)
        box.grid(row=2, column=0, sticky="ew", padx=32, pady=(14, 14))

        inner = tk.Frame(box, bg=BG_CARD)
        inner.pack(fill="x", padx=18, pady=14)

        tk.Label(inner, text="Search Guides",
                 font=_font(F_BRAND, 11, "bold"),
                 bg=BG_CARD, fg=TXT_HI).pack(anchor="w")
        tk.Label(inner, text="Find the right first aid procedure quickly",
                 font=_font(F_BODY, 8),
                 bg=BG_CARD, fg=TXT_MUTED).pack(anchor="w", pady=(2, 10))

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._filter_guides())

        search_wrap = tk.Frame(inner, bg=BG_INPUT,
                               highlightbackground=BORDER_MED,
                               highlightthickness=1)
        search_wrap.pack(fill="x")
        search_wrap.columnconfigure(1, weight=1)

        tk.Label(search_wrap, text="🔍",
                 font=_font(F_BODY, 10),
                 bg=BG_INPUT, fg=TXT_MUTED,
                 padx=10).grid(row=0, column=0)

        _PLACEHOLDER = "Search first aid procedures…"
        search_e = tk.Entry(search_wrap, textvariable=self.search_var,
                            font=_font(F_BODY, 10),
                            relief="flat", bd=0,
                            bg=BG_INPUT, fg=TXT_HI,
                            insertbackground=BLUE)
        search_e.insert(0, _PLACEHOLDER)
        search_e.config(fg=TXT_DIM)
        search_e.grid(row=0, column=1, sticky="ew", ipady=9, padx=(0, 12))

        def sf_in(e):
            if self.search_var.get() == _PLACEHOLDER:
                self.search_var.set("")
                search_e.config(fg=TXT_HI)
            search_wrap.config(highlightbackground=BLUE)

        def sf_out(e):
            if not self.search_var.get():
                self.search_var.set(_PLACEHOLDER)
                search_e.config(fg=TXT_DIM)
            search_wrap.config(highlightbackground=BORDER_MED)

        search_e.bind("<FocusIn>",  sf_in)
        search_e.bind("<FocusOut>", sf_out)

    # ── Scrollable guides area ──────────────────────────────────────────────
    def _build_guides_scroll(self, parent):
        outer = tk.Frame(parent, bg=BG_MAIN)
        outer.grid(row=3, column=0, sticky="nsew", padx=32, pady=(0, 28))
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)

        self._canvas = tk.Canvas(outer, bg=BG_MAIN, highlightthickness=0)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("HS.Vertical.TScrollbar",
                        background=BG_CARD_ALT,
                        troughcolor=BG_CARD,
                        arrowcolor=TXT_DIM,
                        borderwidth=0)
        vsb = ttk.Scrollbar(outer, orient="vertical", command=self._canvas.yview,
                            style="HS.Vertical.TScrollbar")
        self._canvas.configure(yscrollcommand=vsb.set)

        self._canvas.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        self._guides_frame = tk.Frame(self._canvas, bg=BG_MAIN)
        self._canvas_win = self._canvas.create_window(
            (0, 0), window=self._guides_frame, anchor="nw"
        )

        self._guides_frame.bind(
            "<Configure>",
            lambda e: self._canvas.configure(scrollregion=self._canvas.bbox("all")),
        )
        self._canvas.bind(
            "<Configure>",
            lambda e: self._canvas.itemconfig(self._canvas_win, width=e.width),
        )
        self._canvas.bind_all(
            "<MouseWheel>",
            lambda e: self._canvas.yview_scroll(-1 * (e.delta // 120), "units"),
        )

        self._no_results = tk.Label(
            self._guides_frame,
            text="🔍  No guides found. Try adjusting your search.",
            font=_font(F_BODY, 12),
            bg=BG_MAIN, fg=TXT_MUTED,
        )

        self._build_all_guide_cards()

    # ── Build all guide cards ────────────────────────────────────────────────
    def _build_all_guide_cards(self):
        self._guide_widgets.clear()
        for guide in GUIDES:
            card = self._guide_card(self._guides_frame, guide)
            card.pack(fill="x", pady=(0, 10))
            self._guide_widgets.append(
                (card, guide["search"] + " " + guide["title"].lower())
            )

    def _guide_card(self, parent, guide):
        severity  = guide["severity"]
        sev_color = SEVERITY_COLORS.get(severity, TXT_MUTED)
        sev_bg    = SEVERITY_BG.get(severity, BG_CARD_ALT)
        icon_bg   = ICON_BG.get(severity, BG_CARD_ALT)

        card = tk.Frame(parent, bg=BG_CARD,
                        highlightbackground=BORDER_DIM,
                        highlightthickness=1)

        # Coloured top stripe
        tk.Frame(card, bg=sev_color, height=3).pack(fill="x")

        # Card header
        hdr = tk.Frame(card, bg=BG_CARD)
        hdr.pack(fill="x", padx=18, pady=(14, 10))

        # Icon pill
        icon_pill = tk.Frame(hdr, bg=icon_bg)
        icon_pill.pack(side="left", padx=(0, 14))
        tk.Label(icon_pill, text=guide["icon"],
                 font=_font(F_BODY, 22),
                 bg=icon_bg, fg=TXT_HI,
                 width=3, pady=8).pack()

        title_frame = tk.Frame(hdr, bg=BG_CARD)
        title_frame.pack(side="left", fill="x", expand=True)

        tk.Label(title_frame, text=guide["title"],
                 font=_font(F_BRAND, 13, "bold"),
                 bg=BG_CARD, fg=TXT_HI,
                 anchor="w").pack(anchor="w")

        badges = tk.Frame(title_frame, bg=BG_CARD)
        badges.pack(anchor="w", pady=(5, 0))

        # Category badge
        cat_pill = tk.Frame(badges, bg=BG_CARD_ALT)
        cat_pill.pack(side="left", padx=(0, 6))
        tk.Label(cat_pill, text=guide["category"],
                 font=_font(F_BODY, 8, "bold"),
                 bg=BG_CARD_ALT, fg=TXT_MUTED,
                 padx=9, pady=3).pack()

        # Severity badge
        sev_pill = tk.Frame(badges, bg=sev_bg)
        sev_pill.pack(side="left")
        tk.Label(sev_pill, text=severity.upper(),
                 font=_font(F_BODY, 8, "bold"),
                 bg=sev_bg, fg=sev_color,
                 padx=9, pady=3).pack()

        # Expandable sections (logic unchanged)
        self._expandable_section(
            card,
            title="📋  Step-by-Step Instructions",
            items=guide["steps"],
            item_style="step",
        )
        self._expandable_section(
            card,
            title="⚠  Important Warnings",
            items=guide["warnings"],
            item_style="warning",
        )

        return card

    def _expandable_section(self, parent, title, items, item_style):
        section = tk.Frame(parent, bg=BG_CARD)
        section.pack(fill="x", padx=18, pady=(0, 6))

        tk.Frame(section, bg=BORDER_MED, height=1).pack(fill="x", pady=(8, 0))

        toggle_frame = tk.Frame(section, bg=BG_CARD)
        toggle_frame.pack(fill="x")

        arrow_var = tk.StringVar(value="▶")
        is_open   = tk.BooleanVar(value=False)
        content   = tk.Frame(section, bg=BG_CARD)

        for i, item_text in enumerate(items):
            if item_style == "step":
                item_bg  = BG_INPUT
                left_clr = BLUE
                prefix   = f"Step {i + 1}:  "
                fg_text  = TXT_HI
            else:
                item_bg  = AMBER_BG
                left_clr = AMBER
                prefix   = "⚠  "
                fg_text  = "#fde68a"

            row = tk.Frame(content, bg=BG_CARD)
            row.pack(fill="x", pady=3)

            tk.Frame(row, bg=left_clr, width=3).pack(side="left", fill="y")

            inner = tk.Frame(row, bg=item_bg)
            inner.pack(side="left", fill="x", expand=True)

            tk.Label(
                inner,
                text=prefix + item_text,
                font=_font(F_BODY, 10),
                bg=item_bg, fg=fg_text,
                anchor="w", justify="left",
                wraplength=620,
                padx=12, pady=9,
            ).pack(anchor="w", fill="x")

        def toggle():
            if is_open.get():
                content.pack_forget()
                arrow_var.set("▶")
                is_open.set(False)
            else:
                content.pack(fill="x", pady=(4, 8))
                arrow_var.set("▼")
                is_open.set(True)

        header_btn = tk.Frame(toggle_frame, bg=BG_CARD, cursor="hand2")
        header_btn.pack(fill="x")

        tk.Label(header_btn, text=title,
                 font=_font(F_BODY, 10, "bold"),
                 bg=BG_CARD, fg=TXT_HI,
                 anchor="w").pack(side="left", pady=10)

        arrow_lbl = tk.Label(header_btn, textvariable=arrow_var,
                             font=_font(F_BODY, 10),
                             bg=BG_CARD, fg=BLUE)
        arrow_lbl.pack(side="right", pady=10)

        header_btn.bind("<Button-1>", lambda e: toggle())
        for child in header_btn.winfo_children():
            child.bind("<Button-1>", lambda e: toggle())

        header_btn.bind("<Enter>",
                        lambda e: (header_btn.config(bg=BG_CARD_ALT),
                                   [c.config(bg=BG_CARD_ALT) for c in header_btn.winfo_children()]))
        header_btn.bind("<Leave>",
                        lambda e: (header_btn.config(bg=BG_CARD),
                                   [c.config(bg=BG_CARD) for c in header_btn.winfo_children()]))

    # ── Search filter  (logic unchanged) ────────────────────────────────────
    def _filter_guides(self):
        query = self.search_var.get().lower()
        if query in ("search first aid procedures…", ""):
            query = ""

        self._no_results.pack_forget()
        visible = 0

        for card, tags in self._guide_widgets:
            if query in tags:
                card.pack(fill="x", pady=(0, 10))
                visible += 1
            else:
                card.pack_forget()

        if visible == 0:
            self._no_results.pack(pady=40)