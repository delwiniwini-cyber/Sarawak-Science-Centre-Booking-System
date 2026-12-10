"""Application controller: connects the original OOP models to the GUI."""
from datetime import date
from contextlib import redirect_stdout
from io import StringIO
from visitor import Visitor
from booking import Booking
from ticket import Ticket
from discount import discounts
from payment import QRPayment, OnlineBanking
from contact_us import ContactUs
from feedback import Feedback
from sample_data import get_sample_data
from exceptions import InvalidVisitorCountError
from validation import validate_name, validate_email, validate_phone, whole_number, required_text

PRICES = {
    "Sarawakians": {"Adult": 10, "Child": 0, "Senior": 5, "Student": 5, "OKU": 0},
    "Non-Sarawakians": {"Adult": 20, "Child": 0, "Senior": 10, "Student": 5, "OKU": 0},
}

def quiet(method, *args):
    """Keep console-only messages out of the GUI; use return values and status."""
    with redirect_stdout(StringIO()):
        return method(*args)


# [R10] Controller module keeps application operations separate from presentation and models.
class BookingSession:
    """GUI session state; delegates business operations to original OOP classes."""
    def __init__(self):
        self.schedules, self.activities, self.announcement, self.faq = get_sample_data()
        self.visitors, self.bookings, self.tickets, self.payments = [], [], [], []
        self.enquiries, self.feedback_items = [], []
        self.payment_number = 1
        Feedback.feedback_list.clear()

    def register(self, name, email, phone):
        name, email, phone = validate_name(name), validate_email(email), validate_phone(phone)
        if any(v.email.casefold() == email.casefold() for v in self.visitors):
            raise ValueError("This email is already registered. Select the existing visitor.")
        # [R1] Instantiate Visitor during registration.
        visitor = Visitor(f"V{len(self.visitors)+1:03}", name, email, phone)
        if visitor.register():
            self.visitors.append(visitor)
        return visitor

    def book(self, visitor, schedule, count):
        if visitor not in self.visitors or schedule not in self.schedules:
            raise ValueError("Select a registered visitor and an available schedule.")
        try:
            count = whole_number(count, "Number of visitors")
        # [R8] Convert invalid count input to a booking-specific exception.
        except ValueError as error:
            raise InvalidVisitorCountError(str(error)) from error
        # [R1] Instantiate Booking and link Visitor and Schedule objects.
        booking = Booking(f"B{len(self.bookings)+1:03}", visitor,
                          str(date.today()), "Online", count, schedule)
        if not booking.create_booking():
            raise ValueError("Not enough available slots.")
        self.bookings.append(booking)
        return booking

    def ensure_editable(self, booking):
        if booking not in self.bookings or booking.status != "Confirmed":
            raise ValueError("Only an unpaid confirmed booking can be changed.")
        if any(p.booking == booking.booking_id and p.payment_status == "Processing"
               for p in self.payments):
            raise ValueError("Finish the current payment first.")

    def add_ticket(self, booking, residency, category):
        self.ensure_editable(booking)
        if booking.tickets:
            raise ValueError("This booking already has a ticket category. Use a separate booking for another category.")
        if residency not in PRICES or category not in PRICES[residency]:
            raise ValueError("Select a valid residency and ticket category.")
        # [R1] Instantiate Ticket for a booking.
        ticket = Ticket(f"T{len(self.tickets)+1:03}", residency, category,
                        PRICES[residency][category])
        ticket.generate_ticket()
        booking.add_ticket(ticket)
        self.tickets.append(ticket)
        return ticket

    def discount(self, booking, code):
        self.ensure_editable(booking)
        if not booking.tickets:
            raise ValueError("Generate a ticket first.")
        ticket = booking.tickets[0]
        region = "Sarawak" if ticket.residency == "Sarawakians" else "Non-Sarawak"
        match = next((d for d in discounts if d.validate_discount(code)
                      and d.visitor_category == ticket.ticket_type
                      and d.ticket_type == region), None)
        if match is None:
            raise ValueError("Invalid discount code for this ticket category and residency.")
        booking.apply_discount(match)
        return booking.calculate_final_total()

    def start_payment(self, booking, method, bank):
        self.ensure_editable(booking)
        if not booking.tickets:
            raise ValueError("Generate a ticket first.")
        if method not in ("QR Payment", "Online Banking"):
            raise ValueError("Select a valid payment method.")
        if method == "Online Banking" and bank not in OnlineBanking.SUPPORTED_BANKS.values():
            raise ValueError("Select a supported bank.")
        args = (f"P{self.payment_number:03}", booking.calculate_final_total(),
                booking.booking_id, booking.visitor.email)
        # [R1] Instantiate the selected concrete payment class.
        payment = QRPayment(*args) if method == "QR Payment" or args[1] == 0 else OnlineBanking(*args, bank)
        # [R6] Call the same interface on QRPayment or OnlineBanking; the concrete method runs.
        quiet(payment.initiate_payment)
        self.payments.append(payment)
        self.payment_number += 1
        if payment.payment_status == "Paid":
            booking.status = "Paid"
        return payment

    def finish_payment(self, booking, payment, successful):
        if (booking not in self.bookings or payment not in self.payments
                or payment.booking != booking.booking_id):
            raise ValueError("Payment does not belong to this booking.")
        if not isinstance(successful, bool):
            raise ValueError("Select successful or failed payment.")
        if payment.payment_status == "Processing":
            # [R6] Polymorphic confirmation uses the same method name for either payment type.
            quiet(payment.confirm_payment, successful)
        if payment.payment_status == "Paid":
            booking.status = "Paid"
        return payment.payment_status

    def contact(self, email, message):
        # [R1] Instantiate ContactUs when an enquiry is submitted.
        item = ContactUs(f"E{len(self.enquiries)+1:03}", validate_email(email), required_text(message, "Enquiry"))
        if quiet(item.submit_enquiry):
            self.enquiries.append(item)
            return item
        raise ValueError("Enquiry could not be submitted.")

    def feedback(self, comments, rating):
        # [R1] Instantiate Feedback when a visitor submits feedback.
        item = Feedback(f"F{len(self.feedback_items)+1:03}", required_text(comments, "Comments"), whole_number(rating, "Rating", 1, 5))
        if quiet(item.submit_feedback):
            self.feedback_items.append(item)
            return item
        raise ValueError("Enter comments and a rating from 1 to 5.")


    def update_activity(self, activity_id, name, description, availability):
        activity = next((a for a in self.activities if a.activity_id == activity_id), None)
        if activity is None or availability not in ("Available", "Unavailable"):
            raise ValueError("Select a valid activity and availability.")
        activity.update_activity(name, description)
        activity.set_availability(availability == "Available")
        return activity

    def cancel(self, booking):
        self.ensure_editable(booking)
        if not booking.cancel_booking():
            raise ValueError("Booking cannot be cancelled.")
        return booking

    def my_bookings(self, visitor):
        if visitor not in self.visitors:
            raise ValueError("Select a registered visitor.")
        return visitor.view_bookings(self.bookings)

