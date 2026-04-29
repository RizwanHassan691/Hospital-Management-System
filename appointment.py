import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox
from app.services.db import Database

class AppointmentView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.db = Database()

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_filters()
        self.create_table()
        self.create_action_buttons()

    def create_header(self):
        title = ctk.CTkLabel(self, text="Appointment System", font=ctk.CTkFont(size=24, weight="bold"))
        title.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

    def create_filters(self):
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        
        self.status_var = ctk.StringVar(value="All")
        status_menu = ctk.CTkOptionMenu(filter_frame, variable=self.status_var, 
                                        values=["All", "Scheduled", "Completed", "Cancelled"],
                                        command=self.filter_appointments, width=150)
        status_menu.pack(side="left", padx=(0, 10))
        
        refresh_btn = ctk.CTkButton(filter_frame, text="Refresh", command=self.refresh_data, width=100)
        refresh_btn.pack(side="left")

    def create_table(self):
        table_frame = ctk.CTkFrame(self)
        table_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", 
                        background="#2b2b2b",
                        foreground="white",
                        rowheight=30,
                        fieldbackground="#2b2b2b",
                        bordercolor="#343638",
                        borderwidth=0)
        style.map('Treeview', background=[('selected', '#1f538d')])
        style.configure("Treeview.Heading",
                        background="#565b5e",
                        foreground="white",
                        relief="flat",
                        font=('Arial', 10, 'bold'))
        style.map("Treeview.Heading", background=[('active', '#3484F0')])

        columns = ("ID", "Patient", "Doctor", "Date", "Time", "Status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Treeview")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150 if col in ("Patient", "Doctor") else 100, anchor="center")
        self.tree.column("ID", width=50)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def create_action_buttons(self):
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=20)

        book_btn = ctk.CTkButton(btn_frame, text="Book Appointment", command=self.open_form)
        book_btn.pack(side="left", padx=(0, 10))

        status_btn = ctk.CTkButton(btn_frame, text="Change Status", command=self.change_status)
        status_btn.pack(side="left", padx=10)

        delete_btn = ctk.CTkButton(btn_frame, text="Delete", fg_color="#D32F2F", hover_color="#B71C1C", command=self.delete_appointment)
        delete_btn.pack(side="left", padx=10)

    def refresh_data(self):
        self.status_var.set("All")
        self.filter_appointments("All")

    def filter_appointments(self, status):
        query = """
            SELECT a.id, p.name as patient_name, d.name as doctor_name, a.date, a.time, a.status 
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
        """
        
        if status != "All":
            query += f" WHERE a.status = '{status}'"
            
        query += " ORDER BY a.date DESC, a.time DESC"
        
        appointments = self.db.fetch_all(query)
        self.populate_table(appointments)

    def populate_table(self, data):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in data:
            self.tree.insert("", "end", values=(
                row['id'], row['patient_name'], row['doctor_name'], 
                row['date'], row['time'], row['status']
            ))

    def change_status(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an appointment.")
            return
            
        appt_id = self.tree.item(selected[0])['values'][0]
        current_status = self.tree.item(selected[0])['values'][5]
        
        dialog = StatusDialog(self, appt_id, current_status)
        dialog.grab_set()

    def delete_appointment(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an appointment to delete.")
            return
        
        appt_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete appointment ID {appt_id}?"):
            self.db.execute_query("DELETE FROM appointments WHERE id = %s", (appt_id,))
            self.refresh_data()
            messagebox.showinfo("Success", "Appointment deleted successfully.")

    def open_form(self):
        form = AppointmentForm(self)
        form.grab_set()

class StatusDialog(ctk.CTkToplevel):
    def __init__(self, parent, appt_id, current_status):
        super().__init__(parent)
        self.parent = parent
        self.appt_id = appt_id
        self.db = Database()

        self.title("Change Status")
        self.geometry("300x200")
        self.resizable(False, False)
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (300 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (200 // 2)
        self.geometry(f"+{x}+{y}")

        ctk.CTkLabel(self, text="Select New Status:", font=ctk.CTkFont(size=16)).pack(pady=20)
        
        self.status_var = ctk.StringVar(value=current_status)
        status_menu = ctk.CTkOptionMenu(self, variable=self.status_var, 
                                        values=["Scheduled", "Completed", "Cancelled"], width=200)
        status_menu.pack(pady=10)

        ctk.CTkButton(self, text="Update", command=self.update_status, width=200).pack(pady=20)

    def update_status(self):
        new_status = self.status_var.get()
        query = "UPDATE appointments SET status=%s WHERE id=%s"
        self.db.execute_query(query, (new_status, self.appt_id))
        self.parent.filter_appointments(self.parent.status_var.get())
        self.destroy()

class AppointmentForm(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.db = Database()

        self.title("Book Appointment")
        self.geometry("400x450")
        self.resizable(False, False)
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (400 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (450 // 2)
        self.geometry(f"+{x}+{y}")

        self.create_widgets()

    def create_widgets(self):
        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        title_lbl = ctk.CTkLabel(frame, text="Book Appointment", font=ctk.CTkFont(size=20, weight="bold"))
        title_lbl.pack(pady=20)

        # Fetch patients and doctors
        patients = self.db.fetch_all("SELECT id, name FROM patients")
        doctors = self.db.fetch_all("SELECT id, name, specialization FROM doctors")

        self.patient_dict = {f"{p['name']} (ID: {p['id']})": p['id'] for p in patients}
        self.doctor_dict = {f"{d['name']} ({d['specialization']})": d['id'] for d in doctors}

        if not self.patient_dict or not self.doctor_dict:
            messagebox.showerror("Error", "Need at least one patient and one doctor to book an appointment.")
            self.destroy()
            return

        self.patient_var = ctk.StringVar(value=list(self.patient_dict.keys())[0])
        self.patient_menu = ctk.CTkOptionMenu(frame, variable=self.patient_var, values=list(self.patient_dict.keys()), width=300)
        self.patient_menu.pack(pady=10)

        self.doctor_var = ctk.StringVar(value=list(self.doctor_dict.keys())[0])
        self.doctor_menu = ctk.CTkOptionMenu(frame, variable=self.doctor_var, values=list(self.doctor_dict.keys()), width=300)
        self.doctor_menu.pack(pady=10)

        self.date_entry = ctk.CTkEntry(frame, placeholder_text="Date (YYYY-MM-DD)", width=300)
        self.date_entry.pack(pady=10)

        self.time_entry = ctk.CTkEntry(frame, placeholder_text="Time (HH:MM)", width=300)
        self.time_entry.pack(pady=10)

        save_btn = ctk.CTkButton(frame, text="Book", command=self.save_data, width=300)
        save_btn.pack(pady=30)

    def save_data(self):
        patient_id = self.patient_dict.get(self.patient_var.get())
        doctor_id = self.doctor_dict.get(self.doctor_var.get())
        date = self.date_entry.get().strip()
        time = self.time_entry.get().strip()

        if not all([patient_id, doctor_id, date, time]):
            messagebox.showwarning("Validation Error", "All fields are required.")
            return

        query = "INSERT INTO appointments (patient_id, doctor_id, date, time, status) VALUES (%s, %s, %s, %s, 'Scheduled')"
        self.db.execute_query(query, (patient_id, doctor_id, date, time))
        messagebox.showinfo("Success", "Appointment booked successfully.")

        self.parent.refresh_data()
        self.destroy()
