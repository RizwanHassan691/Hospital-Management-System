import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox
from app.services.db import Database

class MedicalRecordView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.db = Database()

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.create_header()
        self.create_search_bar()
        self.create_table()
        self.create_action_buttons()

    def create_header(self):
        title = ctk.CTkLabel(self, text="Medical Records", font=ctk.CTkFont(size=24, weight="bold"))
        title.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

    def create_search_bar(self):
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Search by Patient Name...", width=300)
        self.search_entry.pack(side="left", padx=(0, 10))
        
        search_btn = ctk.CTkButton(search_frame, text="Search", command=self.search_records, width=100)
        search_btn.pack(side="left")
        
        clear_btn = ctk.CTkButton(search_frame, text="Clear", command=self.refresh_data, width=100, fg_color="gray")
        clear_btn.pack(side="left", padx=10)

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

        columns = ("ID", "Patient", "Diagnosis", "Treatment", "Date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Treeview")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")
        self.tree.column("ID", width=50)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def create_action_buttons(self):
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=20)

        add_btn = ctk.CTkButton(btn_frame, text="Add Record", command=self.open_form)
        add_btn.pack(side="left", padx=(0, 10))

        view_btn = ctk.CTkButton(btn_frame, text="View Notes", command=self.view_notes)
        view_btn.pack(side="left", padx=10)

        delete_btn = ctk.CTkButton(btn_frame, text="Delete", fg_color="#D32F2F", hover_color="#B71C1C", command=self.delete_record)
        delete_btn.pack(side="left", padx=10)

    def refresh_data(self):
        self.search_entry.delete(0, 'end')
        query = """
            SELECT m.id, p.name as patient_name, m.diagnosis, m.treatment, m.created_at, m.notes
            FROM medical_records m
            JOIN patients p ON m.patient_id = p.id
            ORDER BY m.id DESC
        """
        records = self.db.fetch_all(query)
        self.populate_table(records)

    def search_records(self):
        term = self.search_entry.get().strip()
        query = """
            SELECT m.id, p.name as patient_name, m.diagnosis, m.treatment, m.created_at, m.notes
            FROM medical_records m
            JOIN patients p ON m.patient_id = p.id
            WHERE p.name LIKE %s OR m.diagnosis LIKE %s
        """
        val = (f"%{term}%", f"%{term}%")
        records = self.db.fetch_all(query, val)
        self.populate_table(records)

    def populate_table(self, data):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in data:
            date_str = str(row['created_at']).split()[0] if row['created_at'] else ""
            self.tree.insert("", "end", values=(
                row['id'], row['patient_name'], row['diagnosis'], 
                row['treatment'], date_str
            ), tags=(row['notes'],))

    def view_notes(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a record.")
            return
            
        notes = self.tree.item(selected[0])['tags'][0]
        patient = self.tree.item(selected[0])['values'][1]
        
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Notes for {patient}")
        dialog.geometry("400x300")
        
        dialog.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() // 2) - (400 // 2)
        y = self.winfo_rooty() + (self.winfo_height() // 2) - (300 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        text = ctk.CTkTextbox(dialog, width=360, height=260)
        text.pack(padx=20, pady=20)
        text.insert("1.0", notes if notes != "None" else "No notes available.")
        text.configure(state="disabled")

    def delete_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a record to delete.")
            return
        
        record_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete record ID {record_id}?"):
            self.db.execute_query("DELETE FROM medical_records WHERE id = %s", (record_id,))
            self.refresh_data()
            messagebox.showinfo("Success", "Record deleted successfully.")

    def open_form(self):
        form = MedicalRecordForm(self)
        form.grab_set()

class MedicalRecordForm(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.db = Database()

        self.title("Add Medical Record")
        self.geometry("500x550")
        self.resizable(False, False)
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (500 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (550 // 2)
        self.geometry(f"+{x}+{y}")

        self.create_widgets()

    def create_widgets(self):
        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        title_lbl = ctk.CTkLabel(frame, text="New Medical Record", font=ctk.CTkFont(size=20, weight="bold"))
        title_lbl.pack(pady=20)

        patients = self.db.fetch_all("SELECT id, name FROM patients")
        self.patient_dict = {f"{p['name']} (ID: {p['id']})": p['id'] for p in patients}

        if not self.patient_dict:
            messagebox.showerror("Error", "No patients found.")
            self.destroy()
            return

        self.patient_var = ctk.StringVar(value=list(self.patient_dict.keys())[0])
        self.patient_menu = ctk.CTkOptionMenu(frame, variable=self.patient_var, values=list(self.patient_dict.keys()), width=400)
        self.patient_menu.pack(pady=10)

        self.diagnosis_entry = ctk.CTkEntry(frame, placeholder_text="Diagnosis", width=400)
        self.diagnosis_entry.pack(pady=10)

        self.treatment_entry = ctk.CTkEntry(frame, placeholder_text="Treatment / Prescriptions", width=400)
        self.treatment_entry.pack(pady=10)
        
        ctk.CTkLabel(frame, text="Notes:").pack(anchor="w", padx=30)
        self.notes_text = ctk.CTkTextbox(frame, width=400, height=100)
        self.notes_text.pack(pady=10)

        save_btn = ctk.CTkButton(frame, text="Save Record", command=self.save_data, width=400)
        save_btn.pack(pady=30)

    def save_data(self):
        patient_id = self.patient_dict.get(self.patient_var.get())
        diagnosis = self.diagnosis_entry.get().strip()
        treatment = self.treatment_entry.get().strip()
        notes = self.notes_text.get("1.0", "end-1c").strip()

        if not all([patient_id, diagnosis, treatment]):
            messagebox.showwarning("Validation Error", "Patient, Diagnosis and Treatment are required.")
            return

        query = "INSERT INTO medical_records (patient_id, diagnosis, treatment, notes) VALUES (%s, %s, %s, %s)"
        self.db.execute_query(query, (patient_id, diagnosis, treatment, notes))
        messagebox.showinfo("Success", "Medical record added successfully.")

        self.parent.refresh_data()
        self.destroy()
