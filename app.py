import tkinter as tk

from app.views.landing_view import LandingView
from app.views.login_view import LoginView
from app.views.register_view import RegisterView
from app.views.admin.admin_dashboard_view import AdminDashboardView
from app.views.admin.admin_inventory_view import InventoryView
from app.views.admin.admin_medical_records_view import MedicalRecordsView
from app.views.admin.admin_announcements_view import AnnouncementsView
from app.views.admin.admin_first_aid_view import FirstAidView
from app.views.admin.admin_emergency_view import EmergencyView


class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Community Health Monitoring System")
        self.geometry("1100x700")
        self.minsize(900, 600)

        # In-memory session (replaces Flask session)
        self.current_user = None

        # ── Container holds all frames stacked ──
        container = tk.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        # ── Register all pages ──────────────────
        pages = (
            LandingView,
            LoginView,
            RegisterView,
            AdminDashboardView,
            InventoryView,
            MedicalRecordsView,
            AnnouncementsView,
            FirstAidView,
            EmergencyView,
        )

        for F in pages:
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        # ── Default page ────────────────────────
        self.show_frame("LandingView")

    def show_frame(self, page_name):
        """Raise a frame by its class name."""
        frame = self.frames.get(page_name)
        if frame:
            frame.tkraise()
            # Auto-refresh dashboard whenever it becomes visible
            if page_name == "AdminDashboardView" and hasattr(frame, "_refresh_all"):
                frame._refresh_all()
        else:
            print(f"⚠ Frame '{page_name}' not found. Is it registered in app.py?")

    def logout(self):
        """Clear session and return to landing page."""
        from app.controllers.auth_controller import clear_session

        clear_session()
        self.current_user = None
        self.show_frame("LandingView")


if __name__ == "__main__":
    app = App()
    app.mainloop()
