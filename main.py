import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

class TicketReservationSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Ticket Reservation System")
        self.root.geometry("1000x620")
        self.root.config(bg="#F3F4F6")

        # Database connection
        self.conn = sqlite3.connect("reservations.db")
        self.create_table()

        # Variables
        self.name_var = tk.StringVar()
        self.age_var = tk.StringVar()
        self.gender_var = tk.StringVar()
        self.destination_var = tk.StringVar()
        self.route_var = tk.StringVar()
        self.status_var = tk.StringVar()
        self.price_var = tk.StringVar()
        self.tickets_var = tk.StringVar()
        self.total_var = tk.StringVar()

        self.setup_gui()
        self.load_data()

    # ===================== DATABASE =====================
    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                age TEXT,
                gender TEXT,
                destination TEXT,
                route TEXT,
                price TEXT,
                tickets TEXT,
                total TEXT,
                status TEXT
            )
        """)
        self.conn.commit()

    # ===================== GUI SETUP =====================
    def setup_gui(self):
        title = tk.Label(self.root, text="🎟 Ticket Reservation System", bg="#1E40AF", fg="white", font=("Arial", 20, "bold"), pady=10)
        title.pack(fill=tk.X)

        form_frame = tk.Frame(self.root, bg="#E5E7EB", bd=2, relief=tk.RIDGE, padx=10, pady=10)
        form_frame.place(x=20, y=60, width=450, height=540)

        tk.Label(form_frame, text="Full Name:", bg="#E5E7EB").grid(row=0, column=0, sticky="w", pady=5)
        tk.Entry(form_frame, textvariable=self.name_var, width=30).grid(row=0, column=1, pady=5)

        tk.Label(form_frame, text="Age:", bg="#E5E7EB").grid(row=1, column=0, sticky="w", pady=5)
        tk.Entry(form_frame, textvariable=self.age_var, width=30).grid(row=1, column=1, pady=5)

        tk.Label(form_frame, text="Gender:", bg="#E5E7EB").grid(row=2, column=0, sticky="w", pady=5)
        gender_cb = ttk.Combobox(form_frame, textvariable=self.gender_var, values=["Male", "Female", "Other"], state="readonly", width=27)
        gender_cb.grid(row=2, column=1, pady=5)
        gender_cb.set("Male")

        # Destination dropdown
        tk.Label(form_frame, text="Destination:", bg="#E5E7EB").grid(row=3, column=0, sticky="w", pady=5)
        destinations = [
            "Mumbai", "Kochi", "Vishakapatnam", "Banglore", "Chennai", "Hyderabad",
            "Goa", "Jaipur", "Delhi", "Kolkata", "Pune"
        ]
        self.destination_cb = ttk.Combobox(form_frame, textvariable=self.destination_var, values=destinations, state="readonly", width=27)
        self.destination_cb.grid(row=3, column=1, pady=5)
        self.destination_cb.bind("<<ComboboxSelected>>", self.update_routes)
        self.destination_cb.set(destinations[0])

        # Route dropdown
        tk.Label(form_frame, text="Route/Time:", bg="#E5E7EB").grid(row=4, column=0, sticky="w", pady=5)
        self.route_cb = ttk.Combobox(form_frame, textvariable=self.route_var, state="readonly", width=27)
        self.route_cb.grid(row=4, column=1, pady=5)
        self.route_cb.bind("<<ComboboxSelected>>", self.update_price)

        # Price
        tk.Label(form_frame, text="Price (INR):", bg="#E5E7EB").grid(row=5, column=0, sticky="w", pady=5)
        self.price_entry = tk.Entry(form_frame, textvariable=self.price_var, width=30, state="readonly")
        self.price_entry.grid(row=5, column=1, pady=5)

        # Number of Tickets
        tk.Label(form_frame, text="Tickets:", bg="#E5E7EB").grid(row=6, column=0, sticky="w", pady=5)
        tickets_entry = tk.Entry(form_frame, textvariable=self.tickets_var, width=30)
        tickets_entry.grid(row=6, column=1, pady=5)
        self.tickets_var.trace_add("write", self.calculate_total)

        # Total
        tk.Label(form_frame, text="Total (INR):", bg="#E5E7EB").grid(row=7, column=0, sticky="w", pady=5)
        self.total_entry = tk.Entry(form_frame, textvariable=self.total_var, width=30, state="readonly")
        self.total_entry.grid(row=7, column=1, pady=5)

        # Route/Price dictionary
        self.routes = {
            "Mumbai": {
                "Mumbai → Kochi - 6:00 AM": "2500",
                "Mumbai → Vishakapatnam - 9:00 AM": "3200",
                "Mumbai → Banglore - 1:00 PM": "15000",
                "Mumbai → Jaipur - 10:00 PM": "28000"
            },
            "Kochi": {
                "Kochi → Mumbai - 8:00 AM": "2500",
                "Kochi → Vishakapatnam - 3:00 PM": "2700"
            },
            "Vishakapatnam": {
                "Vishakapatnam → Mumbai - 6:30 AM": "3200",
                "Vishakapatnam → Kochi - 10:00 AM": "2700"
            },
            "Banglore": {
                "Banglore → Mumbai - 7:00 AM": "15000",
                "Banglore → Chennai - 2:00 PM": "8000"
            },
            "Chennai": {
                "Chennai → Banglore - 9:00 AM": "8000",
                "Chennai → Mumbai - 1:00 PM": "14000"
            },
            "Hyderabad": {
                "Hyderabad → Mumbai - 10:00 AM": "12000",
                "Hyderabad → Goa - 2:00 PM": "9500"
            },
            "Goa": {
                "Goa → Hyderabad - 11:30 AM": "9500",
                "Goa → Mumbai - 5:00 PM": "11000"
            },
            "Jaipur": {
                "Jaipur → Delhi - 7:30 AM": "9000",
                "Jaipur → Kolkata - 4:00 PM": "26000"
            },
            "Delhi": {
                "Delhi → Jaipur - 9:00 AM": "9000",
                "Delhi → Kolkata - 1:00 PM": "24000"
            },
            "Kolkata": {
                "Kolkata → Delhi - 10:00 AM": "24000",
                "Kolkata → Mumbai - 8:00 PM": "28000"
            },
            "Pune": {
                "Pune → Mumbai - 11:00 AM": "22000",
                "Pune → Kolkata - 9:00 PM": "31000"
            }
        }
        self.update_routes(None)

        tk.Label(form_frame, text="Status:", bg="#E5E7EB").grid(row=8, column=0, sticky="w", pady=5)
        status_cb = ttk.Combobox(form_frame, textvariable=self.status_var, values=["Confirmed", "Pending", "Cancelled"], state="readonly", width=27)
        status_cb.grid(row=8, column=1, pady=5)
        status_cb.set("Pending")

        # Buttons
        btn_frame = tk.Frame(form_frame, bg="#E5E7EB")
        btn_frame.grid(row=9, columnspan=2, pady=15)

        self.add_btn = tk.Button(btn_frame, text="Add Reservation", command=self.add_reservation, bg="#10B981", fg="white", width=15)
        self.add_btn.grid(row=0, column=0, padx=5)

        tk.Button(btn_frame, text="Update", command=self.update_reservation, bg="#3B82F6", fg="white", width=10).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Delete", command=self.delete_reservation, bg="#EF4444", fg="white", width=10).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_fields, bg="#9CA3AF", fg="white", width=10).grid(row=0, column=3, padx=5)

        # Table
        table_frame = tk.Frame(self.root, bg="white")
        table_frame.place(x=490, y=60, width=480, height=540)

        self.tree = ttk.Treeview(
            table_frame,
            columns=("Name", "Age", "Gender", "Destination", "Route", "Price", "Tickets", "Total", "Status"),
            show="headings"
        )
        for col in self.tree["columns"]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=90, anchor="center")

        self.tree.bind("<Double-1>", self.select_row)
        self.tree.pack(fill=tk.BOTH, expand=True)

    # ===================== FUNCTIONS =====================
    def update_routes(self, event):
        dest = self.destination_var.get()
        routes = list(self.routes.get(dest, {}).keys())
        self.route_cb["values"] = routes
        if routes:
            self.route_cb.set(routes[0])
            self.update_price(None)
        else:
            self.route_cb.set("")
            self.price_var.set("")
            self.total_var.set("")

    def update_price(self, event):
        dest = self.destination_var.get()
        route = self.route_var.get()
        price = self.routes.get(dest, {}).get(route, "")
        self.price_var.set(price)
        self.calculate_total()

    def calculate_total(self, *args):
        try:
            price = float(self.price_var.get() or 0)
            tickets = int(self.tickets_var.get() or 0)
            total = price * tickets
            self.total_var.set(f"{total:.2f}")
        except ValueError:
            self.total_var.set("")

    def add_reservation(self):
        if self.name_var.get() == "" or self.route_var.get() == "":
            messagebox.showwarning("Warning", "Please fill in all required fields!")
            return

        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO reservations (name, age, gender, destination, route, price, tickets, total, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (self.name_var.get(), self.age_var.get(), self.gender_var.get(), self.destination_var.get(),
              self.route_var.get(), self.price_var.get(), self.tickets_var.get(), self.total_var.get(), self.status_var.get()))
        self.conn.commit()
        self.load_data()
        self.clear_fields()
        messagebox.showinfo("Success", "Reservation added successfully!")

    def load_data(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM reservations")
        rows = cursor.fetchall()
        for row in rows:
            self.tree.insert("", "end", iid=row[0], values=row[1:])

    def select_row(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        data = self.tree.item(selected, "values")
        self.name_var.set(data[0])
        self.age_var.set(data[1])
        self.gender_var.set(data[2])
        self.destination_var.set(data[3])
        self.update_routes(None)
        self.route_var.set(data[4])
        self.price_var.set(data[5])
        self.tickets_var.set(data[6])
        self.total_var.set(data[7])
        self.status_var.set(data[8])
        self.add_btn.config(state="disabled")
        self.selected_id = selected

    def update_reservation(self):
        if not hasattr(self, "selected_id"):
            messagebox.showwarning("Warning", "Please select a record to update!")
            return
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE reservations SET name=?, age=?, gender=?, destination=?, route=?, price=?, tickets=?, total=?, status=? WHERE id=?
        """, (self.name_var.get(), self.age_var.get(), self.gender_var.get(), self.destination_var.get(),
              self.route_var.get(), self.price_var.get(), self.tickets_var.get(), self.total_var.get(),
              self.status_var.get(), self.selected_id))
        self.conn.commit()
        self.load_data()
        self.clear_fields()
        self.add_btn.config(state="normal")
        messagebox.showinfo("Updated", "Reservation updated successfully!")

    def delete_reservation(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a record to delete!")
            return
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this reservation?")
        if confirm:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM reservations WHERE id=?", (selected,))
            self.conn.commit()
            self.load_data()
            messagebox.showinfo("Deleted", "Reservation deleted successfully!")

    def clear_fields(self):
        self.name_var.set("")
        self.age_var.set("")
        self.gender_var.set("Male")
        self.destination_var.set("Mumbai")
        self.update_routes(None)
        self.tickets_var.set("")
        self.total_var.set("")
        self.status_var.set("Pending")
        self.add_btn.config(state="normal")

# ===================== RUN APP =====================
if __name__ == "__main__":
    root = tk.Tk()
    app = TicketReservationSystem(root)
    root.mainloop()
