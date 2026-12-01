
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation
from connection import connect_database

def open_payments(parent):

    window = tk.Toplevel(parent)
    window.title("Payment Management")
    window.geometry("750x550")
    window.configure(bg="#eef2f7")

    tk.Label(
        window,
        text="PAYMENT MANAGEMENT",
        font=("Arial", 18, "bold"),
        bg="#eef2f7",
        fg="#1e3a8a"
    ).pack(pady=15)

    # Student selection
    tk.Label(
        window,
        text="Select Student:",
        bg="#eef2f7",
        font=("Arial", 11)
    ).pack(pady=5)

    student_box = ttk.Combobox(
        window,
        state="readonly",
        width=45
    )
    student_box.pack(pady=5)

    # Payment amount
    tk.Label(
        window,
        text="Payment Amount:",
        bg="#eef2f7",
        font=("Arial", 11)
    ).pack(pady=5)

    amount_entry = tk.Entry(window, width=48)
    amount_entry.pack(pady=5)

    # Payment records table
    columns = ("payment_id", "student_id", "amount")

    table = ttk.Treeview(
        window,
        columns=columns,
        show="headings",
        height=12
    )

    table.heading("payment_id", text="Payment ID")
    table.heading("student_id", text="Student ID")
    table.heading("amount", text="Amount")

    table.column("payment_id", width=150, anchor="center")
    table.column("student_id", width=150, anchor="center")
    table.column("amount", width=200, anchor="e")

    table.pack(fill="both", expand=True, padx=20, pady=15)

    # Store student names and IDs
    student_data = {}

    def load_students():

        conn = connect_database("StudentDB")

        if conn is None:
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT student_id, name
                FROM Students
                ORDER BY name
            """)

            students = cursor.fetchall()

            student_data.clear()

            choices = []

            for student_id, name in students:
                display = f"{student_id} - {name}"
                student_data[display] = student_id
                choices.append(display)

            student_box["values"] = choices

            if choices:
                student_box.current(0)
                load_payments()

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            cursor.close()
            conn.close()

    def load_payments(event=None):

        for item in table.get_children():
            table.delete(item)

        selected = student_box.get()

        if not selected:
            return

        student_id = student_data.get(selected)

        if student_id is None:
            return

        conn = connect_database("PaymentDB")

        if conn is None:
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT payment_id, student_id, amount
                FROM Payments
                WHERE student_id = %s
                ORDER BY payment_id
            """, (student_id,))

            for row in cursor.fetchall():
                table.insert(
                    "",
                    tk.END,
                    values=(
                        row[0],
                        row[1],
                        f"{row[2]:,.2f}"
                    )
                )

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            cursor.close()
            conn.close()

    def save_payment():

        selected = student_box.get()
        amount_text = amount_entry.get().strip()

        if not selected:
            messagebox.showwarning(
                "Missing Student",
                "Please select a student."
            )
            return

        try:
            amount = Decimal(amount_text)

            if not amount.is_finite() or amount <= 0:
                raise InvalidOperation

            if amount.as_tuple().exponent < -2:
                raise InvalidOperation

        except InvalidOperation:
            messagebox.showwarning(
                "Invalid Amount",
                "Enter a valid positive amount with no more than two decimal places."
            )
            return

        student_id = student_data[selected]

        conn = connect_database("PaymentDB")

        if conn is None:
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO Payments (student_id, amount)
                VALUES (%s, %s)
            """, (student_id, amount))

            conn.commit()

            amount_entry.delete(0, tk.END)

            load_payments()

            messagebox.showinfo(
                "Success",
                "Payment recorded successfully."
            )

        except Exception as error:
            conn.rollback()
            messagebox.showerror("Payment Error", str(error))

        finally:
            cursor.close()
            conn.close()

    student_box.bind(
        "<<ComboboxSelected>>",
        load_payments
    )

    tk.Button(
        window,
        text="RECORD PAYMENT",
        command=save_payment,
        bg="#2563eb",
        fg="white",
        font=("Arial", 11, "bold"),
        width=22
    ).pack(pady=8)

    load_students()
