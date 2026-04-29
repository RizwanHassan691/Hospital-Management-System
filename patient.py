import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox
from app.services.db import Database

class PatientView(ctk.CTkFrame):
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
        title = ctk.CTkLabel(self, text="Patient Management", font=ctk.CTkFont(size=24, weight="bold"))
        title.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

    def create_search_bar(self):
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Search by Name or Phone...", width=300)
        self.search_entry.pack(side="left", padx=(0, 10))
        
        search_btn = ctk.CTkButton(search_frame, text="Search", command=self.search_patients, width=100)
        search_btn.pack(side="left")
        
        clear_btn = ctk.CTkButton(search_frame, text="Clear", command=self.refresh_data, width=100, fg_color="gray")
        clear_btn.pack(side="left", padx=10)

    def create_table(self):
        table_frame = ctk.CTkFrame(self)
        table_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Style Treeview for Dark Mode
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

        columns = ("ID", "Name", "Age", "Gender", "Phone", "Address")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Treeview")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100 if col != "Address" else 250, anchor="center")
        self.tree.column("ID", width=50)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def create_action_buttons(self):
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=20)

        add_btn = ctk.CTkButton(btn_frame, text="Add Patient", command=self.open_form)
        add_btn.pack(side="left", padx=(0, 10))

        update_btn = ctk.CTkButton(btn_frame, text="Edit Patient", command=lambda: self.open_form(edit=True))
        update_btn.pack(side="left", padx=10)

        delete_btn = ctk.CTkButton(btn_frame, text="Delete Patient", fg_color="#D32F2F", hover_color="#B71C1C", command=self.delete_patient)
        delete_btn.pack(side="left", padx=10)

    def refresh_data(self):
        self.search_entry.delete(0, 'end')
        query = "SELECT * FROM patients ORDER BY id DESC"
        patients = self.db.fetch_all(query)
        self.populate_table(patients)

    def search_patients(self):
        term = self.search_entry.get().strip()
        query = "SELECT * FROM patients WHERE name LIKE %s OR phone LIKE %s"
        val = (f"%{term}%", f"%{term}%")
        patients = self.db.fetch_all(query, val)
        self.populate_table(patients)

    def populate_table(self, data):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in data:
            self.tree.insert("", "end", values=(row['id'], row['name'], row['age'], row['gender'], row['phone'], row['address']))

    def delete_patient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a patient to delete.")
            return
        
        patient_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete patient ID {patient_id}?"):
            self.db.execute_query("DELETE FROM patients WHERE id = %s", (patient_id,))
            self.refresh_data()
            messagebox.showinfo("Success", "Patient deleted successfully.")

    def open_form(self, edit=False):
        patient_data = None
        if edit:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a patient to edit.")
                return
            patient_data = self.tree.item(selected[0])['values']

        form = PatientForm(self, patient_data)
        form.grab_set()

class PatientForm(ctk.CTkToplevel):
    def __init__(self, parent, patient_data=None):
        super().__init__(parent)
        self.parent = parent
        self.patient_data = patient_data
        self.db = Database()

        self.title("Edit Patient" if patient_data else "Add Patient")
        self.geometry("400x500")
        self.resizable(False, False)
        
        # Center the window
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (400 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (500 // 2)
        self.geometry(f"+{x}+{y}")

        self.create_widgets()

    def create_widgets(self):
        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        title_lbl = ctk.CTkLabel(frame, text="Patient Details", font=ctk.CTkFont(size=20, weight="bold"))
        title_lbl.pack(pady=20)

        self.name_entry = ctk.CTkEntry(frame, placeholder_text="Full Name", width=300)
        self.name_entry.pack(pady=10)

        self.age_entry = ctk.CTkEntry(frame, placeholder_text="Age", width=300)
        self.age_entry.pack(pady=10)

        self.gender_var = ctk.StringVar(value="Male")
        gender_menu = ctk.CTkOptionMenu(frame, variable=self.gender_var, values=["Male", "Female", "Other"], width=300)
        gender_menu.pack(pady=10)

        self.phone_entry = ctk.CTkEntry(frame, placeholder_text="Phone Number", width=300)
        self.phone_entry.pack(pady=10)

        self.address_entry = ctk.CTkEntry(frame, placeholder_text="Address", width=300)
        self.address_entry.pack(pady=10)

        btn_text = "Update" if self.patient_data else "Save"
        save_btn = ctk.CTkButton(frame, text=btn_text, command=self.save_data, width=300)
        save_btn.pack(pady=30)

        if self.patient_data:
            self.name_entry.insert(0, self.patient_data[1])
            self.age_entry.insert(0, str(self.patient_data[2]))
            self.gender_var.set(self.patient_data[3])
            self.phone_entry.insert(0, str(self.patient_data[4]))
            self.address_entry.insert(0, self.patient_data[5])

    def save_data(self):
        name = self.name_entry.get().strip()
        age = self.age_entry.get().strip()
        gender = self.gender_var.get()
        phone = self.phone_entry.get().strip()
        address = self.address_entry.get().strip()

        if not all([name, age, phone, address]):
            messagebox.showwarning("Validation Error", "All fields are required.")
            return

        try:
            age = int(age)
        except ValueError:
            messagebox.showwarning("Validation Error", "Age must be a number.")
            return

        if self.patient_data:
            query = "UPDATE patients SET name=%s, age=%s, gender=%s, phone=%s, address=%s WHERE id=%s"
            self.db.execute_query(query, (name, age, gender, phone, address, self.patient_data[0]))
            messagebox.showinfo("Success", "Patient updated successfully.")
        else:
            query = "INSERT INTO patients (name, age, gender, phone, address) VALUES (%s, %s, %s, %s, %s)"
            self.db.execute_query(query, (name, age, gender, phone, address))
            messagebox.showinfo("Success", "Patient added successfully.")

        self.parent.refresh_data()
        self.destroy()
