import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import datetime
import csv
import os

GUEST_HISTORY_FILE = "guest_history.txt"
ROOMS_FILE = "rooms.txt"

DEFAULT_ROOM_TYPES = {
    "Single": 50,
    "Double": 80,
    "Suite": 150
}

class HotelManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Hotel Management System")
        self.guests = []
        self.guest_history = []
        self.rooms = []
        self.load_rooms()
        self.load_guest_history()
        self.create_ui()
        self.refresh_all()

    # ---- Room Persistence ----
    def load_rooms(self):
        self.rooms.clear()
        if not os.path.exists(ROOMS_FILE):
            # First run: create default rooms
            idx = 1
            for rtype, rate in DEFAULT_ROOM_TYPES.items():
                for i in range(10 if rtype != "Suite" else 5):
                    self.rooms.append({
                        "number": f"{rtype[0]}{idx:02d}",
                        "type": rtype,
                        "rate": rate,
                        "occupied": False
                    })
                    idx += 1
            self.save_rooms()
            return
        with open(ROOMS_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.rooms.append({
                    "number": row["number"],
                    "type": row["type"],
                    "rate": float(row["rate"]),
                    "occupied": row["occupied"] == "True"
                })

    def save_rooms(self):
        with open(ROOMS_FILE, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["number","type","rate","occupied"])
            writer.writeheader()
            for room in self.rooms:
                writer.writerow({
                    "number": room["number"],
                    "type": room["type"],
                    "rate": room["rate"],
                    "occupied": room["occupied"]
                })

    # ---- Guest History Persistence ----
    def save_guest_history(self):
        with open(GUEST_HISTORY_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Contact", "Room", "Type", "Nights", "Total", "Payment", "Check-In", "Check-Out"])
            for g in self.guest_history:
                writer.writerow([
                    g["name"], g["contact"], g["room"], g["type"],
                    g["nights"], g["total"], g["payment"], g["checkin_time"], g.get("checkout_time", "")
                ])

    def load_guest_history(self):
        if not os.path.exists(GUEST_HISTORY_FILE):
            return
        with open(GUEST_HISTORY_FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                row["nights"] = int(row["Nights"])
                row["total"] = float(row["Total"])
                guest = {
                    "name": row["Name"],
                    "contact": row["Contact"],
                    "room": row["Room"],
                    "type": row["Type"],
                    "nights": row["nights"],
                    "total": row["total"],
                    "payment": row["Payment"],
                    "checkin_time": row["Check-In"],
                    "checkout_time": row["Check-Out"] if row["Check-Out"] else None
                }
                self.guest_history.append(guest)
                if not guest["checkout_time"]:
                    self.guests.append(guest)
                    for room in self.rooms:
                        if room["number"] == guest["room"]:
                            room["occupied"] = True
                            break

    # ---- UI ----
    def create_ui(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
        style.configure("Treeview", font=('Arial', 10))
        style.configure("TButton", font=('Arial', 10, 'bold'))

        self.root.geometry("1000x650")
        self.root.minsize(850, 600)

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True)

        # Dashboard Tab
        self.dashboard_frame = ttk.Frame(notebook)
        notebook.add(self.dashboard_frame, text="🏠 Dashboard")
        self.dashboard_labels = {}
        row = 0
        for label in ["Total Guests", "Available Rooms", "Occupied Rooms"]:
            ttk.Label(self.dashboard_frame, text=label + ":", font=('Arial', 12)).grid(row=row, column=0, sticky="e", pady=5, padx=5)
            self.dashboard_labels[label] = ttk.Label(self.dashboard_frame, text="", font=('Arial', 12, 'bold'))
            self.dashboard_labels[label].grid(row=row, column=1, sticky="w", pady=5)
            row += 1
        ttk.Button(self.dashboard_frame, text="Refresh", command=self.refresh_dashboard).grid(row=row, column=0, columnspan=2, pady=10)

        # Guest Management Tab
        self.guest_frame = ttk.Frame(notebook)
        notebook.add(self.guest_frame, text="🛏️ Guest Management")
        self.create_guest_management_tab()

        # Room Availability Tab
        self.room_frame = ttk.Frame(notebook)
        notebook.add(self.room_frame, text="🚪 Room List")
        self.create_room_tab()

        # Room Management Tab
        self.editroom_frame = ttk.Frame(notebook)
        notebook.add(self.editroom_frame, text="🛠️ Room Management")
        self.create_room_management_tab()

        # Guest History Tab
        self.history_frame = ttk.Frame(notebook)
        notebook.add(self.history_frame, text="📖 Guest History")
        self.create_history_tab()

    def refresh_all(self):
        self.refresh_dashboard()
        self.refresh_guest_list()
        self.refresh_room_list()
        self.refresh_editroom_list()
        self.refresh_history_list()

    def refresh_dashboard(self):
        total_guests = len(self.guests)
        total_rooms = len(self.rooms)
        available = sum(not r["occupied"] for r in self.rooms)
        occupied = total_rooms - available
        self.dashboard_labels["Total Guests"].config(text=str(total_guests))
        self.dashboard_labels["Available Rooms"].config(text=str(available))
        self.dashboard_labels["Occupied Rooms"].config(text=str(occupied))

    # ---- Guest Management Tab ----
    def create_guest_management_tab(self):
        frm = self.guest_frame
        pad = {'padx': 5, 'pady': 2}
        inputfrm = ttk.LabelFrame(frm, text="Check In Guest")
        inputfrm.pack(fill="x", padx=8, pady=8)
        ttk.Label(inputfrm, text="Name:").grid(row=0, column=0, **pad)
        self.name_var = tk.StringVar()
        ttk.Entry(inputfrm, textvariable=self.name_var, width=25).grid(row=0, column=1, **pad)
        ttk.Label(inputfrm, text="Contact:").grid(row=0, column=2, **pad)
        self.contact_var = tk.StringVar()
        ttk.Entry(inputfrm, textvariable=self.contact_var, width=18).grid(row=0, column=3, **pad)
        ttk.Label(inputfrm, text="Room Type:").grid(row=1, column=0, **pad)
        self.roomtype_var = tk.StringVar()
        cb = ttk.Combobox(inputfrm, textvariable=self.roomtype_var, values=list(DEFAULT_ROOM_TYPES.keys()), state="readonly", width=13)
        cb.grid(row=1, column=1, **pad)
        cb.current(0)
        ttk.Label(inputfrm, text="Nights:").grid(row=1, column=2, **pad)
        self.nights_var = tk.IntVar(value=1)
        ttk.Spinbox(inputfrm, from_=1, to=60, textvariable=self.nights_var, width=8).grid(row=1, column=3, **pad)
        ttk.Label(inputfrm, text="Payment Status:").grid(row=2, column=0, **pad)
        self.payment_var = tk.StringVar(value="Paid")
        ttk.Combobox(inputfrm, textvariable=self.payment_var, values=["Paid", "Unpaid"], state="readonly", width=12).grid(row=2, column=1, **pad)
        ttk.Button(inputfrm, text="Check In", command=self.check_in_guest, width=15).grid(row=2, column=3, pady=5, sticky="e")
        tablefrm = ttk.LabelFrame(frm, text="Currently Checked-In Guests")
        tablefrm.pack(fill="both", padx=8, pady=8, expand=True)
        columns = ("Name", "Contact", "Room", "Type", "Nights", "Total", "Payment", "Check-In")
        self.guest_tree = ttk.Treeview(tablefrm, columns=columns, show="headings", height=7)
        for col in columns:
            self.guest_tree.heading(col, text=col)
            self.guest_tree.column(col, anchor="center")
        self.guest_tree.pack(fill="x", padx=2, pady=2)
        btnfrm = ttk.Frame(tablefrm)
        btnfrm.pack(fill="x", padx=2, pady=2)
        ttk.Button(btnfrm, text="Check Out Selected", command=self.check_out_guest, width=18).pack(side="right")
        ttk.Button(btnfrm, text="Export History (CSV)", command=self.export_history_csv, width=20).pack(side="right", padx=6)

    def refresh_guest_list(self):
        self.guest_tree.delete(*self.guest_tree.get_children())
        for guest in self.guests:
            self.guest_tree.insert("", "end", values=(
                guest["name"], guest["contact"], guest["room"], guest["type"],
                guest["nights"], f"${guest['total']}", guest["payment"], guest["checkin_time"]
            ))

    # ---- Room List Tab ----
    def create_room_tab(self):
        frm = self.room_frame
        columns = ("Room Number", "Type", "Rate", "Status")
        self.room_tree = ttk.Treeview(frm, columns=columns, show="headings", height=15)
        for col in columns:
            self.room_tree.heading(col, text=col)
            self.room_tree.column(col, anchor="center", width=120)
        self.room_tree.pack(fill="both", padx=10, pady=10, expand=True)
        self.refresh_room_list()

    def refresh_room_list(self):
        self.room_tree.delete(*self.room_tree.get_children())
        for room in self.rooms:
            status = "Occupied" if room["occupied"] else "Available"
            self.room_tree.insert(
                "", "end",
                values=(room["number"], room["type"], f"${room['rate']}", status),
                tags=("occupied",) if room["occupied"] else ("available",)
            )
        self.room_tree.tag_configure("occupied", background="#ffdddd")
        self.room_tree.tag_configure("available", background="#ddffdd")

    # ---- Room Management Tab ----
    def create_room_management_tab(self):
        frm = self.editroom_frame
        topfrm = ttk.Frame(frm)
        topfrm.pack(fill="x", padx=10, pady=5)
        ttk.Button(topfrm, text="Add Room", command=self.add_room_dialog, width=14).pack(side="left")
        ttk.Button(topfrm, text="Delete Room", command=self.delete_room_dialog, width=14).pack(side="left", padx=8)
        ttk.Button(topfrm, text="Edit Room", command=self.edit_room_dialog, width=14).pack(side="left")
        columns = ("Room Number", "Type", "Rate", "Status")
        self.editroom_tree = ttk.Treeview(frm, columns=columns, show="headings", height=18)
        for col in columns:
            self.editroom_tree.heading(col, text=col)
            self.editroom_tree.column(col, anchor="center", width=120)
        self.editroom_tree.pack(fill="both", padx=10, pady=8, expand=True)
        self.refresh_editroom_list()

    def refresh_editroom_list(self):
        self.editroom_tree.delete(*self.editroom_tree.get_children())
        for room in self.rooms:
            status = "Occupied" if room["occupied"] else "Available"
            self.editroom_tree.insert(
                "", "end",
                values=(room["number"], room["type"], f"${room['rate']}", status),
                tags=("occupied",) if room["occupied"] else ("available",)
            )
        self.editroom_tree.tag_configure("occupied", background="#ffdddd")
        self.editroom_tree.tag_configure("available", background="#ddffdd")

    def add_room_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Room")
        dialog.geometry("300x230")
        dialog.grab_set()
        ttk.Label(dialog, text="Room Number:").pack(pady=6)
        number_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=number_var, width=20).pack()
        ttk.Label(dialog, text="Room Type:").pack(pady=6)
        type_var = tk.StringVar()
        ttk.Combobox(dialog, textvariable=type_var, values=list(DEFAULT_ROOM_TYPES.keys()), state="readonly").pack()
        ttk.Label(dialog, text="Rate:").pack(pady=6)
        rate_var = tk.DoubleVar(value=50)
        ttk.Entry(dialog, textvariable=rate_var, width=20).pack()
        def add_room_act():
            number = number_var.get().strip()
            rtype = type_var.get().strip()
            try:
                rate = float(rate_var.get())
            except:
                messagebox.showerror("Error","Invalid rate")
                return
            if not number or not rtype:
                messagebox.showerror("Error","All fields required")
                return
            if any(r["number"].lower()==number.lower() for r in self.rooms):
                messagebox.showerror("Error","Room number exists")
                return
            self.rooms.append({"number":number, "type":rtype, "rate":rate, "occupied":False})
            self.save_rooms()
            self.refresh_room_list()
            self.refresh_editroom_list()
            dialog.destroy()
        ttk.Button(dialog, text="Add Room", command=add_room_act).pack(pady=14)
        dialog.mainloop()

    def delete_room_dialog(self):
        sel = self.editroom_tree.selection()
        if not sel:
            messagebox.showinfo("Delete Room","Select a room to delete.")
            return
        idx = self.editroom_tree.index(sel[0])
        room = self.rooms[idx]
        if room["occupied"]:
            messagebox.showwarning("Delete Room","Cannot delete occupied room!")
            return
        if messagebox.askyesno("Delete Room",f"Delete room {room['number']}?"):
            del self.rooms[idx]
            self.save_rooms()
            self.refresh_room_list()
            self.refresh_editroom_list()

    def edit_room_dialog(self):
        sel = self.editroom_tree.selection()
        if not sel:
            messagebox.showinfo("Edit Room","Select a room to edit.")
            return
        idx = self.editroom_tree.index(sel[0])
        room = self.rooms[idx]
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Room")
        dialog.geometry("300x250")
        dialog.grab_set()
        ttk.Label(dialog, text="Room Number:").pack(pady=6)
        number_var = tk.StringVar(value=room["number"])
        ttk.Entry(dialog, textvariable=number_var, width=20).pack()
        ttk.Label(dialog, text="Room Type:").pack(pady=6)
        type_var = tk.StringVar(value=room["type"])
        ttk.Combobox(dialog, textvariable=type_var, values=list(DEFAULT_ROOM_TYPES.keys()), state="readonly").pack()
        ttk.Label(dialog, text="Rate:").pack(pady=6)
        rate_var = tk.DoubleVar(value=room["rate"])
        ttk.Entry(dialog, textvariable=rate_var, width=20).pack()
        def edit_room_act():
            number = number_var.get().strip()
            rtype = type_var.get().strip()
            try:
                rate = float(rate_var.get())
            except:
                messagebox.showerror("Error","Invalid rate")
                return
            if not number or not rtype:
                messagebox.showerror("Error","All fields required")
                return
            if number.lower()!=room["number"].lower() and any(r["number"].lower()==number.lower() for r in self.rooms):
                messagebox.showerror("Error","Room number exists")
                return
            room["number"] = number
            room["type"] = rtype
            room["rate"] = rate
            self.save_rooms()
            self.refresh_room_list()
            self.refresh_editroom_list()
            dialog.destroy()
        ttk.Button(dialog, text="Save Changes", command=edit_room_act).pack(pady=14)
        dialog.mainloop()

    # ---- Guest History Tab ----
    def create_history_tab(self):
        frm = self.history_frame
        filterfrm = ttk.LabelFrame(frm, text="Search Guest History")
        filterfrm.pack(fill="x", padx=10, pady=6)
        ttk.Label(filterfrm, text="Name:").grid(row=0, column=0, padx=3)
        self.history_name_var = tk.StringVar()
        ttk.Entry(filterfrm, textvariable=self.history_name_var, width=15).grid(row=0, column=1, padx=3)
        ttk.Label(filterfrm, text="Room:").grid(row=0, column=2, padx=3)
        self.history_room_var = tk.StringVar()
        ttk.Entry(filterfrm, textvariable=self.history_room_var, width=8).grid(row=0, column=3, padx=3)
        ttk.Label(filterfrm, text="Date:").grid(row=0, column=4, padx=3)
        self.history_date_var = tk.StringVar()
        ttk.Entry(filterfrm, textvariable=self.history_date_var, width=10).grid(row=0, column=5, padx=3)
        ttk.Button(filterfrm, text="Filter", command=self.refresh_history_list, width=8).grid(row=0, column=6, padx=5)
        ttk.Button(filterfrm, text="Clear", command=self.clear_history_filters, width=8).grid(row=0, column=7, padx=5)
        columns = ("Name", "Contact", "Room", "Type", "Nights", "Total", "Payment", "Check-In", "Check-Out")
        self.history_tree = ttk.Treeview(frm, columns=columns, show="headings", height=15)
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, anchor="center")
        self.history_tree.pack(fill="both", padx=10, pady=8, expand=True)

    def refresh_history_list(self):
        name_filter = self.history_name_var.get().strip().lower()
        room_filter = self.history_room_var.get().strip().lower()
        date_filter = self.history_date_var.get().strip()
        self.history_tree.delete(*self.history_tree.get_children())
        for guest in self.guest_history:
            if name_filter and name_filter not in guest["name"].lower():
                continue
            if room_filter and room_filter not in guest["room"].lower():
                continue
            if date_filter and (date_filter not in guest["checkin_time"]) and (date_filter not in (guest.get("checkout_time") or "")):
                continue
            self.history_tree.insert("", "end", values=(
                guest["name"], guest["contact"], guest["room"], guest["type"],
                guest["nights"], f"${guest['total']}", guest["payment"], guest["checkin_time"], guest.get("checkout_time", "")
            ))

    def clear_history_filters(self):
        self.history_name_var.set("")
        self.history_room_var.set("")
        self.history_date_var.set("")
        self.refresh_history_list()

    # ---- Guest Check-in/out Logic ----
    def find_available_room(self, room_type):
        for room in self.rooms:
            if room["type"] == room_type and not room["occupied"]:
                return room
        return None

    def check_in_guest(self):
        name = self.name_var.get().strip()
        contact = self.contact_var.get().strip()
        room_type = self.roomtype_var.get()
        nights = self.nights_var.get()
        payment = self.payment_var.get()
        if not name or not contact or not room_type or not nights:
            messagebox.showerror("Input Error", "All fields are required.")
            return
        try:
            nights = int(nights)
            if nights < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Nights must be a positive integer.")
            return
        room = self.find_available_room(room_type)
        if not room:
            messagebox.showwarning("No Rooms", f"No available {room_type} rooms.")
            return
        total = nights * room["rate"]
        checkin_time = datetime.now().strftime("%Y-%m-%d %H:%M")
        guest = {
            "name": name,
            "contact": contact,
            "room": room["number"],
            "type": room_type,
            "nights": nights,
            "total": total,
            "payment": payment,
            "checkin_time": checkin_time,
            "checkout_time": None
        }
        self.guests.append(guest)
        self.guest_history.append(guest.copy())
        room["occupied"] = True
        self.save_guest_history()
        self.save_rooms()
        self.refresh_all()
        self.name_var.set("")
        self.contact_var.set("")
        self.nights_var.set(1)
        self.payment_var.set("Paid")
        messagebox.showinfo("Success", f"{name} checked into room {room['number']}.")

    def check_out_guest(self):
        selected = self.guest_tree.selection()
        if not selected:
            messagebox.showinfo("Select Guest", "Please select a guest to check out.")
            return
        idx = self.guest_tree.index(selected[0])
        guest = self.guests[idx]
        confirm = messagebox.askyesno("Check Out", f"Check out {guest['name']} from room {guest['room']}?")
        if not confirm:
            return
        for gh in reversed(self.guest_history):
            if gh["room"] == guest["room"] and gh["checkin_time"] == guest["checkin_time"] and gh["checkout_time"] is None:
                gh["checkout_time"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                break
        for room in self.rooms:
            if room["number"] == guest["room"]:
                room["occupied"] = False
        del self.guests[idx]
        self.save_guest_history()
        self.save_rooms()
        self.refresh_all()
        messagebox.showinfo("Checked Out", f"Guest {guest['name']} checked out.")

    def export_history_csv(self):
        if not self.guest_history:
            messagebox.showinfo("No Data", "No guest history to export.")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
            title="Save Guest History As"
        )
        if not file_path:
            return
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            header = ["Name", "Contact", "Room", "Type", "Nights", "Total", "Payment", "Check-In", "Check-Out"]
            writer.writerow(header)
            for g in self.guest_history:
                writer.writerow([
                    g["name"], g["contact"], g["room"], g["type"],
                    g["nights"], g["total"], g["payment"], g["checkin_time"], g.get("checkout_time", "")
                ])
        messagebox.showinfo("Exported", f"Guest history exported to {file_path}")

if __name__ == "__main__":
    root = tk.Tk()
    app = HotelManagementSystem(root)
    root.mainloop()