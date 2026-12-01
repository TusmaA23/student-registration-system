import tkinter as tk
from tkinter import messagebox
from connection import connect_database


def login():
    username = username_entry.get().strip()
    password = password_entry.get().strip()

    # Demonstration login credentials
    if username == "admin" and password == "1234":

        databases = ["StudentDB", "CourseDB", "PaymentDB"]
        results = []
        all_connected = True

        for db in databases:
            conn = connect_database(db)

            if conn:
                results.append(f"{db}: CONNECTED")
                conn.close()
            else:
                results.append(f"{db}: FAILED")
                all_connected = False

        messagebox.showinfo(
            "Database Status",
            "\n".join(results)
        )

        if all_connected:
            # Close login window and open dashboard
            root.destroy()

            import dashboard

        else:
            messagebox.showerror(
                "Connection Error",
                "Some databases could not connect. Please check your connections."
            )

    else:
        messagebox.showerror(
            "Login Failed",
            "Invalid username or password!"
        )


# Create login window
root = tk.Tk()
root.title("Distributed Database System")
root.geometry("400x350")
root.configure(bg="#eaf0f6")

title = tk.Label(
    root,
    text="SYSTEM LOGIN",
    font=("Arial", 20, "bold"),
    bg="#eaf0f6"
)
title.pack(pady=25)

tk.Label(root, text="Username:", bg="#eaf0f6").pack()
username_entry = tk.Entry(root, width=30)
username_entry.pack(pady=8)

tk.Label(root, text="Password:", bg="#eaf0f6").pack()
password_entry = tk.Entry(root, width=30, show="*")
password_entry.pack(pady=8)

tk.Button(
    root,
    text="LOGIN",
    command=login,
    bg="#2563eb",
    fg="white",
    width=20
).pack(pady=25)

root.mainloop()