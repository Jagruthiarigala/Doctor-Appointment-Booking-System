import os
from datetime import date
from functools import wraps
from dotenv import load_dotenv
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
import mysql.connector
from mysql.connector import Error
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

TIME_SLOTS = [
    "09:00 AM",
    "10:00 AM",
    "11:00 AM",
    "12:00 PM",
    "02:00 PM",
    "03:00 PM",
    "04:00 PM",
    "05:00 PM",
]


def get_db_connection():
    """Create and return a MySQL database connection using environment variables."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "doctor_booking"),
    )


def login_required(view_func):
    """Redirect unauthenticated visitors to the login page."""
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "patient_id" not in session:
            flash("Please log in first to continue.", "warning")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped_view


@app.route("/")
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM doctors ORDER BY id LIMIT 3")
    featured_doctors = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("index.html", doctors=featured_doctors)


@app.route("/doctors")
def doctors():
    query = request.args.get("q", "").strip()
    spec = request.args.get("spec", "").strip()

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    sql = "SELECT * FROM doctors WHERE 1=1"
    params = []
    if query:
        sql += " AND (LOWER(name) LIKE %s OR LOWER(specialization) LIKE %s)"
        like_q = f"%{query.lower()}%"
        params.extend([like_q, like_q])
    if spec:
        sql += " AND specialization = %s"
        params.append(spec)
    sql += " ORDER BY id"

    cursor.execute(sql, tuple(params))
    doctor_list = cursor.fetchall()

    cursor.execute("SELECT DISTINCT specialization FROM doctors ORDER BY specialization")
    specializations = [row["specialization"] for row in cursor.fetchall()]

    cursor.close()
    conn.close()
    return render_template(
        "doctors.html",
        doctors=doctor_list,
        specializations=specializations,
        search_query=query,
        selected_spec=spec,
    )


@app.route("/doctors/<int:doctor_id>")
def doctor_profile(doctor_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM doctors WHERE id = %s", (doctor_id,))
    doctor = cursor.fetchone()
    cursor.close()
    conn.close()

    if not doctor:
        flash("Doctor not found.", "warning")
        return redirect(url_for("doctors"))
    return render_template("doctor_profile.html", doctor=doctor)


@app.route("/about")
def about():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM doctors")
    doctor_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(DISTINCT specialization) FROM doctors")
    spec_count = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return render_template("about.html", doctor_count=doctor_count, spec_count=spec_count)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not subject or not message:
            flash("Please fill in all fields.", "danger")
        else:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO contact_messages (name, email, subject, message) VALUES (%s, %s, %s, %s)",
                (name, email, subject, message),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Thank you! Your message has been sent to our clinic team.", "success")
            return redirect(url_for("contact"))

    return render_template("contact.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not phone or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id FROM patients WHERE email = %s", (email,))
            if cursor.fetchone():
                flash("An account with this email already exists. Please log in.", "warning")
                return redirect(url_for("login"))

            password_hash = generate_password_hash(password)
            cursor.execute(
                "INSERT INTO patients (name, email, phone, password_hash) VALUES (%s, %s, %s, %s)",
                (name, email, phone, password_hash),
            )
            conn.commit()
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("login"))
        except Error as exc:
            conn.rollback()
            flash(f"Database error: {exc}", "danger")
        finally:
            cursor.close()
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM patients WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["patient_id"] = user["id"]
            session["patient_name"] = user["name"]
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(url_for("appointments"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/book", methods=["GET", "POST"])
@login_required
def book():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM doctors ORDER BY id")
    doctors_list = cursor.fetchall()

    selected_doctor_id = request.args.get("doctor_id", "")
    if not selected_doctor_id and doctors_list:
        selected_doctor_id = str(doctors_list[0]["id"])
    today_str = date.today().isoformat()

    if request.method == "POST":
        doctor_id = request.form.get("doctor_id", "")
        appointment_date = request.form.get("appointment_date", "")
        time_slot = request.form.get("time_slot", "")
        reason = request.form.get("reason", "").strip()

        if not doctor_id or not appointment_date or not time_slot:
            flash("Please select a doctor, date, and time slot.", "danger")
        elif appointment_date < today_str:
            flash("Please choose today or a future date.", "danger")
        elif time_slot not in TIME_SLOTS:
            flash("Invalid time slot selected.", "danger")
        else:
            cursor.execute(
                """
                SELECT id FROM appointments
                WHERE doctor_id = %s AND appointment_date = %s AND time_slot = %s
                  AND status IN ('Confirmed', 'Pending', 'Booked')
                """,
                (doctor_id, appointment_date, time_slot),
            )
            if cursor.fetchone():
                flash("That slot is already booked for this doctor. Please choose another time.", "warning")
            else:
                cursor.execute(
                    """
                    INSERT INTO appointments (patient_id, doctor_id, appointment_date, time_slot, reason, status)
                    VALUES (%s, %s, %s, %s, %s, 'Confirmed')
                    """,
                    (session["patient_id"], doctor_id, appointment_date, time_slot, reason),
                )
                conn.commit()
                new_id = cursor.lastrowid
                cursor.close()
                conn.close()
                flash("Appointment confirmed successfully!", "success")
                return redirect(url_for("appointment_details", appointment_id=new_id))

    cursor.close()
    conn.close()
    return render_template(
        "book.html",
        doctors=doctors_list,
        time_slots=TIME_SLOTS,
        selected_doctor_id=selected_doctor_id,
        today=today_str,
    )


@app.route("/api/booked-slots")
@login_required
def api_booked_slots():
    doctor_id = request.args.get("doctor_id")
    appointment_date = request.args.get("date")
    if not doctor_id or not appointment_date:
        return jsonify({"booked_slots": []})

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT time_slot FROM appointments
        WHERE doctor_id = %s AND appointment_date = %s
          AND status IN ('Confirmed', 'Pending', 'Booked')
        """,
        (doctor_id, appointment_date),
    )
    booked = [row[0] for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return jsonify({"booked_slots": booked})


@app.route("/appointments")
@app.route("/dashboard")
@login_required
def appointments():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT a.id, a.appointment_date, a.time_slot, a.reason, a.status,
               d.id AS doctor_id, d.name AS doctor_name, d.specialization, d.consultation_fee, d.image
        FROM appointments a
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.patient_id = %s
        ORDER BY a.appointment_date DESC, a.id DESC
        """,
        (session["patient_id"],),
    )
    my_appointments = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("appointments.html", appointments=my_appointments)


@app.route("/appointments/<int:appointment_id>")
@login_required
def appointment_details(appointment_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT a.*, d.name AS doctor_name, d.specialization, d.consultation_fee,
               d.rating, d.reviews_count, d.image, p.name AS patient_name, p.email AS patient_email
        FROM appointments a
        JOIN doctors d ON a.doctor_id = d.id
        JOIN patients p ON a.patient_id = p.id
        WHERE a.id = %s AND a.patient_id = %s
        """,
        (appointment_id, session["patient_id"]),
    )
    appt = cursor.fetchone()
    cursor.close()
    conn.close()

    if not appt:
        flash("Appointment not found.", "warning")
        return redirect(url_for("appointments"))

    return render_template(
        "appointment_details.html",
        appt=appt,
        time_slots=TIME_SLOTS,
        today=date.today().isoformat(),
    )


@app.route("/appointments/<int:appointment_id>/reschedule", methods=["POST"])
@login_required
def reschedule_appointment(appointment_id):
    new_date = request.form.get("appointment_date", "")
    new_slot = request.form.get("time_slot", "")
    today_str = date.today().isoformat()

    if not new_date or not new_slot or new_date < today_str or new_slot not in TIME_SLOTS:
        flash("Please choose a valid future date and time slot.", "danger")
        return redirect(url_for("appointment_details", appointment_id=appointment_id))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM appointments WHERE id = %s AND patient_id = %s",
        (appointment_id, session["patient_id"]),
    )
    appt = cursor.fetchone()
    if not appt or appt["status"] == "Cancelled":
        cursor.close()
        conn.close()
        flash("Appointment cannot be rescheduled.", "warning")
        return redirect(url_for("appointments"))

    cursor.execute(
        """
        SELECT id FROM appointments
        WHERE doctor_id = %s AND appointment_date = %s AND time_slot = %s
          AND status IN ('Confirmed', 'Pending', 'Booked') AND id != %s
        """,
        (appt["doctor_id"], new_date, new_slot, appointment_id),
    )
    if cursor.fetchone():
        cursor.close()
        conn.close()
        flash("That time slot is already booked. Choose another slot.", "warning")
        return redirect(url_for("appointment_details", appointment_id=appointment_id))

    cursor.execute(
        "UPDATE appointments SET appointment_date = %s, time_slot = %s, status = 'Confirmed' WHERE id = %s",
        (new_date, new_slot, appointment_id),
    )
    conn.commit()
    cursor.close()
    conn.close()
    flash("Appointment rescheduled successfully!", "success")
    return redirect(url_for("appointment_details", appointment_id=appointment_id))


@app.route("/cancel/<int:appointment_id>", methods=["POST"])
@login_required
def cancel_appointment(appointment_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE appointments SET status = 'Cancelled' WHERE id = %s AND patient_id = %s AND status != 'Cancelled'",
        (appointment_id, session["patient_id"]),
    )
    conn.commit()
    updated = cursor.rowcount
    cursor.close()
    conn.close()

    if updated:
        flash("Appointment cancelled.", "info")
    else:
        flash("Appointment could not be cancelled.", "warning")

    return redirect(url_for("appointments"))


if __name__ == "__main__":
    app.run(debug=True)
