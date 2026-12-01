
import tkinter as tk
from tkinter import messagebox, ttk
from decimal import Decimal, InvalidOperation
import re

from connection import connect_database


def open_registration(parent):

    window = tk.Toplevel(parent)
    window.title("Student Registration")
    window.geometry("450x550")
    window.configure(bg="#eef2f7")
    window.resizable(False, False)

    tk.Label(
        window,
        text="STUDENT REGISTRATION",
        font=("Arial", 18, "bold"),
        bg="#eef2f7",
        fg="#1e3a8a"
    ).pack(pady=20)

    # Student Name
    tk.Label(window, text="Student Name:", bg="#eef2f7").pack()
    name_entry = tk.Entry(window, width=35)
    name_entry.pack(pady=5)

    # Student Email
    tk.Label(window, text="Student Email:", bg="#eef2f7").pack()
    email_entry = tk.Entry(window, width=35)
    email_entry.pack(pady=5)

    # Course Dropdown
    tk.Label(window, text="Course:", bg="#eef2f7").pack()

    course_entry = ttk.Combobox(
        window,
        state="readonly",
        width=32
    )
    course_entry.pack(pady=5)

    # Load available courses from CourseDB
    def load_courses():

        conn = None

        try:
            conn = connect_database("CourseDB")

            if not conn:
                raise Exception("Could not connect to CourseDB.")

            cursor = conn.cursor()

            cursor.execute(
                "SELECT course_name FROM Courses ORDER BY course_name"
            )

            courses = cursor.fetchall()

            course_entry["values"] = [
                course[0] for course in courses
            ]

            cursor.close()

            if courses:
                course_entry.current(0)

        except Exception as error:
            messagebox.showerror(
                "Course Error",
                str(error)
            )

        finally:
            if conn and conn.is_connected():
                conn.close()

    load_courses()

    # Payment Amount
    tk.Label(window, text="Payment Amount:", bg="#eef2f7").pack()
    amount_entry = tk.Entry(window, width=35)
    amount_entry.pack(pady=5)

    def save_student():

        name = name_entry.get().strip()
        email = email_entry.get().strip()
        course_name = course_entry.get().strip()
        amount_text = amount_entry.get().strip()

        # Check that all fields are filled
        if not name or not email or not course_name or not amount_text:
            messagebox.showerror(
                "Error",
                "Please fill in all fields."
            )
            return

        # Validate student name
        if not all(
            character.isalpha() or character.isspace()
            for character in name
        ) or not any(character.isalpha() for character in name):

            messagebox.showerror(
                "Invalid Name",
                "Please enter a valid name using letters only."
            )
            return

        # Validate Gmail address
        email_pattern = r"^[A-Za-z0-9._%+-]+@gmail\.com$"

        if not re.fullmatch(email_pattern, email, re.IGNORECASE):
            messagebox.showerror(
                "Invalid Email",
                "Please enter a valid email ending with @gmail.com."
            )
            return

        # Validate payment amount
        try:
            amount = Decimal(amount_text.replace(",", ""))

            if not amount.is_finite() or amount < 0:
                raise InvalidOperation

        except InvalidOperation:
            messagebox.showerror(
                "Invalid Amount",
                "Please enter a valid payment amount."
            )
            return

        student_conn = None
        payment_conn = None

        try:
            # Connect to the databases
            student_conn = connect_database("StudentDB")
            payment_conn = connect_database("PaymentDB")

            if not student_conn or not payment_conn:
                raise Exception("Database connection failed.")

            # Save student details
            student_cursor = student_conn.cursor()

            student_cursor.execute(
                """
                INSERT INTO Students (name, email, programme)
                VALUES (%s, %s, %s)
                """,
                (name, email, course_name)
            )

            student_id = student_cursor.lastrowid
            student_conn.commit()

            # Save payment details
            payment_cursor = payment_conn.cursor()

            payment_cursor.execute(
                """
                INSERT INTO Payments (student_id, amount)
                VALUES (%s, %s)
                """,
                (student_id, amount)
            )

            payment_conn.commit()

            student_cursor.close()
            payment_cursor.close()

            messagebox.showinfo(
                "Success",
                f"Student registered successfully!\n\n"
                f"Student ID: {student_id}\n"
                f"Course: {course_name}\n"
                "Student and payment records saved successfully."
            )

            # Clear form
            name_entry.delete(0, tk.END)
            email_entry.delete(0, tk.END)
            course_entry.set("")
            amount_entry.delete(0, tk.END)

        except Exception as error:

            messagebox.showerror(
                "Registration Error",
                str(error)
            )

        finally:

            for conn in [student_conn, payment_conn]:
                if conn and conn.is_connected():
                    conn.close()

    # Save Button
    tk.Button(
        window,
        text="SAVE STUDENT",
        command=save_student,
        bg="#2563eb",
        fg="white",
        font=("Arial", 11, "bold"),
        width=22,
        height=2
    ).pack(pady=15)