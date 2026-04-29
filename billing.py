import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox
from app.services.db import Database

class BillingView(ctk.CTkFrame):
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
        title = ctk.CTkLabel(self, text="Billing System", font=ctk.CTkFont(size=24, weight="bold"))
        title.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

    def create_filters(self):
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        
        self.status_var = ctk.StringVar(value="All")
        status_menu = ctk.CTkOptionMenu(filter_frame, variable=self.status_var, 
                                        values=["All", "Paid", "Unpaid"],
                                        command=self.filter_bills, width=150)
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

        columns = ("Invoice No", "Patient", "Amount ($)", "Status", "Date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Treeview")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")
        self.tree.column("Invoice No", width=80)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def create_action_buttons(self):
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=20)

        generate_btn = ctk.CTkButton(btn_frame, text="Generate Bill", command=self.open_form)
        generate_btn.pack(side="left", padx=(0, 10))

        pay_btn = ctk.CTkButton(btn_frame, text="Mark as Paid", command=self.mark_paid, fg_color="#4CAF50", hover_color="#388E3C")
        pay_btn.pack(side="left", padx=10)
        
        receipt_btn = ctk.CTkButton(btn_frame, text="Print Receipt", command=self.print_receipt)
        receipt_btn.pack(side="left", padx=10)

        delete_btn = ctk.CTkButton(btn_frame, text="Delete", fg_color="#D32F2F", hover_color="#B71C1C", command=self.delete_bill)
        delete_btn.pack(side="left", padx=10)

    def refresh_data(self):
        self.status_var.set("All")
        self.filter_bills("All")

    def filter_bills(self, status):
        query = """
            SELECT b.id, p.name as patient_name, b.amount, b.payment_status, b.created_at
            FROM billing b
            JOIN patients p ON b.patient_id = p.id
        """
        
        if status != "All":
            query += f" WHERE b.payment_status = '{status}'"
            
        query += " ORDER BY b.id DESC"
        
        bills = self.db.fetch_all(query)
        self.populate_table(bills)

    def populate_table(self, data):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in data:
            date_str = str(row['created_at']).split()[0] if row['created_at'] else ""
            self.tree.insert("", "end", values=(
                f"INV-{row['id']:04d}", row['patient_name'], f"{row['amount']:.2f}", 
                row['payment_status'], date_str
            ))

    def mark_paid(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a bill.")
            return
            
        inv_str = self.tree.item(selected[0])['values'][0]
        bill_id = int(inv_str.split('-')[1])
        status = self.tree.item(selected[0])['values'][3]
        
        if status == 'Paid':
            messagebox.showinfo("Info", "Bill is already paid.")
            return
            
        if messagebox.askyesno("Confirm", f"Mark {inv_str} as Paid?"):
            self.db.execute_query("UPDATE billing SET payment_status='Paid' WHERE id=%s", (bill_id,))
            self.refresh_data()
            messagebox.showinfo("Success", "Payment recorded successfully.")

    def print_receipt(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a bill.")
            return
            
        data = self.tree.item(selected[0])['values']
        if data[3] != 'Paid':
            messagebox.showwarning("Warning", "Cannot print receipt for unpaid bills.")
            return
            
        receipt = f"""
        {'='*40}
                HOSPITAL RECEIPT
        {'='*40}
        Invoice No : {data[0]}
        Date       : {data[4]}
        Patient    : {data[1]}
        
        Amount Paid: ${data[2]}
        Status     : {data[3]}
        
        Thank you for choosing our hospital.
        {'='*40}
        """
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Receipt - {data[0]}")
        dialog.geometry("400x400")
        
        text = ctk.CTkTextbox(dialog, width=360, height=360, font=ctk.CTkFont(family="Courier", size=14))
        text.pack(padx=20, pady=20)
        text.insert("1.0", receipt)
        text.configure(state="disabled")

    def delete_bill(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a bill to delete.")
            return
        
        inv_str = self.tree.item(selected[0])['values'][0]
        bill_id = int(inv_str.split('-')[1])
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete {inv_str}?"):
            self.db.execute_query("DELETE FROM billing WHERE id = %s", (bill_id,))
            self.refresh_data()
            messagebox.showinfo("Success", "Bill deleted successfully.")

    def open_form(self):
        form = BillingForm(self)
        form.grab_set()

class BillingForm(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.db = Database()

        self.title("Generate Bill")
        self.geometry("400x350")
        self.resizable(False, False)
        
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (400 // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (350 // 2)
        self.geometry(f"+{x}+{y}")

        self.create_widgets()

    def create_widgets(self):
        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        title_lbl = ctk.CTkLabel(frame, text="Generate Bill", font=ctk.CTkFont(size=20, weight="bold"))
        title_lbl.pack(pady=20)

        patients = self.db.fetch_all("SELECT id, name FROM patients")
        self.patient_dict = {f"{p['name']} (ID: {p['id']})": p['id'] for p in patients}

        if not self.patient_dict:
            messagebox.showerror("Error", "No patients found.")
            self.destroy()
            return

        self.patient_var = ctk.StringVar(value=list(self.patient_dict.keys())[0])
        self.patient_menu = ctk.CTkOptionMenu(frame, variable=self.patient_var, values=list(self.patient_dict.keys()), width=300)
        self.patient_menu.pack(pady=10)

        self.amount_entry = ctk.CTkEntry(frame, placeholder_text="Amount ($)", width=300)
        self.amount_entry.pack(pady=10)

        self.status_var = ctk.StringVar(value="Unpaid")
        status_menu = ctk.CTkOptionMenu(frame, variable=self.status_var, values=["Unpaid", "Paid"], width=300)
        status_menu.pack(pady=10)

        save_btn = ctk.CTkButton(frame, text="Generate", command=self.save_data, width=300)
        save_btn.pack(pady=30)

    def save_data(self):
        patient_id = self.patient_dict.get(self.patient_var.get())
        amount = self.amount_entry.get().strip()
        status = self.status_var.get()

        if not all([patient_id, amount]):
            messagebox.showwarning("Validation Error", "Patient and Amount are required.")
            return

        try:
            amount = float(amount)
        except ValueError:
            messagebox.showwarning("Validation Error", "Amount must be a valid number.")
            return

        query = "INSERT INTO billing (patient_id, amount, payment_status) VALUES (%s, %s, %s)"
        self.db.execute_query(query, (patient_id, amount, status))
        messagebox.showinfo("Success", "Bill generated successfully.")

        self.parent.refresh_data()
        self.destroy()
