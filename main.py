import customtkinter as ctk
import tkinter.messagebox as messagebox
import sys
import os

# Add the project root to sys.path if not running from root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.views.login import LoginView
from app.views.main_window import MainWindow

# Configure CustomTkinter
ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class Application(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Hospital Management System")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        
        self.current_view = None
        self.current_user = None # Store logged in user details
        
        self.show_login()

    def switch_view(self, view_class, *args, **kwargs):
        """Switch the current view to the given view_class"""
        if self.current_view:
            self.current_view.destroy()
            
        self.current_view = view_class(self, *args, **kwargs)
        self.current_view.pack(fill=ctk.BOTH, expand=True)

    def show_login(self):
        """Navigate to Login screen"""
        self.current_user = None
        self.switch_view(LoginView)

    def show_main_window(self, user):
        """Navigate to Main Window (Sidebar + Dashboard)"""
        self.current_user = user
        self.switch_view(MainWindow)

if __name__ == "__main__":
    app = Application()
    app.mainloop()
