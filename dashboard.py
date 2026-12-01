
import tkinter as tk
from tkinter import messagebox

from student_registration import open_registration
from reports import open_reports
from course_management import open_courses
from payment_management import open_payments


# Dashboard window
root = tk.Tk()
root.title("Distributed Database Management System")
root.geometry("600x500")
root.configure(bg="#eef2f7")
root.resizable(False, False)


def open_module(module_function):
    """Open a module while keeping the dashboard available."""
    try:
        module_function(root)
    except Exception as error:
        messagebox.showerror(
            "Module Error",
            f"Could not open the module:\n{error}"
        )


title = tk.Label(
    root,
    text="DISTRIBUTED DATABASE SYSTEM",
    font=("Arial", 18, "bold"),
    bg="#eef2f7",
    fg="#1e3a8a"
)
title.pack(pady=25)

tk.Label(
    root,
    text="Welcome to the Student Management System",
    font=("Arial", 12),
    bg="#eef2f7"
).pack(pady=10)


# Student Registration
tk.Button(
    root,
    text="Student Registration",
    command=lambda: open_module(open_registration),
    width=30,
    height=2
).pack(pady=8)


# Course Management
tk.Button(
    root,
    text="Course Management",
    command=lambda: open_module(open_courses),
    width=30,
    height=2
).pack(pady=8)


# Payment Management
tk.Button(
    root,
    text="Payment Management",
    command=lambda: open_module(open_payments),
    width=30,
    height=2
).pack(pady=8)


# Combined Reports
tk.Button(
    root,
    text="View Combined Reports",
    command=lambda: open_module(open_reports),
    width=30,
    height=2
).pack(pady=8)


root.mainloop()
