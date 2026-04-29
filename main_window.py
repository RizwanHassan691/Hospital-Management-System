import customtkinter as ctk
from app.views.dashboard import DashboardView
from app.views.patient import PatientView
from app.views.doctor import DoctorView
from app.views.appointment import AppointmentView
from app.views.medical_record import MedicalRecordView
from app.views.billing import BillingView
from app.views.reports import ReportsView
from app.views.settings import SettingsView

class MainWindow(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.user = parent.current_user

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.create_sidebar()
        
        # Content frame
        self.content_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        self.current_view = None
        self.views = {}
        
        self.show_view("Dashboard")

    def create_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(10, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="HMS", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))

        # Navigation buttons
        nav_items = [
            ("Dashboard", "Dashboard"),
            ("Patients", "Patients"),
            ("Doctors", "Doctors"),
            ("Appointments", "Appointments"),
            ("Medical Records", "Medical Records"),
            ("Billing", "Billing"),
            ("Reports", "Reports"),
            ("Settings", "Settings"),
        ]

        self.nav_buttons = {}
        for i, (text, view_name) in enumerate(nav_items, start=1):
            btn = ctk.CTkButton(self.sidebar_frame, text=text, anchor="w", fg_color="transparent", 
                                text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"),
                                command=lambda name=view_name: self.show_view(name))
            btn.grid(row=i, column=0, padx=20, pady=5, sticky="ew")
            self.nav_buttons[view_name] = btn

        self.user_label = ctk.CTkLabel(self.sidebar_frame, text=f"User: {self.user.username}\nRole: {self.user.role.title()}", 
                                       font=ctk.CTkFont(size=12))
        self.user_label.grid(row=11, column=0, padx=20, pady=(10, 0))

        self.logout_btn = ctk.CTkButton(self.sidebar_frame, text="Logout", command=self.parent.show_login,
                                        fg_color="#D32F2F", hover_color="#B71C1C")
        self.logout_btn.grid(row=12, column=0, padx=20, pady=20)

    def show_view(self, view_name):
        if self.current_view:
            self.current_view.grid_forget()

        # Update button colors
        for name, btn in self.nav_buttons.items():
            if name == view_name:
                btn.configure(fg_color=("gray75", "gray25"))
            else:
                btn.configure(fg_color="transparent")

        # Lazy load views
        if view_name not in self.views:
            if view_name == "Dashboard":
                self.views[view_name] = DashboardView(self.content_frame, self)
            elif view_name == "Patients":
                self.views[view_name] = PatientView(self.content_frame, self)
            elif view_name == "Doctors":
                self.views[view_name] = DoctorView(self.content_frame, self)
            elif view_name == "Appointments":
                self.views[view_name] = AppointmentView(self.content_frame, self)
            elif view_name == "Medical Records":
                self.views[view_name] = MedicalRecordView(self.content_frame, self)
            elif view_name == "Billing":
                self.views[view_name] = BillingView(self.content_frame, self)
            elif view_name == "Reports":
                self.views[view_name] = ReportsView(self.content_frame, self)
            elif view_name == "Settings":
                self.views[view_name] = SettingsView(self.content_frame, self)

        self.current_view = self.views[view_name]
        self.current_view.grid(row=0, column=0, sticky="nsew")
        
        # Call refresh method if it exists
        if hasattr(self.current_view, 'refresh_data'):
            self.current_view.refresh_data()
