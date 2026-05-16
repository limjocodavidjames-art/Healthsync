import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from app.services.supabase_client import supabase
from app.controllers.auth_controller import get_email, get_user_role, clear_session

# ─────────────────────────────────────────────
#  Design tokens — unified with MedicalRecordsView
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
GREEN       = "#10b981"
GREEN_DK    = "#059669"
RED         = "#f44e4e"
RED_DK      = "#d93f3f"
ORANGE      = "#f59e0b"
ORANGE_DK   = "#d97706"

TXT_HI      = "#e8f0fe"
TXT_BODY    = "#a8bbd4"
TXT_MUTED   = "#5a7898"
TXT_DIM     = "#3a5570"

BORDER_DIM  = "#162032"
BORDER_MED  = "#1d3050"

TBL_HDR     = "#0a1520"
TBL_ODD     = "#111e2e"
TBL_EVEN    = "#0f1a28"
TBL_SEL     = "#162a45"

SB_W        = 220

F_BRAND  = ("Trebuchet MS", "Helvetica", "Arial")
F_BODY   = ("Segoe UI",     "Helvetica", "Arial")

CATEGORIES = ["Medicine", "Equipment", "Supplies", "Vaccines"]


# ─────────────────────────────────────────────
#  Font helper
# ─────────────────────────────────────────────
def _font(*args):
    families, size, *rest = args[0], args[1], args[2:]
    if isinstance(families, str):
        families = (families,)
    return (families[0], size) + tuple(rest)


def _center_window(win, w, h):
    win.update_idletasks()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    win.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")


# ─────────────────────────────────────────────
#  Supabase controller functions  (unchanged)
# ─────────────────────────────────────────────
def get_inventory():
    try:
        res = (
            supabase.table("inventory")
            .select("*")
            .order("item_name", desc=False)
            .execute()
        )
        return True, res.data or []
    except Exception as e:
        return False, str(e)


def add_inventory_item(item_name, category, quantity, last_restocked):
    try:
        res = (
            supabase.table("inventory")
            .insert({
                "item_name":      item_name,
                "category":       category,
                "quantity":       int(quantity),
                "last_restocked": last_restocked,
            })
            .execute()
        )
        _log_activity(
            f"Inventory: {item_name} ({category}) — {quantity} units",
            "yellow",
        )
        return True, res.data[0]
    except Exception as e:
        return False, str(e)


def update_inventory_item(item_id, item_name, category, quantity, last_restocked):
    try:
        res = (
            supabase.table("inventory")
            .update({
                "item_name":      item_name,
                "category":       category,
                "quantity":       int(quantity),
                "last_restocked": last_restocked,
            })
            .eq("item_id", item_id)
            .execute()
        )
        _log_activity(f"Updated inventory item: {item_name}", "blue")
        return True, "Item updated."
    except Exception as e:
        return False, str(e)


def delete_inventory_item(item_id):
    try:
        res = (
            supabase.table("inventory")
            .delete()
            .eq("item_id", item_id)
            .execute()
        )
        _log_activity(f"Deleted inventory item ID: {item_id}", "red")
        return True, "Item deleted."
    except Exception as e:
        return False, str(e)


def _log_activity(text, activity_type="blue"):
    try:
        supabase.table("activities").insert(
            {"text": text, "type": activity_type}
        ).execute()
    except Exception as e:
        print(f"Activity log error: {e}")


def _resolve_item_id(item: dict):
    candidates = [
        ("item_id",      item.get("item_id")),
        ("id",           item.get("id")),
        ("inventory_id", item.get("inventory_id")),
        ("uuid",         item.get("uuid")),
    ]
    for k, v in item.items():
        if "id" in k.lower() and k not in ("item_id", "id", "inventory_id", "uuid") and v is not None:
            candidates.append((k, v))
    result = next(((col, val) for col, val in candidates if val is not None), (None, None))
    print(f"[DEBUG] inventory PK → column={result[0]!r}, value={result[1]!r}  | keys: {list(item.keys())}")
    return result


def get_status(quantity):
    q = int(quantity)
    if q <= 30:
        return "Low Stock", RED
    if q <= 60:
        return "Warning",   ORANGE
    return "Good",          GREEN


# ─────────────────────────────────────────────
#  View
# ─────────────────────────────────────────────
class InventoryView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_ROOT)
        self.controller = controller
        self._action_widgets = []
        self._build_ui()
        self.load_inventory()

    def _build_ui(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_main()

    # ══════════════════════════════════════════
    #  Sidebar
    # ══════════════════════════════════════════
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
            ("⊞", "Dashboard",       "AdminDashboardView", False),
            ("▣", "Inventory",        "InventoryView",      True),
            ("⚕", "Medical Records",  "MedicalRecordsView", False),
            ("📢","Announcements",    "AnnouncementsView",  False),
            ("📖","First Aid",        "FirstAidView",       False),
            ("📞","Emergency",        "EmergencyView",      False),
        ]
        for icon, label, fname, active in nav_items:
            self._nav_row(sb, icon, label, fname, active)

        # Spacer
        tk.Frame(sb, bg=BG_SIDEBAR).pack(fill="both", expand=True)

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

        tk.Frame(row, bg=BLUE if active else bg, width=3).pack(side="left", fill="y")
        tk.Label(row, text=icon,
                 font=_font(F_BODY, 12),
                 bg=bg, fg=BLUE if active else TXT_DIM,
                 width=3, anchor="center", pady=11).pack(side="left")
        tk.Label(row, text=label,
                 font=_font(F_BODY, 9, "bold" if active else "normal"),
                 bg=bg, fg=fg,
                 anchor="w", pady=11).pack(side="left", fill="x", expand=True)

        if active:
            tk.Label(row, text="●", font=_font(F_BODY, 6),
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

    # ══════════════════════════════════════════
    #  Main content
    # ══════════════════════════════════════════
    def _build_main(self):
        main = tk.Frame(self, bg=BG_MAIN)
        main.grid(row=0, column=1, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(4, weight=1)
        self._build_header(main)
        self._build_stat_cards(main)
        self._build_toolbar(main)
        self._build_alert(main)
        self._build_table(main)

    # ── Header ───────────────────────────────
    def _build_header(self, parent):
        bar = tk.Frame(parent, bg=BG_MAIN)
        bar.grid(row=0, column=0, sticky="ew", padx=32, pady=(28, 0))
        bar.columnconfigure(0, weight=1)

        left = tk.Frame(bar, bg=BG_MAIN)
        left.grid(row=0, column=0, sticky="w")

        crumb = tk.Frame(left, bg=BLUE_GLOW)
        crumb.pack(anchor="w", pady=(0, 8))
        tk.Label(crumb, text="▣  Inventory",
                 font=_font(F_BODY, 8, "bold"),
                 bg=BLUE_GLOW, fg=BLUE,
                 padx=10, pady=4).pack()

        tk.Label(left, text="Inventory",
                 font=_font(F_BRAND, 22, "bold"),
                 bg=BG_MAIN, fg=TXT_HI).pack(anchor="w")
        tk.Label(left, text="Manage barangay health supplies",
                 font=_font(F_BODY, 9),
                 bg=BG_MAIN, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))

    # ── Stat cards ───────────────────────────
    def _build_stat_cards(self, parent):
        frame = tk.Frame(parent, bg=BG_MAIN)
        frame.grid(row=1, column=0, sticky="ew", padx=32, pady=(20, 14))
        for i in range(3):
            frame.columnconfigure(i, weight=1)

        labels  = ["Total Items", "Low Stock Items", "Good Stock Items"]
        icons   = ["📦", "⚠️", "✅"]
        accents = [BLUE, RED, GREEN]

        self.stat_vars = {}
        for col, (lbl, icon, accent) in enumerate(zip(labels, icons, accents)):
            card = tk.Frame(frame, bg=BG_CARD,
                            highlightbackground=BORDER_DIM, highlightthickness=1)
            card.grid(row=0, column=col, padx=(0, 10), sticky="ew")

            tk.Frame(card, bg=accent, height=3).pack(fill="x")

            inner = tk.Frame(card, bg=BG_CARD)
            inner.pack(fill="x", padx=16, pady=14)

            top = tk.Frame(inner, bg=BG_CARD)
            top.pack(fill="x")

            icon_bg = tk.Frame(top, bg=BG_CARD_ALT, width=34, height=34)
            icon_bg.pack(side="left")
            icon_bg.pack_propagate(False)
            tk.Label(icon_bg, text=icon, font=_font(F_BODY, 14),
                     bg=BG_CARD_ALT, fg=accent).place(relx=0.5, rely=0.5, anchor="center")

            tk.Label(top, text=lbl, font=_font(F_BODY, 8),
                     bg=BG_CARD, fg=TXT_MUTED, anchor="w").pack(side="left", padx=(10, 0))

            var = tk.StringVar(value="0")
            self.stat_vars[lbl] = var
            tk.Label(inner, textvariable=var,
                     font=_font(F_BRAND, 24, "bold"),
                     bg=BG_CARD, fg=accent).pack(anchor="w", pady=(8, 0))

    # ── Toolbar ──────────────────────────────
    def _build_toolbar(self, parent):
        bar = tk.Frame(parent, bg=BG_MAIN)
        bar.grid(row=2, column=0, sticky="ew", padx=32, pady=(0, 10))
        bar.columnconfigure(1, weight=1)

        add_btn = tk.Button(
            bar, text="＋  Add Item",
            font=_font(F_BODY, 9, "bold"),
            bg=GREEN, fg="white",
            relief="flat", padx=18, pady=9,
            cursor="hand2",
            activebackground=GREEN_DK,
            activeforeground="white",
            command=self.open_add_dialog,
        )
        add_btn.grid(row=0, column=0, padx=(0, 12))
        add_btn.bind("<Enter>", lambda e: add_btn.config(bg=GREEN_DK))
        add_btn.bind("<Leave>", lambda e: add_btn.config(bg=GREEN))

        search_frame = tk.Frame(bar, bg=BG_CARD,
                                highlightbackground=BORDER_MED, highlightthickness=1)
        search_frame.grid(row=0, column=1, sticky="ew")
        search_frame.columnconfigure(1, weight=1)

        tk.Label(search_frame, text="🔍",
                 font=_font(F_BODY, 10),
                 bg=BG_CARD, fg=TXT_MUTED,
                 padx=12).grid(row=0, column=0)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.load_inventory())
        se = tk.Entry(search_frame, textvariable=self.search_var,
                      font=_font(F_BODY, 10),
                      relief="flat", bd=0,
                      bg=BG_CARD, fg=TXT_HI,
                      insertbackground=BLUE)
        se.grid(row=0, column=1, sticky="ew", ipady=9, padx=(0, 12))
        se.insert(0, "Search inventory…")
        se.config(fg=TXT_DIM)

        def sf_in(e):
            if se.get().startswith("Search"):
                se.delete(0, "end"); se.config(fg=TXT_HI)
            search_frame.config(highlightbackground=BLUE)
        def sf_out(e):
            if not se.get():
                se.insert(0, "Search inventory…"); se.config(fg=TXT_DIM)
            search_frame.config(highlightbackground=BORDER_MED)

        se.bind("<FocusIn>",  sf_in)
        se.bind("<FocusOut>", sf_out)

    # ── Low-stock alert banner ────────────────
    def _build_alert(self, parent):
        self.alert_frame = tk.Frame(parent, bg="#1a0d0d",
                                    highlightbackground=RED, highlightthickness=1)
        self.alert_label = tk.Label(self.alert_frame, text="",
                                    bg="#1a0d0d", fg=RED,
                                    font=_font(F_BODY, 9, "bold"))
        self.alert_label.pack(padx=14, pady=7)
        self.alert_frame.grid(row=3, column=0, sticky="ew", padx=32, pady=(0, 10))
        self.alert_frame.grid_remove()

    # ── Table ─────────────────────────────────
    def _build_table(self, parent):
        GRID_LINE = "#1a2f4a"

        card = tk.Frame(parent, bg=GRID_LINE,
                        highlightbackground=BORDER_DIM, highlightthickness=1)
        card.grid(row=4, column=0, sticky="nsew", padx=32, pady=(0, 28))
        card.columnconfigure(0, weight=1)
        card.rowconfigure(1, weight=1)

        # Header bar
        hdr_bar = tk.Frame(card, bg=TBL_HDR)
        hdr_bar.grid(row=0, column=0, columnspan=2, sticky="ew")
        tk.Label(hdr_bar, text="  INVENTORY RECORDS",
                 font=_font(F_BODY, 8, "bold"),
                 bg=TBL_HDR, fg=TXT_MUTED,
                 pady=10, anchor="w").pack(side="left", padx=14)

        self.record_count_lbl = tk.Label(hdr_bar, text="0 records",
                                          font=_font(F_BODY, 8),
                                          bg=BORDER_DIM, fg=TXT_MUTED,
                                          padx=8, pady=3)
        self.record_count_lbl.pack(side="right", padx=14, pady=8)

        # ttk style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("INV.Treeview",
                        background=TBL_ODD,
                        fieldbackground=GRID_LINE,
                        foreground=TXT_BODY,
                        rowheight=45,
                        font=_font(F_BODY, 10),
                        borderwidth=0,
                        relief="flat",
                        lightcolor=GRID_LINE,
                        darkcolor=GRID_LINE,
                        bordercolor=GRID_LINE)
        style.configure("INV.Treeview.Heading",
                        font=_font(F_BODY, 8, "bold"),
                        background=TBL_HDR,
                        foreground=TXT_MUTED,
                        relief="flat",
                        borderwidth=0,
                        padding=(8, 10),
                        lightcolor=GRID_LINE,
                        darkcolor=GRID_LINE,
                        bordercolor=GRID_LINE)
        style.map("INV.Treeview",
                  background=[("selected", TBL_SEL)],
                  foreground=[("selected", TXT_HI)])
        style.map("INV.Treeview.Heading",
                  background=[("active", TBL_HDR)])
        style.configure("INV.Vertical.TScrollbar",
                        background=BG_CARD_ALT,
                        troughcolor=BG_CARD,
                        arrowcolor=TXT_DIM,
                        borderwidth=0)

        cols = ("Item Name", "Category", "Quantity", "Status", "Last Restocked", "Actions")
        self.tree = ttk.Treeview(card, columns=cols, show="headings",
                                 selectmode="browse", style="INV.Treeview")

        col_cfg = [
            ("Item Name",      200, "w"),
            ("Category",       130, "center"),
            ("Quantity",        90, "center"),
            ("Status",         110, "center"),
            ("Last Restocked", 155, "center"),
            ("Actions",        155, "center"),
        ]
        for col, w, anchor in col_cfg:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=w, anchor=anchor, minwidth=70,
                             stretch=(col == "Item Name"))

        self.tree.tag_configure("low",     foreground=RED)
        self.tree.tag_configure("warning", foreground=ORANGE)
        self.tree.tag_configure("good",    foreground=GREEN)
        self.tree.tag_configure("odd",     background=TBL_ODD)
        self.tree.tag_configure("even",    background=TBL_EVEN)

        vsb = ttk.Scrollbar(card, orient="vertical", command=self.tree.yview,
                            style="INV.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.grid(row=1, column=0, sticky="nsew")
        vsb.grid(row=1, column=1, sticky="ns")

        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)
        self.tree.bind("<Button-1>",         self._on_click)
        self._row_data = {}

    # ══════════════════════════════════════════
    #  Load / display
    # ══════════════════════════════════════════
    def load_inventory(self):
        self._clear_action_buttons()
        search = self.search_var.get().lower() if hasattr(self, "search_var") else ""
        if search.startswith("search"):
            search = ""

        success, data = get_inventory()
        if not success:
            messagebox.showerror("Error", data)
            return

        for row in self.tree.get_children():
            self.tree.delete(row)
        self._row_data.clear()

        total = low = good = 0
        for i, item in enumerate(data):
            name = item.get("item_name", "")
            if search and search not in name.lower():
                continue
            qty = item.get("quantity", 0)
            status, _ = get_status(qty)
            tag = {"Low Stock": "low", "Warning": "warning", "Good": "good"}.get(status, "good")
            raw_date = item.get("last_restocked", "")
            display_date = raw_date[:10] if raw_date else ""

            iid = self.tree.insert(
                "", "end",
                values=(name, item.get("category", ""), qty, status, display_date, ""),
                tags=(tag,),
            )
            self._row_data[iid] = item
            total += 1
            if status == "Low Stock":
                low += 1
            elif status == "Good":
                good += 1

        self.stat_vars["Total Items"].set(str(total))
        self.stat_vars["Low Stock Items"].set(str(low))
        self.stat_vars["Good Stock Items"].set(str(good))
        self.record_count_lbl.config(
            text=f"{total} record{'s' if total != 1 else ''}")

        if low > 0:
            self.alert_label.config(
                text=f"⚠  {low} item(s) are running low and need restocking")
            self.alert_frame.grid()
        else:
            self.alert_frame.grid_remove()

    # ── Row actions ───────────────────────────
    def _on_click(self, event):
        if not self.tree.identify_row(event.y):
            self._clear_action_buttons()

    def _on_row_select(self, event):
        self._clear_action_buttons()
        selected = self.tree.selection()
        if not selected:
            return
        iid  = selected[0]
        item = self._row_data.get(iid)
        if not item:
            return
        bbox = self.tree.bbox(iid, column="#6")
        if not bbox:
            return
        x, y, w, h = bbox
        cy = y + h // 2

        edit_btn = tk.Button(
            self.tree, text="✏  Edit",
            font=_font(F_BODY, 8, "bold"),
            bg=BLUE, fg="white",
            relief="flat", padx=10, pady=0,
            cursor="hand2",
            activebackground=BLUE_DK,
            activeforeground="white",
            command=lambda i=item: self._edit_and_clear(i),
        )
        edit_btn.place(x=x + 4, y=cy - 14, height=28, width=70)
        edit_btn.bind("<Enter>", lambda e: edit_btn.config(bg=BLUE_DK))
        edit_btn.bind("<Leave>", lambda e: edit_btn.config(bg=BLUE))

        del_btn = tk.Button(
            self.tree, text="🗑  Del",
            font=_font(F_BODY, 8, "bold"),
            bg=RED, fg="white",
            relief="flat", padx=10, pady=0,
            cursor="hand2",
            activebackground=RED_DK,
            activeforeground="white",
            command=lambda i=item: self._delete_and_clear(i),
        )
        del_btn.place(x=x + 82, y=cy - 14, height=28, width=70)
        del_btn.bind("<Enter>", lambda e: del_btn.config(bg=RED_DK))
        del_btn.bind("<Leave>", lambda e: del_btn.config(bg=RED))

        self._action_widgets = [edit_btn, del_btn]

    def _clear_action_buttons(self):
        for w in self._action_widgets:
            try: w.destroy()
            except Exception: pass
        self._action_widgets = []

    def _edit_and_clear(self, item):
        self._clear_action_buttons()
        self.open_edit_dialog(item)

    def _delete_and_clear(self, item):
        self._clear_action_buttons()
        self._confirm_delete(item)

    # ══════════════════════════════════════════
    #  Add / Edit dialog
    # ══════════════════════════════════════════
    def open_add_dialog(self):
        self._item_dialog("Add Item", None)

    def open_edit_dialog(self, item):
        self._item_dialog("Edit Item", item)

    def _item_dialog(self, title, item):
        is_edit = item is not None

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

        W, H = 480, 520
        _center_window(dlg, W, H)

        def on_close():
            overlay.destroy()
            dlg.destroy()

        overlay.bind("<Button-1>", lambda e: on_close())

        # Top accent stripe
        accent = BLUE if is_edit else GREEN
        tk.Frame(dlg, bg=accent, height=4).pack(fill="x")

        border = tk.Frame(dlg, bg=BORDER_MED, padx=1, pady=1)
        border.pack(fill="both", expand=True)
        body_outer = tk.Frame(border, bg=BG_CARD)
        body_outer.pack(fill="both", expand=True)

        # Dialog header
        h_frame = tk.Frame(body_outer, bg=BG_CARD)
        h_frame.pack(fill="x", padx=28, pady=(22, 0))

        icon_bg_color = BLUE_GLOW if is_edit else "#0a2e1e"
        icon_fg_color = BLUE      if is_edit else GREEN
        icon_box = tk.Frame(h_frame, bg=icon_bg_color, width=44, height=44)
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        tk.Label(icon_box, text="✏️" if is_edit else "📦",
                 font=_font(F_BODY, 18),
                 bg=icon_bg_color, fg=icon_fg_color).place(relx=0.5, rely=0.5, anchor="center")

        title_col = tk.Frame(h_frame, bg=BG_CARD)
        title_col.pack(side="left", padx=(14, 0), expand=True, fill="x")
        tk.Label(title_col,
                 text="Edit Inventory Item" if is_edit else "Add Inventory Item",
                 font=_font(F_BRAND, 13, "bold"),
                 bg=BG_CARD, fg=TXT_HI).pack(anchor="w")
        tk.Label(title_col,
                 text="Update the details below" if is_edit else "Fill in the details below",
                 font=_font(F_BODY, 8),
                 bg=BG_CARD, fg=TXT_MUTED).pack(anchor="w", pady=(2, 0))

        x_lbl = tk.Label(h_frame, text="✕",
                         font=_font(F_BODY, 14),
                         bg=BG_CARD, fg=TXT_DIM, cursor="hand2")
        x_lbl.pack(side="right", anchor="n")
        x_lbl.bind("<Enter>", lambda e: x_lbl.config(fg=RED))
        x_lbl.bind("<Leave>", lambda e: x_lbl.config(fg=TXT_DIM))
        x_lbl.bind("<Button-1>", lambda e: on_close())

        tk.Frame(body_outer, bg=BORDER_DIM, height=1).pack(fill="x", padx=28, pady=(16, 0))

        # Form
        form = tk.Frame(body_outer, bg=BG_CARD)
        form.pack(fill="x", padx=28, pady=(12, 0))
        form.columnconfigure(0, weight=1)

        def labeled_entry(label_text, row_idx, default=""):
            tk.Label(form, text=label_text,
                     font=_font(F_BODY, 7, "bold"),
                     bg=BG_CARD, fg=TXT_MUTED,
                     anchor="w").grid(row=row_idx * 2, column=0, sticky="w", pady=(10, 3))
            wrap = tk.Frame(form, bg=BG_INPUT,
                            highlightbackground=BORDER_MED, highlightthickness=1)
            wrap.grid(row=row_idx * 2 + 1, column=0, sticky="ew")
            e = tk.Entry(wrap, font=_font(F_BODY, 10),
                         relief="flat", bd=0,
                         bg=BG_INPUT, fg=TXT_HI,
                         insertbackground=BLUE)
            e.pack(fill="x", padx=10, ipady=9)
            if default:
                e.insert(0, default)
            e.bind("<FocusIn>",  lambda ev: wrap.config(highlightbackground=BLUE))
            e.bind("<FocusOut>", lambda ev: wrap.config(highlightbackground=BORDER_MED))
            return e

        name_e = labeled_entry("ITEM NAME", 0, item["item_name"] if item else "")
        qty_e  = labeled_entry("QUANTITY",  1, str(item["quantity"]) if item else "")
        date_e = labeled_entry("LAST RESTOCKED (YYYY-MM-DD)", 2,
                               item["last_restocked"][:10]
                               if item and item.get("last_restocked") else str(date.today()))

        # Category dropdown
        tk.Label(form, text="CATEGORY",
                 font=_font(F_BODY, 7, "bold"),
                 bg=BG_CARD, fg=TXT_MUTED,
                 anchor="w").grid(row=6, column=0, sticky="w", pady=(10, 3))

        cat_wrap = tk.Frame(form, bg=BG_INPUT,
                            highlightbackground=BORDER_MED, highlightthickness=1)
        cat_wrap.grid(row=7, column=0, sticky="ew")

        dd_style = ttk.Style()
        dd_style.configure("INV.TCombobox",
                           fieldbackground=BG_INPUT,
                           background=BG_INPUT,
                           foreground=TXT_HI,
                           arrowcolor=TXT_MUTED,
                           borderwidth=0)

        cat_var = tk.StringVar(value=item["category"] if item else CATEGORIES[0])
        cat_dd  = ttk.Combobox(cat_wrap, textvariable=cat_var,
                               values=CATEGORIES, state="readonly",
                               font=_font(F_BODY, 10), width=34,
                               style="INV.TCombobox")
        cat_dd.pack(padx=10, pady=8, fill="x")

        err_lbl = tk.Label(body_outer, text="",
                           font=_font(F_BODY, 8),
                           bg=BG_CARD, fg=RED)
        err_lbl.pack(pady=(10, 0))

        # Buttons
        btn_row = tk.Frame(body_outer, bg=BG_CARD)
        btn_row.pack(pady=(6, 24))

        def submit():
            n = name_e.get().strip()
            c = cat_var.get()
            q = qty_e.get().strip()
            d = date_e.get().strip()
            if not all([n, c, q, d]):
                err_lbl.config(text="⚠  All fields are required.")
                return
            if not q.isdigit():
                err_lbl.config(text="⚠  Quantity must be a whole number.")
                return
            if item:
                pk_col, pk_val = _resolve_item_id(item)
                if not pk_col or pk_val is None:
                    err_lbl.config(text="⚠  Could not resolve item ID. Check terminal.")
                    return
                ok, msg = update_inventory_item(pk_val, n, c, q, d)
            else:
                ok, msg = add_inventory_item(n, c, q, d)
            if ok:
                on_close()
                self.load_inventory()
            else:
                err_lbl.config(text=f"⚠  {msg}")

        cancel_btn = tk.Button(
            btn_row, text="Cancel",
            font=_font(F_BODY, 9),
            bg=BG_CARD_ALT, fg=TXT_BODY,
            relief="flat", padx=22, pady=9,
            cursor="hand2",
            activebackground=BG_INPUT,
            activeforeground=TXT_HI,
            command=on_close,
        )
        cancel_btn.pack(side="left", padx=(0, 12))
        cancel_btn.bind("<Enter>", lambda e: cancel_btn.config(bg=BG_INPUT, fg=TXT_HI))
        cancel_btn.bind("<Leave>", lambda e: cancel_btn.config(bg=BG_CARD_ALT, fg=TXT_BODY))

        save_color = BLUE  if is_edit else GREEN
        save_hover = BLUE_DK if is_edit else GREEN_DK
        save_text  = "  Update Item  " if is_edit else "  Add Item  "

        save_btn = tk.Button(
            btn_row, text=save_text,
            font=_font(F_BODY, 9, "bold"),
            bg=save_color, fg="white",
            relief="flat", padx=22, pady=9,
            cursor="hand2",
            activebackground=save_hover,
            activeforeground="white",
            command=submit,
        )
        save_btn.pack(side="left")
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg=save_hover))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=save_color))

        dlg.bind("<Return>", lambda e: submit())
        dlg.bind("<Escape>", lambda e: on_close())
        name_e.focus_set()

    # ── Delete confirm ────────────────────────
    def _confirm_delete(self, item):
        pk_col, pk_val = _resolve_item_id(item)
        if not pk_col or pk_val is None:
            messagebox.showerror(
                "Error",
                f"Could not resolve the item ID.\n"
                f"Available fields: {', '.join(item.keys())}\n\n"
                f"Check the [DEBUG] line in your terminal for details."
            )
            return
        if messagebox.askyesno(
            "Delete Item",
            f"Delete '{item.get('item_name', 'this item')}'?\n\nThis cannot be undone.",
            icon="warning",
        ):
            ok, msg = delete_inventory_item(pk_val)
            if ok:
                self.load_inventory()
            else:
                messagebox.showerror("Error", msg)
