import customtkinter as ctk
import tkinter.messagebox as messagebox
from PIL import Image
import os
from app.services.auth import AuthService

class LoginView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.auth_service = AuthService()

        # Configure layout
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.create_widgets()

    def create_widgets(self):
        # Center Frame
        self.center_frame = ctk.CTkFrame(self, corner_radius=15)
        self.center_frame.grid(row=0, column=0, padx=20, pady=20)

        # Title
        self.title_lbl = ctk.CTkLabel(self.center_frame, text="Hospital Management\nSystem", 
                                      font=ctk.CTkFont(size=24, weight="bold"))
        self.title_lbl.pack(pady=(30, 20), padx=40)

        # Username
        self.user_entry = ctk.CTkEntry(self.center_frame, placeholder_text="Username", width=250, height=40)
        self.user_entry.pack(pady=(10, 10), padx=40)

        # Password
        self.pass_entry = ctk.CTkEntry(self.center_frame, placeholder_text="Password", width=250, height=40, show="*")
        self.pass_entry.pack(pady=(10, 20), padx=40)

        # Login Button
        self.login_btn = ctk.CTkButton(self.center_frame, text="Login", width=250, height=40, 
                                       command=self.handle_login, corner_radius=8)
        self.login_btn.pack(pady=(0, 30), padx=40)

        # Bind enter key
        self.parent.bind('<Return>', lambda event: self.handle_login())

    def handle_login(self):
        username = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        success, result = self.auth_service.login(username, password)
        
        if success:
            user = result
            self.parent.unbind('<Return>') # Remove binding
            self.parent.show_main_window(user)
        else:
            messagebox.showerror("Login Failed", result)
