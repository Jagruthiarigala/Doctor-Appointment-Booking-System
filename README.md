# Doctor Appointment Booking System (DocCare)

A responsive web application built using HTML5, CSS3, JavaScript, Python (Flask), and MySQL for scheduling and managing doctor appointments.

## Features
- Browse doctors and search or filter by specialization
- View individual doctor profiles (experience, qualification, fee, availability)
- Patient registration and login with password hashing and session handling
- Appointment booking with real-time slot availability checks to avoid double-booking
- View, reschedule, or cancel appointments from the patient dashboard
- About Us and Contact Us pages (contact inquiries stored in MySQL)

## Tech Stack
- Frontend: HTML5, CSS3, JavaScript
- Backend: Python, Flask
- Database: MySQL

## Setup
1. Open MySQL Workbench and execute `schema.sql` to create the `doctor_booking` database, tables, and sample doctors.
2. Copy `.env.example` to `.env` and set your MySQL password in `DB_PASSWORD`.
3. Create and activate a virtual environment, then install dependencies:
   ```bash
   python -m venv .venv
   source .venv/Scripts/activate
   pip install -r requirements.txt
   ```
4. Start the Flask server:
   ```bash
   python app.py
   ```
5. Open `http://127.0.0.1:5000` in your browser.
