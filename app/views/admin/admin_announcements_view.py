import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

from app.services.supabase_client import supabase
from app.controllers.auth_controller import (
    get_email,
    get_user_role,
    get_user_id,
    clear_session,
)


# ─────────────────────────────────────────────
#  Design tokens  — unified HealthSync palette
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
URGENT_BG   = "#1a0e0e"

# Text
TXT_HI      = "#e8f0fe"
TXT_BODY    = "#a8bbd4"
TXT_MUTED   = "#5a7898"
TXT_DIM     = "#3a5570"

# Borders
BORDER_DIM  = "#162032"
BORDER_MED  = "#1d3050"
BORDER_HI   = "#2a4a70"

# Sidebar
SB_W        = 220

# Fonts
F_BRAND = ("Trebuchet MS", "Helvetica", "Arial")
F_BODY  = ("Segoe UI",     "Helvetica", "Arial")


def _font(families, size, *rest):
    if isinstance(families, str):
        families = (families,)
    return (families[0], size) + tuple(rest)


def _center(win, w, h):
    win.update_idletasks()
    x = (win.winfo_screenwidth()  - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")


# ─────────────────────────────────────────────
#  Controller helpers  (unchanged)
# ─────────────────────────────────────────────
def get_announcements():
    try:
        res = (
            supabase.table("announcements")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )
        return True, res.data or []
    except Exception as e:
        return False, str(e)


def create_announcement(title, content, priority):
    try:
        posted_by = get_user_id()
        res = (
            supabase.table("announcements")
            .insert(
                {
                    "title": title,
                    "content": content,
                    "priority": priority,
                    "posted_by": posted_by,
                }
            )
            .execute()
        )
        _add_activity(f"Posted announcement: {title}", "yellow")
        return True, res.data[0]
    except Exception as e:
        return False, str(e)


def delete_announcement(announcement_id, pk_column="announcement_id"):
    if not announcement_id:
        return False, "No announcement ID provided — cannot delete."
    try:
        res = (
            supabase.table("announcements")
            .delete()
            .eq(pk_column, announcement_id)
            .execute()
        )
        if res.data is not None and len(res.data) == 0:
            return False, (
                f"No row matched {pk_column}={announcement_id!r}. "
                f"Check that the PK column in your table is actually named '{pk_column}'."
            )
        _add_activity(f"Deleted announcement ID: {announcement_id}", "red")
        return True, "Deleted successfully"
    except Exception as e:
        return False, str(e)


def _add_activity(text, activity_type="blue"):
    try:
        supabase.table("activities").insert(
            {"text": text, "type": activity_type}
        ).execute()
    except Exception as e:
        print(f"Activity log error: {e}")


# ─────────────────────────────────────────────
#  Reusable styled widgets  (matches MedicalRecordsView)
# ─────────────────────────────────────────────
class _StyledEntry(tk.Frame):
    def __init__(self, parent, default="", **kw):
        super().__init__(parent, bg=BG_INPUT,
                         highlightbackground=BORDER_MED,
                         highlightthickness=1)
        self._entry = tk.Entry(self, relief="flat", bd=0,
                               bg=BG_INPUT, fg=TXT_HI,
                               insertbackground=BLUE,
                               font=_font(F_BODY, 10), **kw)
        self._entry.pack(fill="x", padx=10, ipady=9)
        if default:
            self._entry.insert(0, default)
        self._entry.bind("<FocusIn>",  lambda e: self.config(highlightbackground=BLUE))
        self._entry.bind("<FocusOut>", lambda e: self.config(highlightbackground=BORDER_MED))

    def get(self):              return self._entry.get()
    def delete(self, a, b):     self._entry.delete(a, b)
    def insert(self, idx, val): self._entry.insert(idx, val)
    def focus_set(self):        self._entry.focus_set()


class _StyledText(tk.Frame):
    def __init__(self, parent, height=5, default="", **kw):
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
        self._text.bind("<FocusIn>",  lambda e: self.config(highlightbackground=BLUE))
        self._text.bind("<FocusOut>", lambda e: self.config(highlightbackground=BORDER_MED))

    def get(self, a="1.0", b="end"): return self._text.get(a, b)


# ─────────────────────────────────────────────
#  VIEW
# ─────────────────────────────────────────────
class AnnouncementsView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_ROOT)
        self.controller = controller
        self._build_ui()
        self.load_announcements()

    def _build_ui(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_main()

    # ── Sidebar  (matches MedicalRecordsView exactly) ──────────────────
    def _build_sidebar(self):
        sb = tk.Frame(self, bg=BG_SIDEBAR, width=SB_W)
        sb.grid(row=0, column=0, sticky="ns")
        sb.grid_propagate(False)

        # Logo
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
            ("⊞", "Dashboard",        "AdminDashboardView", False),
            ("▣", "Inventory",         "InventoryView",      False),
            ("⚕", "Medical Records",   "MedicalRecordsView", False),
            ("📢", "Announcements",    "AnnouncementsView",  True),
            ("📖", "First Aid",        "FirstAidView",       False),
            ("📞", "Emergency",        "EmergencyView",      False),
        ]
        for icon, label, fname, active in nav_items:
            self._nav_row(sb, icon, label, fname, active)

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

    # ── Main area ───────────────────────────────────────────────────────
    def _build_main(self):
        wrap = tk.Frame(self, bg=BG_MAIN)
        wrap.grid(row=0, column=1, sticky="nsew")
        wrap.columnconfigure(0, weight=1)
        wrap.rowconfigure(2, weight=1)
        self._build_topbar(wrap)
        self._build_toolbar(wrap)
        self._build_cards_area(wrap)

    def _build_topbar(self, parent):
        bar = tk.Frame(parent, bg=BG_MAIN)
        bar.grid(row=0, column=0, sticky="ew", padx=32, pady=(28, 0))
        bar.columnconfigure(0, weight=1)

        left = tk.Frame(bar, bg=BG_MAIN)
        left.grid(row=0, column=0, sticky="w")

        # Breadcrumb pill
        crumb = tk.Frame(left, bg=BLUE_GLOW)
        crumb.pack(anchor="w", pady=(0, 8))
        tk.Label(crumb, text="📢  Announcements",
                 font=_font(F_BODY, 8, "bold"),
                 bg=BLUE_GLOW, fg=BLUE,
                 padx=10, pady=4).pack()

        tk.Label(left, text="Announcements",
                 font=_font(F_BRAND, 22, "bold"),
                 bg=BG_MAIN, fg=TXT_HI).pack(anchor="w")
        tk.Label(left, text="Manage all community announcements",
                 font=_font(F_BODY, 9),
                 bg=BG_MAIN, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))

        # Stat card (right side)
        stats = tk.Frame(bar, bg=BG_MAIN)
        stats.grid(row=0, column=1, sticky="e")
        self._stat_card_frame = self._stat_card(stats, "0", "Total Posts", BLUE)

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

    # ── Toolbar ─────────────────────────────────────────────────────────
    def _build_toolbar(self, parent):
        bar = tk.Frame(parent, bg=BG_MAIN)
        bar.grid(row=1, column=0, sticky="ew", padx=32, pady=(20, 14))
        bar.columnconfigure(1, weight=1)

        add = tk.Button(bar, text="＋  New Announcement",
                        font=_font(F_BODY, 9, "bold"),
                        bg=BLUE, fg="white",
                        relief="flat", padx=18, pady=9,
                        cursor="hand2",
                        activebackground=BLUE_DK,
                        activeforeground="white",
                        command=self.open_create_dialog)
        add.grid(row=0, column=0, padx=(0, 12))
        add.bind("<Enter>", lambda e: add.config(bg=BLUE_DK))
        add.bind("<Leave>", lambda e: add.config(bg=BLUE))

        self.count_label = tk.Label(bar, text="",
                                    font=_font(F_BODY, 9),
                                    bg=BG_MAIN, fg=TXT_MUTED)
        self.count_label.grid(row=0, column=1, sticky="e")

    # ── Cards area ───────────────────────────────────────────────────────
    def _build_cards_area(self, parent):
        outer = tk.Frame(parent, bg=BG_MAIN)
        outer.grid(row=2, column=0, sticky="nsew", padx=32, pady=(0, 28))
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)

        canvas = tk.Canvas(outer, bg=BG_MAIN, highlightthickness=0)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("HS.Vertical.TScrollbar",
                        background=BG_CARD_ALT,
                        troughcolor=BG_CARD,
                        arrowcolor=TXT_DIM,
                        borderwidth=0)
        vsb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview,
                             style="HS.Vertical.TScrollbar")
        canvas.configure(yscrollcommand=vsb.set)

        canvas.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        self.cards_frame = tk.Frame(canvas, bg=BG_MAIN)
        self._canvas_window = canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")

        self.cards_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfig(self._canvas_window, width=e.width)
        )
        canvas.bind_all(
            "<MouseWheel>",
            lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units")
        )

    # ── Load announcements  (logic unchanged) ───────────────────────────
    def load_announcements(self):
        for w in self.cards_frame.winfo_children():
            w.destroy()

        success, data = get_announcements()

        if not success:
            tk.Label(self.cards_frame, text=f"Error: {data}",
                     fg=RED, bg=BG_MAIN,
                     font=_font(F_BODY, 10)).pack(pady=40)
            return

        if not data:
            empty = tk.Frame(self.cards_frame, bg=BG_MAIN)
            empty.pack(pady=60)
            tk.Label(empty, text="📢", font=_font(F_BODY, 32),
                     bg=BG_MAIN, fg=TXT_MUTED).pack()
            tk.Label(empty, text="No announcements yet.",
                     font=_font(F_BODY, 13),
                     bg=BG_MAIN, fg=TXT_MUTED).pack(pady=8)
            return

        count = len(data)
        self.count_label.config(
            text=f"{count} announcement{'s' if count != 1 else ''}")
        try:
            self._stat_card_frame._val_lbl.config(text=str(count))
        except Exception:
            pass

        self.cards_frame.columnconfigure(0, weight=1)
        self.cards_frame.columnconfigure(1, weight=1)

        for i, ann in enumerate(data):
            self._announcement_card(self.cards_frame, ann, i // 2, i % 2)

    # ── Single card ──────────────────────────────────────────────────────
    def _announcement_card(self, parent, ann, row, col):
        priority  = ann.get("priority", "normal")
        is_urgent = priority == "urgent"

        card_bg  = URGENT_BG   if is_urgent else BG_CARD
        top_bar  = RED         if is_urgent else BLUE
        tag_fg   = RED         if is_urgent else BLUE
        tag_text = "🔴  URGENT" if is_urgent else "🔵  NORMAL"

        # Outer border frame (coloured top stripe)
        border = tk.Frame(parent, bg=top_bar,
                          highlightbackground=BORDER_DIM,
                          highlightthickness=1)
        border.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        card = tk.Frame(border, bg=card_bg)
        card.pack(fill="both", expand=True, padx=1, pady=(3, 1))

        inner = tk.Frame(card, bg=card_bg, padx=16, pady=14)
        inner.pack(fill="both", expand=True)

        # Priority badge
        badge_bg = "#1a0e0e" if is_urgent else BLUE_GLOW
        badge = tk.Frame(inner, bg=badge_bg)
        badge.pack(anchor="w", pady=(0, 8))
        tk.Label(badge, text=tag_text,
                 font=_font(F_BODY, 8, "bold"),
                 bg=badge_bg, fg=tag_fg,
                 padx=8, pady=3).pack()

        # Title
        tk.Label(inner,
                 text=ann.get("title", "Untitled"),
                 font=_font(F_BRAND, 13, "bold"),
                 bg=card_bg, fg=TXT_HI,
                 anchor="w", wraplength=300).pack(anchor="w")

        tk.Frame(inner, bg=BORDER_MED, height=1).pack(fill="x", pady=8)

        # Content
        tk.Label(inner,
                 text=ann.get("content", ""),
                 font=_font(F_BODY, 10),
                 bg=card_bg, fg=TXT_BODY,
                 wraplength=300, justify="left", anchor="w").pack(anchor="w")

        footer = tk.Frame(inner, bg=card_bg)
        footer.pack(fill="x", pady=(12, 0))

        raw_ts = ann.get("created_at", "")
        try:
            dt = datetime.fromisoformat(raw_ts.replace("Z", "+00:00"))
            ts_str = dt.strftime("%b %d, %Y  %I:%M %p")
        except Exception:
            ts_str = raw_ts[:16] if raw_ts else "—"

        tk.Label(footer, text=f"🕐  {ts_str}",
                 font=_font(F_BODY, 9),
                 bg=card_bg, fg=TXT_MUTED).pack(side="left")

        # ── Resolve PK  (logic unchanged) ───────────────────────────────
        _candidates = [
            ("announcement_id", ann.get("announcement_id")),
            ("id",              ann.get("id")),
            ("uuid",            ann.get("uuid")),
        ]
        for k, v in ann.items():
            if "id" in k.lower() and v is not None and k not in ("id", "announcement_id", "uuid"):
                _candidates.append((k, v))

        ann_pk_col, ann_id = next(
            ((c, val) for c, val in _candidates if val is not None),
            (None, None)
        )
        print(f"[DEBUG] PK resolved → column={ann_pk_col!r}, value={ann_id!r}  | all keys: {list(ann.keys())}")

        ann_title = ann.get("title", "this announcement")

        def show_popover(btn_widget, aid=ann_id, pk_col=ann_pk_col, title=ann_title):
            if not aid or not pk_col:
                messagebox.showerror(
                    "Error",
                    f"Could not resolve the announcement ID.\n"
                    f"Available fields: {', '.join(ann.keys())}\n\n"
                    f"Check the [DEBUG] line in your terminal for details."
                )
                return

            existing = getattr(self, "_active_popover", None)
            if existing and existing.winfo_exists():
                existing.destroy()

            pop = tk.Toplevel(self)
            pop.overrideredirect(True)
            pop.configure(bg=BORDER_MED)
            pop.attributes("-topmost", True)
            self._active_popover = pop

            btn_widget.update_idletasks()
            bx  = btn_widget.winfo_rootx()
            by  = btn_widget.winfo_rooty()
            bw  = btn_widget.winfo_width()
            pop_w, pop_h = 240, 110
            pop.geometry(f"{pop_w}x{pop_h}+{bx + bw - pop_w}+{by - pop_h - 6}")

            # Top accent bar
            tk.Frame(pop, bg=RED, height=3).pack(fill="x")

            inner_pop = tk.Frame(pop, bg=BG_CARD, padx=14, pady=12)
            inner_pop.pack(fill="both", expand=True)

            tk.Label(inner_pop, text="⚠  Delete announcement?",
                     font=_font(F_BODY, 9, "bold"),
                     bg=BG_CARD, fg=TXT_HI).pack(anchor="w")
            tk.Label(inner_pop, text="This cannot be undone.",
                     font=_font(F_BODY, 8),
                     bg=BG_CARD, fg=TXT_MUTED).pack(anchor="w", pady=(2, 10))

            btn_row_pop = tk.Frame(inner_pop, bg=BG_CARD)
            btn_row_pop.pack(fill="x")

            def do_cancel():
                pop.destroy()

            def do_confirm(_aid=aid, _pk_col=pk_col):
                pop.destroy()
                ok, msg = delete_announcement(_aid, pk_column=_pk_col)
                if ok:
                    self.load_announcements()
                else:
                    messagebox.showerror("Delete failed", msg)

            cancel_lbl = tk.Label(btn_row_pop, text="Cancel",
                                  font=_font(F_BODY, 9),
                                  bg=BG_CARD_ALT, fg=TXT_BODY,
                                  padx=12, pady=5, cursor="hand2")
            cancel_lbl.pack(side="left")
            cancel_lbl.bind("<Button-1>", lambda e: do_cancel())
            cancel_lbl.bind("<Enter>", lambda e: cancel_lbl.config(fg=TXT_HI, bg=BG_INPUT))
            cancel_lbl.bind("<Leave>", lambda e: cancel_lbl.config(fg=TXT_BODY, bg=BG_CARD_ALT))

            confirm_lbl = tk.Label(btn_row_pop, text="🗑  Delete",
                                   font=_font(F_BODY, 9, "bold"),
                                   bg=RED, fg="white",
                                   padx=12, pady=5, cursor="hand2")
            confirm_lbl.pack(side="right")
            confirm_lbl.bind("<Button-1>", lambda e: do_confirm())
            confirm_lbl.bind("<Enter>", lambda e: confirm_lbl.config(bg=RED_DK))
            confirm_lbl.bind("<Leave>", lambda e: confirm_lbl.config(bg=RED))

            pop.bind("<FocusOut>", lambda e: pop.destroy() if pop.winfo_exists() else None)
            pop.focus_set()

        del_btn = tk.Button(footer, text="🗑  Delete",
                            font=_font(F_BODY, 8, "bold"),
                            bg=RED, fg="white",
                            relief="flat", padx=10, pady=4,
                            cursor="hand2",
                            activebackground=RED_DK,
                            activeforeground="white",
                            command=lambda b=None: show_popover(del_btn))
        del_btn.pack(side="right")
        del_btn.bind("<Enter>", lambda e: del_btn.config(bg=RED_DK))
        del_btn.bind("<Leave>", lambda e: del_btn.config(bg=RED))

    # ── Create dialog ────────────────────────────────────────────────────
    def open_create_dialog(self):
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

        W, H = 480, 500
        _center(dlg, W, H)

        def close():
            overlay.destroy()
            dlg.destroy()

        overlay.bind("<Button-1>", lambda e: close())

        # Top colour bar
        tk.Frame(dlg, bg=BLUE, height=4).pack(fill="x")

        border = tk.Frame(dlg, bg=BORDER_MED, padx=1, pady=1)
        border.pack(fill="both", expand=True)
        body = tk.Frame(border, bg=BG_CARD)
        body.pack(fill="both", expand=True)

        # Header
        h_frame = tk.Frame(body, bg=BG_CARD)
        h_frame.pack(fill="x", padx=28, pady=(22, 0))

        icon_box = tk.Frame(h_frame, bg=BLUE_GLOW, width=44, height=44)
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        tk.Label(icon_box, text="📢",
                 font=_font(F_BODY, 18),
                 bg=BLUE_GLOW, fg=BLUE).place(relx=0.5, rely=0.5, anchor="center")

        title_col = tk.Frame(h_frame, bg=BG_CARD)
        title_col.pack(side="left", padx=(14, 0), expand=True, fill="x")
        tk.Label(title_col, text="New Announcement",
                 font=_font(F_BRAND, 13, "bold"),
                 bg=BG_CARD, fg=TXT_HI).pack(anchor="w")
        tk.Label(title_col, text="Fill in the details below",
                 font=_font(F_BODY, 8),
                 bg=BG_CARD, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))

        x_lbl = tk.Label(h_frame, text="✕",
                         font=_font(F_BODY, 14),
                         bg=BG_CARD, fg=TXT_DIM, cursor="hand2")
        x_lbl.pack(side="right", anchor="n")
        x_lbl.bind("<Enter>", lambda e: x_lbl.config(fg=RED))
        x_lbl.bind("<Leave>", lambda e: x_lbl.config(fg=TXT_DIM))
        x_lbl.bind("<Button-1>", lambda e: close())

        tk.Frame(body, bg=BORDER_DIM, height=1).pack(fill="x", padx=28, pady=(16, 0))

        # Form
        form = tk.Frame(body, bg=BG_CARD)
        form.pack(fill="x", padx=28, pady=(12, 0))
        form.columnconfigure(0, weight=1)

        def field_label(text, row):
            tk.Label(form, text=text,
                     font=_font(F_BODY, 7, "bold"),
                     bg=BG_CARD, fg=TXT_MUTED,
                     anchor="w").grid(row=row * 2, column=0, sticky="w", pady=(10, 3))

        field_label("TITLE", 0)
        title_e = _StyledEntry(form)
        title_e.grid(row=1, column=0, sticky="ew")

        field_label("CONTENT", 1)
        content_e = _StyledText(form, height=5)
        content_e.grid(row=3, column=0, sticky="ew")

        field_label("PRIORITY", 2)
        priority_var = tk.StringVar(value="normal")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("HS.TCombobox",
                        fieldbackground=BG_INPUT,
                        background=BG_INPUT,
                        foreground=TXT_HI,
                        selectbackground=BLUE_DK,
                        selectforeground="white",
                        bordercolor=BORDER_MED,
                        arrowcolor=TXT_BODY)

        combo_wrap = tk.Frame(form, bg=BG_INPUT,
                              highlightbackground=BORDER_MED,
                              highlightthickness=1)
        combo_wrap.grid(row=5, column=0, sticky="ew")

        combo = ttk.Combobox(combo_wrap,
                             textvariable=priority_var,
                             values=["normal", "urgent"],
                             state="readonly",
                             style="HS.TCombobox",
                             font=_font(F_BODY, 10))
        combo.pack(fill="x", padx=6, ipady=7)
        combo.bind("<FocusIn>",  lambda e: combo_wrap.config(highlightbackground=BLUE))
        combo.bind("<FocusOut>", lambda e: combo_wrap.config(highlightbackground=BORDER_MED))

        # Error label
        err = tk.Label(body, text="",
                       font=_font(F_BODY, 8),
                       bg=BG_CARD, fg=RED)
        err.pack(pady=(10, 0))

        # Buttons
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

        post_btn = tk.Button(btn_row, text="  Post Announcement  ",
                             font=_font(F_BODY, 9, "bold"),
                             bg=BLUE, fg="white",
                             relief="flat", padx=22, pady=9,
                             cursor="hand2",
                             activebackground=BLUE_DK,
                             activeforeground="white")
        post_btn.pack(side="left")
        post_btn.bind("<Enter>", lambda e: post_btn.config(bg=BLUE_DK))
        post_btn.bind("<Leave>", lambda e: post_btn.config(bg=BLUE))

        def submit():
            title   = title_e.get().strip()
            content = content_e.get("1.0", "end").strip()
            if not title:
                err.config(text="⚠  Please enter a title.")
                return
            if not content:
                err.config(text="⚠  Please enter content.")
                return
            ok, res = create_announcement(title, content, priority_var.get())
            if ok:
                close()
                self.load_announcements()
            else:
                err.config(text=f"⚠  {res}")

        post_btn.config(command=submit)
        dlg.bind("<Return>", lambda e: submit())
        dlg.bind("<Escape>", lambda e: close())
        title_e.focus_set()
