
import tkinter as tk
from tkinter import ttk, messagebox
from connection import connect_database


def open_reports(parent):

    window = tk.Toplevel(parent)
    window.title("Combined Student Reports")
    window.geometry("1200x550")
    window.configure(bg="#eef2f7")
    window.resizable(True, True)

    tk.Label(
        window,
        text="COMBINED STUDENT REPORT",
        font=("Arial", 18, "bold"),
        bg="#eef2f7",
        fg="#1e3a8a"
    ).pack(pady=20)

    columns = (
        "student_id",
        "name",
        "email",
        "programme",
        "department",
        "payment"
    )

    table = ttk.Treeview(
        window,
        columns=columns,
        show="headings",
        height=14
    )

    table.heading("student_id", text="Student ID")
    table.heading("name", text="Student Name")
    table.heading("email", text="Email")
    table.heading("programme", text="Course")
    table.heading("department", text="Department")
    table.heading("payment", text="Payment Amount")

    table.column("student_id", width=80, anchor="center")
    table.column("name", width=150)
    table.column("email", width=190)
    table.column("programme", width=180)
    table.column("department", width=220)
    table.column("payment", width=150, anchor="e")

    table.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    def load_reports():

        for item in table.get_children():
            table.delete(item)

        student_conn = None
        course_conn = None
        payment_conn = None

        try:
            # Connect to all three databases
            student_conn = connect_database("StudentDB")
            course_conn = connect_database("CourseDB")
            payment_conn = connect_database("PaymentDB")

            if not all([
                student_conn,
                course_conn,
                payment_conn
            ]):
                raise Exception(
                    "Could not connect to all three databases."
                )

            student_cursor = student_conn.cursor()
            course_cursor = course_conn.cursor()
            payment_cursor = payment_conn.cursor()

            # Get student information
            student_cursor.execute("""
                SELECT student_id, name, email, programme
                FROM Students
                ORDER BY student_id
            """)

            students = student_cursor.fetchall()

            # Get courses and departments
            course_cursor.execute("""
                SELECT course_name, department
                FROM Courses
                ORDER BY course_name
            """)

            courses = course_cursor.fetchall()

            # Match course names with their departments
            course_data = {}

            for course_name, department in courses:
                course_data[course_name.strip().lower()] = department

            # Get student payments
            payment_cursor.execute("""
                SELECT student_id, amount
                FROM Payments
                ORDER BY payment_id
            """)

            payments = payment_cursor.fetchall()

            # Group payments by student ID
            payment_data = {}

            for student_id, amount in payments:
                payment_data.setdefault(
                    student_id, []
                ).append(f"{amount:,.2f}")

            # Combine information from all three databases
            for student_id, name, email, programme in students:

                course_name = programme or "Not assigned"

                department = course_data.get(
                    course_name.strip().lower(),
                    "Not listed in CourseDB"
                ) if programme else "Not assigned"

                student_payments = ", ".join(
                    payment_data.get(student_id, [])
                ) or "No payment"

                table.insert(
                    "",
                    tk.END,
                    values=(
                        student_id,
                        name,
                        email,
                        course_name,
                        department,
                        student_payments
                    )
                )

            student_cursor.close()
            course_cursor.close()
            payment_cursor.close()

            if not students:
                messagebox.showinfo(
                    "Reports",
                    "No student records found."
                )

        except Exception as error:
            messagebox.showerror(
                "Report Error",
                str(error)
            )

        finally:
            for conn in [
                student_conn,
                course_conn,
                payment_conn
            ]:
                if conn:
                    try:
                        conn.close()
                    except Exception:
                        pass

    tk.Button(
        window,
        text="REFRESH REPORT",
        command=load_reports,
        bg="#2563eb",
        fg="white",
        font=("Arial", 11, "bold"),
        width=20
    ).pack(pady=15)

    load_reports()
