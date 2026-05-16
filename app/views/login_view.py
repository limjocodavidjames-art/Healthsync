import tkinter as tk
from tkinter import messagebox

from app.controllers.auth_controller import login_user_controller, set_session


class LoginView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#0f172a")
        self.controller = controller
        self._build()

    def _build(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self._build_navbar()
        self._build_card()

    # ── Navbar ────────────────────────────────
    def _build_navbar(self):
        nav = tk.Frame(self, bg="#0f172a", height=64)
        nav.place(x=0, y=0, relwidth=1)

        tk.Frame(nav, bg="#1e293b", height=1).place(relx=0, rely=1.0, relwidth=1)

        # ── Back button (left side) ───────────
        back_btn = tk.Button(
            nav, text="← Back",
            font=("Helvetica", 10),
            bg="#0f172a", fg="#64748b",
            relief="flat", padx=12, pady=6,
            cursor="hand2",
            activebackground="#0f172a", activeforeground="white",
            command=lambda: self.controller.show_frame("LandingView"),
        )
        back_btn.place(x=32, y=14)
        back_btn.bind("<Enter>", lambda e: back_btn.config(fg="white"))
        back_btn.bind("<Leave>", lambda e: back_btn.config(fg="#64748b"))

        # ── Logo (center) ─────────────────────
        logo_frame = tk.Frame(nav, bg="#0f172a")
        logo_frame.place(relx=0.5, y=16, anchor="n")
        tk.Label(logo_frame, text="♥", font=("Georgia", 16, "bold"),
                 fg="#4a90e2", bg="#0f172a").pack(side="left", padx=(0, 6))
        tk.Label(logo_frame, text="HealthSync", font=("Georgia", 13, "bold"),
                 fg="white", bg="#0f172a").pack(side="left")



    # ── Card ──────────────────────────────────
    def _build_card(self):
        card = tk.Frame(self, bg="#131c2e",
                        highlightbackground="#1e293b", highlightthickness=1)
        card.place(relx=0.5, rely=0.52, anchor="center", width=400)

        # Top accent bar
        tk.Frame(card, bg="#4a90e2", height=4).pack(fill="x")

        inner = tk.Frame(card, bg="#131c2e")
        inner.pack(padx=36, pady=32, fill="x")

        # Icon
        tk.Label(inner, text="♥", font=("Georgia", 28, "bold"),
                 fg="#4a90e2", bg="#131c2e").pack(pady=(0, 12))

        # Title
        tk.Label(inner, text="Welcome Back",
                 font=("Georgia", 20, "bold"),
                 fg="white", bg="#131c2e").pack()
        tk.Label(inner, text="Sign in to access your dashboard",
                 font=("Helvetica", 10),
                 fg="#64748b", bg="#131c2e").pack(pady=(4, 24))

        # Email field
        self._field_label(inner, "EMAIL ADDRESS")
        self.email = self._field_entry(inner)

        # Password field
        self._field_label(inner, "PASSWORD")
        self.password = self._field_entry(inner, show="*")

        # Error label
        self.error_label = tk.Label(
            inner, text="", bg="#131c2e",
            fg="#e53e3e", font=("Helvetica", 9))
        self.error_label.pack(pady=(4, 0))

        # Login button
        login_btn = tk.Button(
            inner, text="Sign In →",
            font=("Helvetica", 11, "bold"),
            bg="#4a90e2", fg="white",
            relief="flat", pady=10,
            cursor="hand2",
            command=self.handle_login,
        )
        login_btn.pack(fill="x", pady=(12, 0))
        login_btn.bind("<Enter>", lambda e: login_btn.config(bg="#3b7dd8"))
        login_btn.bind("<Leave>", lambda e: login_btn.config(bg="#4a90e2"))

        # Divider
        tk.Frame(inner, bg="#1e293b", height=1).pack(fill="x", pady=(24, 0))

        # Back to landing link
        back_row = tk.Frame(inner, bg="#131c2e")
        back_row.pack(pady=(14, 0))
        tk.Label(back_row, text="Not ready to sign in?",
                 fg="#64748b", bg="#131c2e",
                 font=("Helvetica", 9)).pack(side="left", padx=(0, 4))
        back_link = tk.Button(
            back_row, text="← Back to Home",
            fg="#4a90e2", bg="#131c2e",
            relief="flat", font=("Helvetica", 9, "bold"),
            cursor="hand2",
            activebackground="#131c2e", activeforeground="white",
            command=lambda: self.controller.show_frame("LandingView"),
        )
        back_link.pack(side="left")
        back_link.bind("<Enter>", lambda e: back_link.config(fg="white"))
        back_link.bind("<Leave>", lambda e: back_link.config(fg="#4a90e2"))

        # Footer — Sign Up link
        foot = tk.Frame(inner, bg="#131c2e")
        foot.pack(pady=(8, 0))
        tk.Label(foot, text="Don't have an account?",
                 fg="#64748b", bg="#131c2e",
                 font=("Helvetica", 9)).pack(side="left", padx=(0, 4))
        reg_btn = tk.Button(
            foot, text="Sign Up",
            fg="#4a90e2", bg="#131c2e",
            relief="flat", font=("Helvetica", 9, "bold"),
            cursor="hand2",
            command=lambda: self.controller.show_frame("RegisterView"),
        )
        reg_btn.pack(side="left")
        reg_btn.bind("<Enter>", lambda e: reg_btn.config(fg="white"))
        reg_btn.bind("<Leave>", lambda e: reg_btn.config(fg="#4a90e2"))

        # Keyboard shortcuts
        self.password.bind("<Return>", lambda e: self.handle_login())
        self.email.bind("<Return>",    lambda e: self.password.focus())

    def _field_label(self, parent, text):
        tk.Label(parent, text=text,
                 font=("Helvetica", 8, "bold"),
                 fg="#64748b", bg="#131c2e",
                 anchor="w").pack(fill="x", pady=(12, 3))

    def _field_entry(self, parent, show=""):
        wrap = tk.Frame(parent, bg="#0f172a",
                        highlightbackground="#1e293b", highlightthickness=1)
        wrap.pack(fill="x")
        e = tk.Entry(wrap, font=("Helvetica", 11),
                     relief="flat", bd=6,
                     bg="#0f172a", fg="white",
                     insertbackground="#4a90e2",
                     show=show)
        e.pack(fill="x")

        def on_in(_):  wrap.config(highlightbackground="#4a90e2", highlightthickness=2)
        def on_out(_): wrap.config(highlightbackground="#1e293b", highlightthickness=1)
        e.bind("<FocusIn>",  on_in)
        e.bind("<FocusOut>", on_out)
        return e

    # ── Handler ───────────────────────────────
    def handle_login(self):
        email    = self.email.get().strip().lower()
        password = self.password.get()

        if not email or not password:
            self.error_label.config(text="⚠  Please enter your email and password.")
            return

        self.error_label.config(text="")
        success, result = login_user_controller(email, password)

        if success:
            set_session(result)
            self.controller.current_user = result
            role = result.get("role", "user")
            if role == "admin":
                self.controller.show_frame("AdminDashboardView")
            else:
                self.controller.show_frame("AdminDashboardView")
        else:
            self.error_label.config(text=f"⚠  {result}")