import os
import django
from datetime import date, time, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'servicemate.settings')
django.setup()

from django.core.management import call_command
from accounts.models import CustomUser, Address
from services.models import Category, Service, ProviderProfile
from bookings.models import TimeSlot, Booking
from reviews.models import Review

def run_seed():
    print("[INFO] Applying database migrations...")
    call_command('makemigrations', 'accounts', 'services', 'bookings', 'reviews', interactive=False)
    call_command('migrate', interactive=False)

    if CustomUser.objects.filter(username='admin').exists():
        print("[INFO] Database already contains seed data.")
        return

    print("[INFO] Creating Superuser & Platform Administrator...")
    admin = CustomUser.objects.create_superuser('admin', 'admin@servicemate.com', os.environ.get('SERVICEMATE_ADMIN_PW', 'ChangeMeAdmin!2026'), role=CustomUser.Role.ADMIN)

    # 1. Create Categories
    cats = [
        Category.objects.create(name='Appliance Repair', slug='appliance-repair', icon_class='bi-snow'),
        Category.objects.create(name='Electrician', slug='electrician', icon_class='bi-lightning-charge'),
        Category.objects.create(name='Plumbing', slug='plumbing', icon_class='bi-droplet'),
        Category.objects.create(name='Cleaning', slug='cleaning', icon_class='bi-stars'),
    ]

    # 2. Create Employees / Technicians (With Employee ID & Queue Count)
    u_rajesh = CustomUser.objects.create_user('rajesh', 'rajesh@servicemate.com', 'tech123', role=CustomUser.Role.PROVIDER, phone_number='+91 9811223344', city='Lucknow')
    p_rajesh = ProviderProfile.objects.create(
        user=u_rajesh,
        employee_id='EMP-201',
        business_name='Rajesh Kumar (Electrician & AC)',
        skill_category='Appliance Repair',
        bio='Certified HVAC and electrical specialist with 6+ years experience in inverter split AC deep jet wash and safety diagnostics.',
        experience_years=6,
        is_approved=True,
        average_rating=4.88,
        active_queue_count=1
    )

    u_vikram = CustomUser.objects.create_user('vikram', 'vikram@servicemate.com', 'tech123', role=CustomUser.Role.PROVIDER, phone_number='+91 9822334455', city='Lucknow')
    p_vikram = ProviderProfile.objects.create(
        user=u_vikram,
        employee_id='EMP-202',
        business_name='Vikram Singh (Plumbing Solutions)',
        skill_category='Plumbing',
        bio='Expert in concealed pipeline leakage, sanitary fittings, motor pump repair, and high-pressure drain auger clearance.',
        experience_years=8,
        is_approved=True,
        average_rating=4.82,
        active_queue_count=0 # Lowest queue!
    )

    u_amit = CustomUser.objects.create_user('amit', 'amit@servicemate.com', 'tech123', role=CustomUser.Role.PROVIDER, phone_number='+91 9833445566', city='Lucknow')
    p_amit = ProviderProfile.objects.create(
        user=u_amit,
        employee_id='EMP-203',
        business_name='Amit Sharma (Deep Cleaning Lead)',
        skill_category='Cleaning',
        bio='Specialist in full-home deep sanitization, machine floor buffing, and kitchen degreasing.',
        experience_years=5,
        is_approved=True,
        average_rating=4.91,
        active_queue_count=2
    )

    # 3. Create Services with Base Price & Active Offers
    s1 = Service.objects.create(
        category=cats[0],
        title='Deep AC Servicing & Gas Topup',
        description='High-pressure jet pump coil wash, gas pressure inspection, filter sanitization, and cooling check.',
        price=699.00,
        discount=150.00,
        promo_code='SUMMER150',
        offer_title='Save ₹150 with code SUMMER150',
        duration_minutes=60
    )

    s2 = Service.objects.create(
        category=cats[3],
        title='Complete Home Deep Cleaning',
        description='Machine floor buffing, kitchen degreasing, bathroom descaling, window channels, and dust mite sanitization.',
        price=1499.00,
        discount=300.00,
        promo_code='FESTIVE300',
        offer_title='Festive Offer: ₹300 OFF',
        duration_minutes=180
    )

    s3 = Service.objects.create(
        category=cats[1],
        title='Short Circuit & Electrical Inspection',
        description='MCB tripping diagnosis, earthing continuity test, heavy load testing, and switchboard rewire.',
        price=299.00,
        discount=50.00,
        promo_code='SAFETY50',
        offer_title='Instant ₹50 Off with code SAFETY50',
        duration_minutes=45
    )

    s4 = Service.objects.create(
        category=cats[2],
        title='Kitchen Sink & Drain Unclogging',
        description='High-pressure drain auger snake clearing, trap cleaning, leak sealing, and pipe joint gasket replacement.',
        price=349.00,
        discount=70.00,
        promo_code='DRAIN70',
        offer_title='Save ₹70 on plumbing overhaul',
        duration_minutes=40
    )

    # 4. Create Customer and Address
    cust = CustomUser.objects.create_user('yash', 'yash@example.com', 'user123', role=CustomUser.Role.CUSTOMER, phone_number='+91 9876543210', city='Lucknow')
    addr = Address.objects.create(user=cust, street='Flat 302, Green Valley Apartments', landmark='Near Sahara Hospital', area='Gomti Nagar', city='Lucknow', pincode='226010', is_default=True)

    # 5. Create TimeSlot and Booking with 6-Digit OTP
    ts = TimeSlot.objects.create(provider=p_rajesh, date=date.today() + timedelta(days=2), start_time=time(11, 30), end_time=time(13, 30), is_booked=True)
    bkg = Booking.objects.create(
        customer=cust,
        service=s1,
        assigned_employee=p_rajesh,
        timeslot=ts,
        address=addr,
        status=Booking.Status.ASSIGNED,
        base_price=699.00,
        discount_amount=150.00,
        total_price=549.00,
        start_otp='849201',
        invoice_number='INV-SM-2026-9812'
    )

    print("[SUCCESS] ServiceMate database successfully seeded with technicians, least-queue queues, 6-digit OTPs, and tax invoices!")
    print("Seed complete. Configure SERVICEMATE_ADMIN_PW before local use.")
    

if __name__ == '__main__':
    run_seed()
