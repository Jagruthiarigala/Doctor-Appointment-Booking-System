CREATE DATABASE IF NOT EXISTS doctor_booking;
USE doctor_booking;

DROP TABLE IF EXISTS appointments;
DROP TABLE IF EXISTS contact_messages;
DROP TABLE IF EXISTS doctors;
DROP TABLE IF EXISTS patients;

CREATE TABLE patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE doctors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    specialization VARCHAR(100) NOT NULL,
    qualification VARCHAR(120) NOT NULL,
    experience_years INT NOT NULL,
    available_days VARCHAR(100) NOT NULL,
    consultation_fee INT NOT NULL,
    rating DECIMAL(2,1) NOT NULL DEFAULT 4.8,
    reviews_count INT NOT NULL DEFAULT 95,
    bio TEXT NOT NULL,
    image VARCHAR(120) NOT NULL
);

CREATE TABLE appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appointment_date DATE NOT NULL,
    time_slot VARCHAR(30) NOT NULL,
    reason VARCHAR(255),
    status VARCHAR(20) NOT NULL DEFAULT 'Confirmed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
);

CREATE TABLE contact_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL,
    subject VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO doctors (name, specialization, qualification, experience_years, available_days, consultation_fee, rating, reviews_count, bio, image) VALUES
('Dr. Ananya Sharma', 'Cardiology', 'MBBS, MD (Cardiology)', 10, 'Mon - Sat | 09:00 AM - 05:00 PM', 600, 4.9, 120, 'Dr. Ananya Sharma is a highly experienced Cardiologist with over 10 years of clinical expertise in preventive heart care and diagnostics.', 'doc-female-1.svg'),
('Dr. Rahul Verma', 'Dermatology', 'MBBS, MD (Dermatology)', 7, 'Mon - Sat | 10:00 AM - 05:00 PM', 500, 4.8, 96, 'Dr. Rahul Verma specializes in clinical dermatology, skin allergy care, and modern dermatological treatments.', 'doc-male-1.svg'),
('Dr. Priya Nair', 'Pediatrics', 'MBBS, DCH (Pediatrics)', 8, 'Mon - Sat | 09:00 AM - 04:00 PM', 450, 4.9, 110, 'Dr. Priya Nair provides compassionate pediatric care, childhood immunizations, and developmental wellness guidance.', 'doc-female-2.svg'),
('Dr. Karthik Reddy', 'Orthopedics', 'MBBS, MS (Orthopedics)', 12, 'Tue - Sat | 10:00 AM - 05:00 PM', 700, 4.7, 87, 'Dr. Karthik Reddy has 12 years of experience treating joint pain, sports injuries, and orthopedic rehabilitation.', 'doc-male-2.svg'),
('Dr. Sneha Iyer', 'General Medicine', 'MBBS, MD (General Medicine)', 6, 'Mon - Sun | 09:00 AM - 05:00 PM', 350, 4.8, 104, 'Dr. Sneha Iyer focuses on primary healthcare, fever management, chronic condition follow-ups, and family wellness.', 'doc-female-1.svg'),
('Dr. Vikram Rao', 'ENT', 'MBBS, MS (ENT)', 9, 'Mon - Fri | 10:00 AM - 04:00 PM', 500, 4.7, 74, 'Dr. Vikram Rao diagnoses and treats ear, nose, throat, and sinus conditions with patient-friendly care.', 'doc-male-1.svg');
