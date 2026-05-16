import tkinter as tk
from tkinter import messagebox

from app.controllers.auth_controller import (
    register_user_controller,
    verify_otp_controller,
)


class RegisterView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#0f172a")
        self.controller = controller
        self.pending_email = None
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
        card.place(relx=0.5, rely=0.52, anchor="center", width=420)

        # Top accent bar (green for register)
        tk.Frame(card, bg="#48bb78", height=4).pack(fill="x")

        inner = tk.Frame(card, bg="#131c2e")
        inner.pack(padx=36, pady=28, fill="x")

        # Icon + title
        tk.Label(inner, text="🏥", font=("Helvetica", 26),
                 bg="#131c2e").pack(pady=(0, 10))
        tk.Label(inner, text="Create Account",
                 font=("Georgia", 20, "bold"),
                 fg="white", bg="#131c2e").pack()
        tk.Label(inner, text="Sign up to get started",
                 font=("Helvetica", 10),
                 fg="#64748b", bg="#131c2e").pack(pady=(4, 20))

        # Name row (first + MI)
        name_row = tk.Frame(inner, bg="#131c2e")
        name_row.pack(fill="x")
        name_row.columnconfigure(0, weight=3)
        name_row.columnconfigure(1, weight=1)

        fn_col = tk.Frame(name_row, bg="#131c2e")
        fn_col.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self._field_label(fn_col, "FIRST NAME")
        self.first_name = self._field_entry(fn_col)

        mi_col = tk.Frame(name_row, bg="#131c2e")
        mi_col.grid(row=0, column=1, sticky="ew")
        self._field_label(mi_col, "M.I.")
        self.mi = self._field_entry(mi_col)

        # Last name
        self._field_label(inner, "LAST NAME")
        self.last_name = self._field_entry(inner)

        # Email
        self._field_label(inner, "EMAIL ADDRESS")
        self.email = self._field_entry(inner)

        # Password
        self._field_label(inner, "PASSWORD")
        self.password = self._field_entry(inner, show="*")

        # Error
        self.error_label = tk.Label(
            inner, text="", bg="#131c2e",
            fg="#e53e3e", font=("Helvetica", 9))
        self.error_label.pack(pady=(6, 0))

        # Submit
        reg_btn = tk.Button(
            inner, text="Create Account →",
            font=("Helvetica", 11, "bold"),
            bg="#48bb78", fg="white",
            relief="flat", pady=10,
            cursor="hand2",
            command=self.handle_register,
        )
        reg_btn.pack(fill="x", pady=(10, 0))
        reg_btn.bind("<Enter>", lambda e: reg_btn.config(bg="#38a169"))
        reg_btn.bind("<Leave>", lambda e: reg_btn.config(bg="#48bb78"))

        # Divider
        tk.Frame(inner, bg="#1e293b", height=1).pack(fill="x", pady=(20, 0))

        # Back to landing link
        back_row = tk.Frame(inner, bg="#131c2e")
        back_row.pack(pady=(14, 0))
        tk.Label(back_row, text="Not ready to sign up?",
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

        # Footer — Login link
        foot = tk.Frame(inner, bg="#131c2e")
        foot.pack(pady=(8, 0))
        tk.Label(foot, text="Already have an account?",
                 fg="#64748b", bg="#131c2e",
                 font=("Helvetica", 9)).pack(side="left", padx=(0, 4))
        log_btn = tk.Button(
            foot, text="Login",
            fg="#4a90e2", bg="#131c2e",
            relief="flat", font=("Helvetica", 9, "bold"),
            cursor="hand2",
            command=lambda: self.controller.show_frame("LoginView"),
        )
        log_btn.pack(side="left")
        log_btn.bind("<Enter>", lambda e: log_btn.config(fg="white"))
        log_btn.bind("<Leave>", lambda e: log_btn.config(fg="#4a90e2"))

    def _field_label(self, parent, text):
        tk.Label(parent, text=text,
                 font=("Helvetica", 8, "bold"),
                 fg="#64748b", bg="#131c2e",
                 anchor="w").pack(fill="x", pady=(10, 3))

    def _field_entry(self, parent, show=""):
        wrap = tk.Frame(parent, bg="#0f172a",
                        highlightbackground="#1e293b", highlightthickness=1)
        wrap.pack(fill="x")
        e = tk.Entry(wrap, font=("Helvetica", 11),
                     relief="flat", bd=6,
                     bg="#0f172a", fg="white",
                     insertbackground="#48bb78",
                     show=show)
        e.pack(fill="x")

        def on_in(_):  wrap.config(highlightbackground="#48bb78", highlightthickness=2)
        def on_out(_): wrap.config(highlightbackground="#1e293b", highlightthickness=1)
        e.bind("<FocusIn>",  on_in)
        e.bind("<FocusOut>", on_out)
        return e

    # ── Validation ────────────────────────────
    def _validate(self, fname, mi, lname, email, password):
        if not fname or not lname or not email or not password:
            return "First name, last name, email, and password are required."
        if len(password) < 6:
            return "Password must be at least 6 characters."
        if "@" not in email or "." not in email:
            return "Please enter a valid email address."
        if mi and len(mi) > 1:
            return "Middle initial must be a single letter."
        return None

    # ── Register handler ──────────────────────
    def handle_register(self):
        fname    = self.first_name.get().strip().capitalize()
        mi       = self.mi.get().strip().upper()[:1]
        lname    = self.last_name.get().strip().capitalize()
        email    = self.email.get().strip().lower()
        password = self.password.get()

        error = self._validate(fname, mi, lname, email, password)
        if error:
            self.error_label.config(text=f"⚠  {error}")
            return

        self.error_label.config(text="")
        success, message = register_user_controller(fname, mi, lname, email, password)

        if success:
            self.pending_email = email
            self.show_otp_popup()
        else:
            self.error_label.config(text=f"⚠  {message}")

    # ── OTP popup ─────────────────────────────
    def show_otp_popup(self):
        # Overlay
        overlay = tk.Toplevel(self)
        overlay.overrideredirect(True)
        overlay.attributes("-alpha", 0.55)
        overlay.configure(bg="black")
        overlay.geometry(f"{self.winfo_screenwidth()}x{self.winfo_screenheight()}+0+0")
        overlay.lift()

        # Popup
        popup = tk.Toplevel(self)
        popup.title("")
        popup.overrideredirect(True)
        popup.configure(bg="#131c2e")
        popup.attributes("-topmost", True)
        popup.grab_set()

        W, H = 380, 360
        popup.update_idletasks()
        sw = popup.winfo_screenwidth()
        sh = popup.winfo_screenheight()
        popup.geometry(f"{W}x{H}+{(sw - W) // 2}+{(sh - H) // 2}")

        def on_close():
            overlay.destroy()
            popup.destroy()

        overlay.bind("<Button-1>", lambda e: on_close())

        # Accent bar
        tk.Frame(popup, bg="#48bb78", height=4).pack(fill="x")

        # Thin border effect
        outer = tk.Frame(popup, bg="#1e293b", padx=1, pady=1)
        outer.pack(fill="both", expand=True)
        popup_inner = tk.Frame(outer, bg="#131c2e")
        popup_inner.pack(fill="both", expand=True)

        inner = tk.Frame(popup_inner, bg="#131c2e")
        inner.pack(padx=32, pady=28, fill="x")

        tk.Label(inner, text="✉️", font=("Helvetica", 30),
                 bg="#131c2e").pack(pady=(0, 10))
        tk.Label(inner, text="Check Your Email",
                 font=("Georgia", 16, "bold"),
                 fg="white", bg="#131c2e").pack()
        tk.Label(inner,
                 text=f"A 6-digit code was sent to\n{self.pending_email}",
                 font=("Helvetica", 10),
                 fg="#64748b", bg="#131c2e",
                 justify="center").pack(pady=(6, 20))

        # OTP entry
        otp_wrap = tk.Frame(inner, bg="#0f172a",
                            highlightbackground="#1e293b", highlightthickness=1)
        otp_wrap.pack(fill="x")
        otp_entry = tk.Entry(
            otp_wrap, font=("Helvetica", 20),
            justify="center",
            relief="flat", bd=8,
            bg="#0f172a", fg="white",
            insertbackground="#48bb78",
        )
        otp_entry.pack(fill="x")
        otp_entry.focus()

        def on_in(_):  otp_wrap.config(highlightbackground="#48bb78", highlightthickness=2)
        def on_out(_): otp_wrap.config(highlightbackground="#1e293b", highlightthickness=1)
        otp_entry.bind("<FocusIn>",  on_in)
        otp_entry.bind("<FocusOut>", on_out)

        otp_error = tk.Label(inner, text="", bg="#131c2e",
                             fg="#e53e3e", font=("Helvetica", 9))
        otp_error.pack(pady=(6, 0))

        def submit_otp():
            entered = otp_entry.get().strip()
            if len(entered) != 6 or not entered.isdigit():
                otp_error.config(text="⚠  Please enter a valid 6-digit code.")
                return
            success, message = verify_otp_controller(self.pending_email, entered)
            if success:
                on_close()
                messagebox.showinfo("Verified!", "✅ Account verified! You can now log in.")
                self.controller.show_frame("LoginView")
            else:
                otp_error.config(text=f"⚠  {message}")

        otp_entry.bind("<Return>", lambda e: submit_otp())

        verify_btn = tk.Button(
            inner, text="Verify Email →",
            font=("Helvetica", 11, "bold"),
            bg="#48bb78", fg="white",
            relief="flat", pady=10,
            cursor="hand2",
            command=submit_otp,
        )
        verify_btn.pack(fill="x", pady=(12, 0))
        verify_btn.bind("<Enter>", lambda e: verify_btn.config(bg="#38a169"))
        verify_btn.bind("<Leave>", lambda e: verify_btn.config(bg="#48bb78"))

        tk.Label(inner, text="Didn't receive it? Check your spam folder.",
                 fg="#475569", bg="#131c2e",
                 font=("Helvetica", 9)).pack(pady=(10, 0))