document.addEventListener("DOMContentLoaded", () => {
    // Mobile navbar toggle
    const menuToggle = document.getElementById("menuToggle");
    const navLinks = document.getElementById("navLinks");
    if (menuToggle && navLinks) {
        menuToggle.addEventListener("click", () => {
            navLinks.classList.toggle("active");
        });
    }

    // Show/hide password toggle on login page
    const togglePass = document.getElementById("togglePassword");
    const passwordInput = document.getElementById("password");
    if (togglePass && passwordInput) {
        togglePass.addEventListener("click", () => {
            const isHidden = passwordInput.type === "password";
            passwordInput.type = isHidden ? "text" : "password";
        });
    }

    // Confirm password check on registration form
    const registerForm = document.getElementById("registerForm");
    if (registerForm) {
        registerForm.addEventListener("submit", (e) => {
            const pass = document.getElementById("password").value;
            const confirm = document.getElementById("confirm_password").value;
            if (pass !== confirm) {
                e.preventDefault();
                alert("Passwords do not match!");
            }
        });
    }

    // Booking page: live summary + clickable time slot pills + booked-slot check
    const doctorSelect = document.getElementById("doctor_id");
    const dateInput = document.getElementById("appointment_date");
    const slotInput = document.getElementById("time_slot");
    const slotButtons = document.querySelectorAll(".slot-btn");
    const slotStatus = document.getElementById("slotStatus");
    const bookingForm = document.getElementById("bookingForm");

    const summaryDocImg = document.getElementById("summaryDocImg");
    const summaryDocName = document.getElementById("summaryDocName");
    const summaryDocSpec = document.getElementById("summaryDocSpec");
    const summaryDate = document.getElementById("summaryDate");
    const summaryTime = document.getElementById("summaryTime");
    const summaryFee = document.getElementById("summaryFee");

    function updateSummary() {
        if (doctorSelect && doctorSelect.selectedOptions.length) {
            const opt = doctorSelect.selectedOptions[0];
            if (summaryDocName) summaryDocName.textContent = opt.dataset.name || "";
            if (summaryDocSpec) summaryDocSpec.textContent = opt.dataset.spec || "";
            if (summaryFee) summaryFee.textContent = `Rs. ${opt.dataset.fee || 0}`;
            if (summaryDocImg && opt.dataset.img) summaryDocImg.src = opt.dataset.img;
        }
        if (dateInput && summaryDate) {
            summaryDate.textContent = dateInput.value || "-";
        }
        if (slotInput && summaryTime) {
            summaryTime.textContent = slotInput.value || "Not selected";
        }
    }

    slotButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
            if (btn.disabled) return;
            slotButtons.forEach((b) => b.classList.remove("selected"));
            btn.classList.add("selected");
            if (slotInput) slotInput.value = btn.dataset.slot;
            updateSummary();
        });
    });

    async function refreshBookedSlots() {
        if (!doctorSelect || !dateInput || !slotButtons.length) return;
        const doctorId = doctorSelect.value;
        const selectedDate = dateInput.value;

        slotButtons.forEach((btn) => {
            btn.disabled = false;
            btn.classList.remove("selected");
        });
        if (slotInput) slotInput.value = "";
        updateSummary();

        if (!doctorId || !selectedDate) return;

        try {
            const res = await fetch(
                `/api/booked-slots?doctor_id=${encodeURIComponent(doctorId)}&date=${encodeURIComponent(selectedDate)}`
            );
            const data = await res.json();
            const booked = data.booked_slots || [];

            slotButtons.forEach((btn) => {
                if (booked.includes(btn.dataset.slot)) {
                    btn.disabled = true;
                }
            });

            if (slotStatus) {
                slotStatus.textContent = booked.length
                    ? `${booked.length} slot(s) already booked on this date.`
                    : "All time slots are available on this date.";
            }
        } catch (err) {
            console.error("Failed to fetch booked slots:", err);
        }
    }

    if (doctorSelect && dateInput) {
        doctorSelect.addEventListener("change", refreshBookedSlots);
        dateInput.addEventListener("change", refreshBookedSlots);
        refreshBookedSlots();
    }

    if (bookingForm) {
        bookingForm.addEventListener("submit", (e) => {
            if (slotInput && !slotInput.value) {
                e.preventDefault();
                alert("Please select an available time slot.");
            }
        });
    }

    // Appointment details page: toggle reschedule panel
    const toggleRescheduleBtn = document.getElementById("toggleRescheduleBtn");
    const reschedulePanel = document.getElementById("reschedulePanel");
    if (toggleRescheduleBtn && reschedulePanel) {
        toggleRescheduleBtn.addEventListener("click", () => {
            const isOpen = reschedulePanel.style.display === "block";
            reschedulePanel.style.display = isOpen ? "none" : "block";
        });
    }

    // Cancel confirmation dialog
    document.querySelectorAll(".cancel-form").forEach((form) => {
        form.addEventListener("submit", (e) => {
            if (!confirm("Are you sure you want to cancel this appointment?")) {
                e.preventDefault();
            }
        });
    });
});
