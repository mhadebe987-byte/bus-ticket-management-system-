#pip install pillow
#Place a background image named background.jpg in the same directory as this script.
import tkinter as tk
from tkinter import messagebox, simpledialog
#from PIL import Image, ImageTk
import os
import random
import datetime

# === GLOBALS ===
provinces = [
    "Gauteng", "Western Cape", "KwaZulu-Natal", "Eastern Cape", "Free State",
    "Limpopo", "Mpumalanga", "North West", "Northern Cape"
]

fares = {
    ("Gauteng", "Western Cape"): 600,
    ("Gauteng", "KwaZulu-Natal"): 450,
    ("Western Cape", "Eastern Cape"): 350,
    ("Free State", "Limpopo"): 400,
    ("North West", "Northern Cape"): 500,
    ("KwaZulu-Natal", "Eastern Cape"): 320,
    ("Limpopo", "Western Cape"): 550
}

bus_info = {
    "Bus Name": "CityLink Express",
    "From": "",
    "To": "",
    "Fare": 0,
    "Total Seats": 20
}

selected_seats = []
seat_buttons = []
passenger_info = {}

# === SAFETY INFO ===
def get_safety_precautions(category):
    if category == "Pregnant Woman":
        return "- Avoid rear seats\n- Carry ID and medication\n- Inform driver or staff\n- Stay hydrated"
    elif category == "Disabled":
        return "- Sit near the front\n- Ask for assistance\n- Secure wheelchair if needed"
    elif category == "Elderly":
        return "- Avoid stairs\n- Ask for help if needed\n- Carry medication and ID"
    else:
        return "- Follow general safety guidelines\n- Be respectful to others"

# === ID GENERATION ===
def generate_passenger_id():
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    return "ID" + timestamp + str(random.randint(100, 999))

# === TICKET FUNCTIONS ===
def show_summary():
    total_fare = len(passenger_info['Seats']) * bus_info['Fare']
    precautions = get_safety_precautions(passenger_info["Category"])

    summary_text = f"""--- TICKET SUMMARY ---
Passenger ID: {passenger_info['ID']}
Name: {passenger_info['Name']}
Age: {passenger_info['Age']}
Contact: {passenger_info['Contact']}
Category: {passenger_info['Category']}
Seats: {passenger_info['Seats']}
From: {bus_info['From']} → {bus_info['To']}
Fare per Seat: R{bus_info['Fare']}
Total: R{total_fare}

--- SAFETY PRECAUTIONS ---
{precautions}
"""
    messagebox.showinfo("Ticket Booked", summary_text)
    save_ticket(summary_text)

def save_ticket(content):
    filename = f"ticket_{passenger_info['ID']}.txt"
    with open(filename, "w") as file:
        file.write("CityLink Express - Travel Ticket\n")
        file.write(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        file.write(content)

# === TICKET MANAGEMENT ===
def view_saved_tickets():
    ticket_files = [f for f in os.listdir() if f.startswith("ticket_ID") and f.endswith(".txt")]

    if not ticket_files:
        messagebox.showinfo("No Tickets", "No tickets have been saved yet.")
        return

    def search_tickets():
        query = simpledialog.askstring("Search Ticket", "Enter Passenger ID or Name:")
        if query:
            text_area.delete(1.0, tk.END)
            found = False
            for file in ticket_files:
                with open(file, "r") as f:
                    content = f.read()
                    if query.lower() in content.lower():
                        text_area.insert(tk.END, f"--- {file} ---\n")
                        text_area.insert(tk.END, content + "\n\n")
                        found = True
            if not found:
                text_area.insert(tk.END, f"No ticket found for '{query}'.\n")

    def delete_ticket():
        file_to_delete = simpledialog.askstring("Delete Ticket", "Enter ticket filename (e.g. ticket_ID20230801xxxx.txt):")
        if file_to_delete and os.path.exists(file_to_delete):
            os.remove(file_to_delete)
            messagebox.showinfo("Deleted", f"{file_to_delete} deleted.")
            tickets_window.destroy()
            view_saved_tickets()
        else:
            messagebox.showerror("Not Found", "Ticket not found.")

    def export_all():
        with open("ALL_TICKETS.txt", "w") as outfile:
            for file in ticket_files:
                with open(file, "r") as f:
                    outfile.write(f"--- {file} ---\n")
                    outfile.write(f.read() + "\n\n")
        messagebox.showinfo("Exported", "All tickets exported to ALL_TICKETS.txt")

    tickets_window = tk.Toplevel(root)
    tickets_window.title("Saved Tickets")
    tickets_window.geometry("700x500")

    top_controls = tk.Frame(tickets_window)
    top_controls.pack(fill="x", pady=5)

    tk.Button(top_controls, text="Search", command=search_tickets).pack(side="left", padx=5)
    tk.Button(top_controls, text="Delete Ticket", command=delete_ticket).pack(side="left", padx=5)
    tk.Button(top_controls, text="Export All", command=export_all).pack(side="left", padx=5)

    text_area = tk.Text(tickets_window, wrap="word")
    text_area.pack(expand=True, fill="both")

    for filename in ticket_files:
        with open(filename, "r") as f:
            text_area.insert(tk.END, f"--- {filename} ---\n")
            text_area.insert(tk.END, f.read() + "\n\n")

# === MAIN BOOKING LOGIC ===
def toggle_seat(seat_number):
    if seat_number in selected_seats:
        selected_seats.remove(seat_number)
        seat_buttons[seat_number - 1].config(bg="lightgray")
    else:
        if len(selected_seats) >= 5:
            messagebox.showwarning("Limit Exceeded", "You can only select up to 5 seats.")
        else:
            selected_seats.append(seat_number)
            seat_buttons[seat_number - 1].config(bg="green")

def book_ticket():
    name = name_entry.get()
    age = age_entry.get()
    contact = contact_entry.get()
    category = category_var.get()

    from_location = from_var.get()
    to_location = to_var.get()
    route = (from_location, to_location)

    if not name or not age or not contact or not selected_seats:
        messagebox.showerror("Missing Info", "Please fill all fields and select at least one seat.")
        return

    if from_location == to_location:
        messagebox.showerror("Invalid Route", "Origin and destination cannot be the same.")
        return

    if route not in fares:
        messagebox.showerror("Unavailable Route", "No fare available for selected route.")
        return

    try:
        age = int(age)
    except ValueError:
        messagebox.showerror("Invalid Age", "Age must be a number.")
        return

    if not contact.isdigit() or len(contact) < 7:
        messagebox.showerror("Invalid Contact", "Please enter a valid contact number.")
        return

    bus_info["From"] = from_location
    bus_info["To"] = to_location
    bus_info["Fare"] = fares[route]

    passenger_id = generate_passenger_id()

    passenger_info["ID"] = passenger_id
    passenger_info["Name"] = name
    passenger_info["Age"] = age
    passenger_info["Contact"] = contact
    passenger_info["Category"] = category
    passenger_info["Seats"] = selected_seats.copy()

    show_summary()
    reset_form()

def reset_form():
    name_entry.delete(0, tk.END)
    age_entry.delete(0, tk.END)
    contact_entry.delete(0, tk.END)
    category_var.set("General")
    from_var.set("")
    to_var.set("")
    fare_label.config(text="Fare: R0")
    for seat in selected_seats:
        seat_buttons[seat - 1].config(bg="lightgray")
    selected_seats.clear()

# === UI ===
root = tk.Tk()
root.config(bg='darkgray')
root.title("Bus Ticket Management System")
root.geometry("700x700")

# === Background Image ===
#bg_image = Image.open("background.jpg")
#bg_image = bg_image.resize((700, 700))
#bg_photo = ImageTk.PhotoImage(bg_image)

canvas = tk.Canvas(root, width=700, height=700)
canvas.pack(fill="both", expand=True)
#canvas.create_image(0, 0, image=bg_photo, anchor="nw")

# === Bus
#Info (Route Details) ===
bus_frame = tk.LabelFrame(root, text="Route Details", padx=10, pady=2)
canvas.create_window(350, 50, window=bus_frame)

tk.Label(bus_frame, text="From:").grid(row=0, column=0, sticky="w")
from_var = tk.StringVar()
tk.OptionMenu(bus_frame, from_var, *provinces).grid(row=0, column=1, sticky="w")

tk.Label(bus_frame, text="To:").grid(row=1, column=0, sticky="w")
to_var = tk.StringVar()
tk.OptionMenu(bus_frame, to_var, *provinces).grid(row=1, column=1, sticky="w")

fare_label = tk.Label(bus_frame, text="Fare: R0")
fare_label.grid(row=2, column=0, columnspan=2, sticky="w")

def update_fare_label(*args):
 route = (from_var.get(), to_var.get())
 if route in fares and from_var.get() != to_var.get():
  bus_info["Fare"] = fares[route]
  fare_label.config(text=f"Fare: R{bus_info['Fare']}")
 else:
  fare_label.config(text="Fare: Route not available or invalid.")

 from_var.trace("w", update_fare_label)
 to_var.trace("w", update_fare_label)

#=== Passenger Info ===
form_frame = tk.LabelFrame(root, text="Passenger Info", padx=10, pady=5)
canvas.create_window(350, 200, window=form_frame)

tk.Label(form_frame, text="Full Name:").grid(row=0, column=0, sticky="w")
name_entry = tk.Entry(form_frame)
name_entry.grid(row=0, column=1)

tk.Label(form_frame, text="Age:").grid(row=1, column=0, sticky="w")
age_entry = tk.Entry(form_frame)
age_entry.grid(row=1, column=1)

tk.Label(form_frame, text="Contact No:").grid(row=2, column=0, sticky="w")
contact_entry = tk.Entry(form_frame)
contact_entry.grid(row=2, column=1)

tk.Label(form_frame, text="Category:").grid(row=3, column=0, sticky="w")
category_var = tk.StringVar(value="General")
tk.OptionMenu(form_frame, category_var, "General", "Pregnant Woman", "Disabled", "Elderly").grid(row=3, column=1, sticky="w")

#=== Seat Selection ===
seat_frame = tk.LabelFrame(root, text="Select Seats (Max 5)", padx=10, pady=5)
canvas.create_window(350, 370, window=seat_frame)

for i in range(bus_info["Total Seats"]):
 btn = tk.Button(seat_frame, text=str(i+1), width=4, height=2, bg="lightgray", command=lambda s=i+1: toggle_seat(s))
 btn.grid(row=i//5, column=i%5, padx=5, pady=5)
 seat_buttons.append(btn)

#=== Buttons ===
button_frame = tk.Frame(root)
canvas.create_window(350, 620, window=button_frame)

tk.Button(button_frame, text="Book Ticket", bg="blue", fg="white", command=book_ticket).grid(row=0, column=0, padx=10)
tk.Button(button_frame, text="Reset", bg="orange", fg="white", command=reset_form).grid(row=0, column=1, padx=10)
tk.Button(button_frame, text="View Saved Tickets", bg="green", fg="white", command=view_saved_tickets).grid(row=0, column=2, padx=10)

root.mainloop()
