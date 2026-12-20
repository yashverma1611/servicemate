# ServiceMate — On-Demand Home Services & Dispatch Prototype

**Interactive home-services marketplace prototype with category/keyword search, promo discounts, least-queue technician assignment, 6-digit job-start OTP verification, and printable tax invoices — paired with a Django 5.0 backend in the repository.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-f59e0b?style=flat-square)](https://yashverma1611.github.io/servicemate/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)

---

## Architecture & Author Role

- **Author & Engineer:** Yash Kumar Verma (Sole Builder)
- **Live Browser Demo (`index.html`):** Interactive Frontend Prototype built with HTML5, Tailwind CSS, and JavaScript (ES6+) — simulated state with 1-click Admin demo, category & text search, OTP check-in flow, and `Esc`-closable modals.
- **Backend Source (`manage.py`, `accounts/`, `bookings/`, `services/`, `reviews/`):** Django 5.0 + SQLite full-stack application included for local Python execution.

## Running Locally

```bash
# Browser Prototype: open index.html in any modern browser
# Optional Django Backend:
pip install -r requirements.txt
python manage.py migrate
python seed_data.py
python manage.py runserver
```

---

**Author:** Yash Kumar Verma · [Portfolio](https://yashverma1611.github.io/) · [GitHub](https://github.com/yashverma1611)
