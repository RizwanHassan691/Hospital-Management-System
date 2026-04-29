import customtkinter as ctk
from app.services.db import Database

class DashboardView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.db = Database()

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_cards()
        self.create_quick_actions()

    def create_header(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))

        title = ctk.CTkLabel(header_frame, text="Dashboard", font=ctk.CTkFont(size=28, weight="bold"))
        title.pack(side="left")

    def create_cards(self):
        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.stat_labels = {}

        card_data = [
            ("Total Patients", "patient_count", "#2196F3"),
            ("Total Doctors", "doctor_count", "#4CAF50"),
            ("Today's Appointments", "appointment_count", "#FF9800"),
            ("Total Revenue ($)", "revenue_sum", "#9C27B0")
        ]

        for i, (title, key, color) in enumerate(card_data):
            card = ctk.CTkFrame(self.cards_frame, corner_radius=15)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="ew")
            
            # Colored top border effect
            color_bar = ctk.CTkFrame(card, height=4, fg_color=color, corner_radius=0)
            color_bar.pack(fill="x", side="top")

            title_lbl = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=14))
            title_lbl.pack(pady=(15, 5))

            val_lbl = ctk.CTkLabel(card, text="...", font=ctk.CTkFont(size=32, weight="bold"))
            val_lbl.pack(pady=(0, 20))
            self.stat_labels[key] = val_lbl

    def create_quick_actions(self):
        actions_frame = ctk.CTkFrame(self)
        actions_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=20)
        actions_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        title = ctk.CTkLabel(actions_frame, text="Quick Actions", font=ctk.CTkFont(size=18, weight="bold"))
        title.grid(row=0, column=0, columnspan=4, sticky="w", padx=20, pady=10)

        actions = [
            ("Add Patient", lambda: self.controller.show_view("Patients")),
            ("Book Appointment", lambda: self.controller.show_view("Appointments")),
            ("Generate Bill", lambda: self.controller.show_view("Billing")),
            ("Add Doctor", lambda: self.controller.show_view("Doctors"))
        ]

        for i, (text, cmd) in enumerate(actions):
            btn = ctk.CTkButton(actions_frame, text=text, command=cmd, height=40, corner_radius=8)
            btn.grid(row=1, column=i, padx=20, pady=(10, 20), sticky="ew")

    def refresh_data(self):
        # Fetch data from DB
        patient_count = self.db.fetch_one("SELECT COUNT(*) as count FROM patients")['count']
        doctor_count = self.db.fetch_one("SELECT COUNT(*) as count FROM doctors")['count']
        appt_count = self.db.fetch_one("SELECT COUNT(*) as count FROM appointments WHERE date = CURRENT_DATE")['count']
        revenue = self.db.fetch_one("SELECT SUM(amount) as total FROM billing WHERE payment_status = 'Paid'")['total']
        
        revenue = revenue if revenue else 0

        self.stat_labels['patient_count'].configure(text=str(patient_count))
        self.stat_labels['doctor_count'].configure(text=str(doctor_count))
        self.stat_labels['appointment_count'].configure(text=str(appt_count))
        self.stat_labels['revenue_sum'].configure(text=f"${revenue:,.2f}")
