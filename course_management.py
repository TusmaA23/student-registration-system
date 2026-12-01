
import tkinter as tk
from tkinter import ttk, messagebox
from connection import connect_database


def open_courses(parent):

    window = tk.Toplevel(parent)
    window.title("Course Management")
    window.geometry("750x550")
    window.configure(bg="#eef2f7")
    window.resizable(False, False)

    tk.Label(
        window,
        text="COURSE MANAGEMENT",
        font=("Arial", 18, "bold"),
        bg="#eef2f7",
        fg="#1e3a8a"
    ).pack(pady=20)

    # Course Name
    tk.Label(
        window,
        text="Course Name:",
        bg="#eef2f7"
    ).pack()

    course_entry = tk.Entry(window, width=35)
    course_entry.pack(pady=5)

    # Department Dropdown
    tk.Label(
        window,
        text="Department:",
        bg="#eef2f7"
    ).pack()

    department_entry = ttk.Combobox(
        window,
        values=[
            "Computing and Informatics",
            "Business",
            "Education",
            "Pharmacy",
            "Law"
        ],
        state="readonly",
        width=32
    )
    department_entry.pack(pady=5)

    def save_course():

        course_name = course_entry.get().strip()
        department = department_entry.get().strip()

        # Check that all fields are filled
        if not course_name or not department:
            messagebox.showerror(
                "Error",
                "Please enter the course name and select a department."
            )
            return

        conn = None

        try:
            # Connect to CourseDB
            conn = connect_database("CourseDB")

            if not conn:
                raise Exception("Could not connect to CourseDB.")

            cursor = conn.cursor()

            # Save course details
            cursor.execute(
                """
                INSERT INTO Courses (course_name, department)
                VALUES (%s, %s)
                """,
                (course_name, department)
            )

            conn.commit()
            cursor.close()

            messagebox.showinfo(
                "Success",
                "Course added successfully!"
            )

            # Clear the form
            course_entry.delete(0, tk.END)
            department_entry.set("")

            # Refresh the courses table
            load_courses()

        except Exception as error:
            messagebox.showerror(
                "Course Error",
                str(error)
            )

        finally:
            if conn and conn.is_connected():
                conn.close()

    # Save Button
    tk.Button(
        window,
        text="SAVE COURSE",
        command=save_course,
        bg="#2563eb",
        fg="white",
        font=("Arial", 11, "bold"),
        width=20
    ).pack(pady=15)

    # Courses Table
    tk.Label(
        window,
        text="AVAILABLE COURSES",
        font=("Arial", 12, "bold"),
        bg="#eef2f7"
    ).pack(pady=10)

    columns = ("course_id", "course_name", "department")

    table = ttk.Treeview(
        window,
        columns=columns,
        show="headings",
        height=10
    )

    table.heading("course_id", text="Course ID")
    table.heading("course_name", text="Course Name")
    table.heading("department", text="Department")

    table.column("course_id", width=100, anchor="center")
    table.column("course_name", width=250)
    table.column("department", width=300)

    table.pack(fill="both", expand=True, padx=20, pady=10)

    def load_courses():

        for item in table.get_children():
            table.delete(item)

        conn = None

        try:
            conn = connect_database("CourseDB")

            if not conn:
                raise Exception("Could not connect to CourseDB.")

            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT course_id, course_name, department
                FROM Courses
                ORDER BY course_id
                """
            )

            records = cursor.fetchall()

            for record in records:
                table.insert("", tk.END, values=record)

            cursor.close()

        except Exception as error:
            messagebox.showerror(
                "Error",
                str(error)
            )

        finally:
            if conn and conn.is_connected():
                conn.close()

    # Refresh Button
    tk.Button(
        window,
        text="REFRESH COURSES",
        command=load_courses,
        bg="#475569",
        fg="white",
        width=20
    ).pack(pady=10)

    # Load existing courses when window opens
    load_courses()
