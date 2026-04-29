import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
from app.services.db import Database
import os
import subprocess
from datetime import datetime

class SettingsView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.db = Database()
        self.user = controller.parent.current_user

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure((0, 1), weight=1)

        self.create_theme_settings()
        self.create_account_settings()
        self.create_db_settings()

    def create_theme_settings(self):
        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)

        title = ctk.CTkLabel(frame, text="Appearance", font=ctk.CTkFont(size=20, weight="bold"))
        title.pack(pady=(20, 30), padx=20, anchor="w")

        theme_lbl = ctk.CTkLabel(frame, text="Theme Mode:")
        theme_lbl.pack(pady=(10, 5), padx=20, anchor="w")
        
        self.theme_var = ctk.StringVar(value=ctk.get_appearance_mode())
        theme_menu = ctk.CTkOptionMenu(frame, variable=self.theme_var, 
                                       values=["Dark", "Light", "System"],
                                       command=self.change_theme, width=200)
        theme_menu.pack(pady=5, padx=20, anchor="w")

        color_lbl = ctk.CTkLabel(frame, text="Color Theme:")
        color_lbl.pack(pady=(20, 5), padx=20, anchor="w")
        
        self.color_var = ctk.StringVar(value="blue")
        color_menu = ctk.CTkOptionMenu(frame, variable=self.color_var, 
                                       values=["blue", "green", "dark-blue"],
                                       command=self.change_color, width=200)
        color_menu.pack(pady=5, padx=20, anchor="w")

    def create_account_settings(self):
        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

        title = ctk.CTkLabel(frame, text="Account Settings", font=ctk.CTkFont(size=20, weight="bold"))
        title.pack(pady=(20, 30), padx=20, anchor="w")

        ctk.CTkLabel(frame, text=f"Logged in as: {self.user.username}").pack(pady=5, padx=20, anchor="w")
        ctk.CTkLabel(frame, text=f"Role: {self.user.role.title()}").pack(pady=(0, 20), padx=20, anchor="w")

        ctk.CTkLabel(frame, text="Change Password:").pack(pady=(10, 5), padx=20, anchor="w")
        
        self.old_pass = ctk.CTkEntry(frame, placeholder_text="Current Password", show="*", width=250)
        self.old_pass.pack(pady=5, padx=20, anchor="w")

        self.new_pass = ctk.CTkEntry(frame, placeholder_text="New Password", show="*", width=250)
        self.new_pass.pack(pady=5, padx=20, anchor="w")

        btn = ctk.CTkButton(frame, text="Update Password", command=self.update_password, width=250)
        btn.pack(pady=20, padx=20, anchor="w")

    def create_db_settings(self):
        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=20, pady=(0, 20))

        title = ctk.CTkLabel(frame, text="Database Management", font=ctk.CTkFont(size=20, weight="bold"))
        title.pack(pady=(20, 20), padx=20, anchor="w")

        btn = ctk.CTkButton(frame, text="Backup Database", command=self.backup_database, width=250, 
                            fg_color="#FF9800", hover_color="#F57C00")
        btn.pack(pady=10, padx=20, anchor="w")
        
        ctk.CTkLabel(frame, text="Note: Requires mysqldump installed on your system path.", 
                     font=ctk.CTkFont(size=10)).pack(padx=20, anchor="w")

    def change_theme(self, choice):
        ctk.set_appearance_mode(choice)

    def change_color(self, choice):
        ctk.set_default_color_theme(choice)
        messagebox.showinfo("Theme Changed", "Application needs to be restarted for color theme to take full effect.")

    def update_password(self):
        old_p = self.old_pass.get()
        new_p = self.new_pass.get()

        if not old_p or not new_p:
            messagebox.showwarning("Warning", "Please enter both current and new password.")
            return

        # Verify old password
        query = "SELECT id FROM users WHERE id=%s AND password=%s"
        result = self.db.fetch_one(query, (self.user.id, old_p))

        if not result:
            messagebox.showerror("Error", "Incorrect current password.")
            return

        # Update password
        update_query = "UPDATE users SET password=%s WHERE id=%s"
        self.db.execute_query(update_query, (new_p, self.user.id))
        
        messagebox.showinfo("Success", "Password updated successfully. Please login again.")
        self.controller.parent.show_login()

    def backup_database(self):
        if self.user.role != "admin":
            messagebox.showerror("Permission Denied", "Only administrators can backup the database.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".sql",
            initialfile=f"hospital_db_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql",
            title="Save Database Backup",
            filetypes=(("SQL files", "*.sql"), ("All files", "*.*"))
        )

        if not file_path:
            return

        try:
            # Assuming mysql is local and accessible without password prompt in command line for this lab,
            # or uses the configured db connection details.
            # For this python lab we use a basic subprocess call. It may fail if mysqldump is not in PATH.
            db_config = self.db.config
            cmd = f"mysqldump -u {db_config['user']} "
            if db_config['password']:
                cmd += f"-p{db_config['password']} "
            cmd += f"{db_config['database']} > \"{file_path}\""
            
            # Using shell=True for output redirection. Windows specific.
            subprocess.run(cmd, shell=True, check=True)
            
            messagebox.showinfo("Success", f"Database backed up successfully to:\n{file_path}")
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Error", f"Failed to backup database.\nMake sure mysqldump is installed and accessible.\n{str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
