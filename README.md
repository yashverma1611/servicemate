# ServiceMate — Local On-Demand Services Booking Platform

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.0.6-darkgreen.svg)](https://www.djangoproject.com/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)](https://getbootstrap.com/)
[![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3.4-38bdf8.svg)](https://tailwindcss.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An enterprise-grade, tri-role local home services marketplace engineered with **Python 3.11, Django 5 MVT architecture, SQLite/PostgreSQL, AJAX, and Tailwind/Bootstrap UI**.

Engineered as part of the **Industrial Training & Final Project (Subject Code: NBCA 308P)** at **City College of Management, Lucknow**, under the domain *Web Development - Python* by **Surya Kant Tripathi** under the supervision of **Mr. Danish Khan**.

---

## 🌟 Key Engineering Features & Recent Upgrades

### 1. 🛡️ Admin Service & Pricing Command Center
- **Dynamic Service Publishing**: Admins can publish new services on the fly specifying Category, Service Title, Description, Base Price (₹), and Service Duration (minutes).
- **Pricing & Promotional Offer Layer**: Control price adjustments, active discounts (%), promotional titles (e.g., *"Summer AC Mega Discount"*), and coupon promo codes (e.g., `SUMMER20`, `FESTIVE15`) with real-time checkout application.

### 2. 👷 Dedicated Employee / Technician Panel
- **Role-Based Technician Hub**: Separate technician interface switchable across staff members (`EMP-201 Rajesh Kumar`, `EMP-202 Vikram Singh`, `EMP-203 Amit Sharma`).
- **Live Workload Queues**: Technicians view assigned jobs, customer contact details, service addresses, and scheduled time slots in real time.

### 3. ⚖️ Smart Least-Queue Workload Auto-Dispatch Engine
- **Automated Workload Balancing**: When a customer books a service, the system evaluates all active registered technicians in the domain and automatically assigns the job to the technician with the **least active work queue** (`min(active_queue_count)`).
- **Tie-Breaker Logic**: In case of identical queue counts, the algorithm prioritizes higher customer ratings (`average_rating` descending) to ensure superior service delivery.

### 4. 🔑 Two-Party 6-Digit Work Start OTP Handshake
- **Anti-Fraud Physical Arrival Verification**: Upon booking, a cryptographically secure 6-digit OTP (e.g., `849201`) is generated and presented exclusively to the customer on their booking pass.
- **Enforced Execution Gate**: Technicians cannot transition a booking from `ASSIGNED` to `IN PROGRESS` without physically receiving and inputting this 6-digit OTP into their Employee Panel, guaranteeing physical presence at the customer's doorstep before work starts.

### 5. ⭐ Verified Customer Review & Rating System
- **Closed-Loop Feedback**: Customers can submit 1-to-5 star ratings and detailed written feedback for any service.
- **Dynamic Rating Recalculation**: Submitting a review recalculates the service's aggregate rating and updates the technician's professional reputation score in real time.

### 6. 🎧 Customer Help Center & Ticketing
- **Interactive Knowledge Base**: Searchable FAQ accordions covering cancellations, warranty coverage, technician background verification, and refund procedures.
- **Live Ticket Creation**: Customers can submit priority support tickets with instant ticket tracking IDs (e.g., `TKT-82910`) and access direct 24x7 phone/email helplines.

### 7. 🧾 Itemized GST Tax Invoicing
- **Indian Tax Compliant (SAC 998714)**: Automated invoice generation with unique invoice numbers (`INV-2026-XXXX`), itemized service charges, discount deductions, and 18% GST (9% CGST + 9% SGST).
- **Official Print & PDF Export**: Includes authorized signature stamp, 30-day service warranty seal, and one-click printable receipt.

---

## 🏗️ System Architecture & Database Schema

```mermaid
erDiagram
    CustomUser ||--o| TechnicianProfile : "extends"
    CustomUser ||--o{ Address : "saves"
    CustomUser ||--o{ Booking : "books"
    TechnicianProfile ||--o{ Service : "performs"
    Category ||--o{ Service : "classifies"
    Service ||--o{ Booking : "reserved_in"
    Booking ||--o| Review : "evaluated_by"
    Booking ||--o| Invoice : "generates"
    CustomUser ||--o{ SupportTicket : "submits"

    CustomUser {
        int id PK
        string username
        string email
        string role "CUSTOMER | TECHNICIAN | ADMIN"
        string phone
    }
    TechnicianProfile {
        int id PK
        string employee_id "EMP-201"
        string full_name
        string specialty
        int active_queue_count
        decimal average_rating
    }
    Service {
        int id PK
        string title
        decimal price
        decimal discount
        string promo_code
        string offer_title
    }
    Booking {
        int id PK
        string booking_id "BK-XXXXXX"
        string start_otp "6-digit OTP"
        boolean is_otp_verified
        string status "ASSIGNED | IN PROGRESS | COMPLETED"
        decimal total_price
    }
    Review {
        int id PK
        int rating "1-5 stars"
        string comment
    }
    Invoice {
        string invoice_number "INV-2026-XXXX"
        decimal subtotal
        decimal cgst
        decimal sgst
        decimal total_paid
    }
```

---

## 🚀 Quick Start Guide

### 1. Instant Zero-Dependency Browser Demo (GitHub Pages Ready)
Open the standalone interactive client directly in any browser:
```
index.html (or double-click index.html in the repository root)
```
*No Python, Node, or database installation required! Switch between Customer, Employee, and Admin views with one click.*

### 2. Full Django Server Setup

```bash
cd C:/Users/KRIN/.gemini/antigravity/scratch/05-servicemate-django

# 1. Create and activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Seed demo data (Technicians, Services, Promo Offers)
python seed_data.py

# 4. Start Django server
python manage.py runserver
```
Navigate to: **`http://127.0.0.1:8000`**

---

## 🔑 Demo Login Credentials & Access Passwords

> [!IMPORTANT]
> **Work Start OTP Verification**: When a customer books a service, a 6-digit Work Start OTP (e.g. `849201`) is displayed on their booking pass. The technician (`EMP-201 Rajesh`) must enter this exact OTP to transition the booking from `ASSIGNED` to `IN PROGRESS`.

| Role | Username / ID | Password | Portal View | Access Capabilities |
| :--- | :--- | :--- | :--- | :--- |
| **Super Admin** | `admin` | `admin123` | Admin View | Add new services, adjust prices, edit promo discounts, manage technician staff |
| **Lead Technician** | `rajesh` (`EMP-201`) | `tech123` | Employee View | View assigned work queue, verify customer 6-digit OTP, complete jobs |
| **Technician 2** | `vikram` (`EMP-202`) | `tech123` | Employee View | AC repair & electrical technician with queue counter |
| **Technician 3** | `amit` (`EMP-203`) | `tech123` | Employee View | Plumbing specialist with queue counter |
| **Customer** | `suryakant` | `user123` | Customer View | Book services, view 6-digit start OTP, submit verified reviews, download GST tax invoice |

### 🏷️ Active Promo / Discount Coupons
- **`SUMMER20`** — 20% Instant Discount on AC & deep cleaning services
- **`FESTIVE15`** — 15% Festive Discount on home electrical & plumbing repairs

---

## 💡 Key Technical Viva / Interview Q&A

1. **How does the Least-Queue Auto-Dispatch algorithm work?**
   * *Answer*: When a customer places a booking, the system queries active technicians offering that service category, sorts them by `active_queue_count ASC` (with `average_rating DESC` as tie-breaker), and assigns the top candidate. It increments their active queue count and sets the booking state to `ASSIGNED`.
2. **Why is the 6-digit Work Start OTP critical in on-demand service platforms?**
   * *Answer*: It prevents "phantom starts" and disputes. The customer receives the OTP upon booking; the technician must physically arrive, inspect the site, and request the OTP from the customer before the system permits transitioning the status to `IN PROGRESS`.
3. **How is the GST calculated on the invoice?**
   * *Answer*: Service charges fall under Service Accounting Code (SAC) `998714` (Maintenance and repair services). A total of 18% GST is levied, split evenly into 9% CGST (Central GST) and 9% SGST (State GST) calculated on the discounted taxable value.
4. **How do you prevent double-booking of time slots in Django?**
   * *Answer*: By combining database-level unique constraints `unique_together = ('technician', 'date', 'start_time')` with atomic transactions using row-level locking `select_for_update()` inside a `transaction.atomic()` block during booking creation.
5. **How is the aggregate service and technician rating recalculated?**
   * *Answer*: When a customer submits a review, a Django `post_save` signal or overridden model `save()` method aggregates all completed ratings using Django ORM's `Avg('rating')` and atomically updates `average_rating` on the associated `Service` and `TechnicianProfile`.

---

## 📄 License & Attribution
Designed and engineered by **Surya Kant Tripathi** (BCA 3rd Sem, Roll No. 2511755060095) under the supervision of **Mr. Danish Khan**, Assistant Professor, City College of Management, Lucknow.
Licensed under the [MIT License](LICENSE).
