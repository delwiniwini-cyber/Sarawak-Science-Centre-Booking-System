"""Main menu and program entry point for the Visitor Booking System."""

from datetime import date
from visitor import Visitor
from booking import Booking
from schedule import Schedule
from activity import Activity, activities, activity_menu
from ticket import Ticket
from discount import Discount, discounts
from payment import QRPayment, OnlineBanking
from announcement import Announcement
from faq import FAQ
from contact_us import ContactUs
from feedback import Feedback
from exceptions import InvalidVisitorCountError, InvalidDiscountError


def display_menu():
    """Display the system's main menu."""
    print("\n===== VISITOR BOOKING SYSTEM =====")
    options = [
        "Register visitor", "View schedule", "View activities",
        "Create booking", "Generate/add ticket", "Apply discount",
        "Make payment", "View announcement", "View FAQ",
        "Contact us", "Submit feedback", "View my bookings", "Exit"
    ]
    for number, option in enumerate(options, start=1):
        print(f"{number}. {option}")


def process_payments(payment_methods):
    """Process QR and bank payments through the same interface."""
    for payment in payment_methods:
        payment.initiate_payment()
        if payment.payment_status == "Processing":
            print("\n1. Successful (simulation)")
            print("2. Failed (simulation)")
            while True:
                result = input("Select payment result (1-2): ").strip()
                if result in ("1", "2"):
                    break
                print("Invalid selection.")
            payment.confirm_payment(result == "1")
        payment.display_receipt()


def get_sample_data():
    """Create sample schedules, activity and information content."""
    activity = activities[0]

    schedules = [
        Schedule("S001", "1-12-2026", "10:00 AM - 12:00 PM", 30),
        Schedule("S002", "1-12-2026", "02:00 PM - 04:00 PM", 25),
        Schedule("S003", "2-12-2026", "10:00 AM - 12:00 PM", 20),
        Schedule("S004", "2-12-2026", "02:00 PM - 04:00 PM", 20),
        Schedule("S005", "3-12-2026", "10:00 AM - 12:00 PM", 30),
        Schedule("S006", "3-12-2026", "02:00 PM - 04:00 PM", 25),
    ]

    for item in schedules:
        for activity_item in activities:
            item.add_activity(activity_item)

    announcement = Announcement(
        "AN001", "Welcome", "Welcome to the Visitor Booking System.", str(date.today())
    )
    faq = FAQ("F001", "How do I book?", "Register first, then create a booking.")
    return schedules, activity, announcement, faq


def main():
    """Run the menu-driven Visitor Booking System."""
    schedule, activity, announcement, faq = get_sample_data()
    visitors = []
    bookings = []
    tickets = []
    payments = []
    enquiries = []
    feedback_items = []
    booking_number = 1
    ticket_number = 1
    payment_number = 1

    while True:
        display_menu()
        choice = input("Choose an option (1-13): ").strip()

        try:
            if choice == "1":
                print("-----------------------------")
                print("     VISITOR REGISTRATION    ")
                print("-----------------------------")
                name = input("Name: ").strip()
                email = input("Email: ").strip()
                phone = input("Phone: ").strip()
                print('-----------------------------')
                visitor = Visitor(f"V{len(visitors)+1:03}", name, email, phone)
                visitors.append(visitor)
                print("VISITOR REGISTERED SUCCESSFULLY.")

            elif choice == "2":
                print("\n--- AVAILABLE SCHEDULES ---")
                for idx, item in enumerate(schedule, start=1):
                    print(f"{idx}. {item.view_schedule()}")
                    print("-" * 35)


            elif choice == "3":
                activity_menu()

            elif choice == "4":
                if not visitors:
                    print("Please register a visitor first.")
                    continue
                print("Registered visitors:")
                for i, visitor in enumerate(visitors, start=1):
                    print(f"{i}. {visitor}")
                index = int(input("Select visitor number: ")) - 1
                visitor = visitors[index]

                print("\nAvailable schedules:")
                for i, item in enumerate(schedule, start=1):
                    print(f"{i}. {item.schedule_id} ({item.visit_date} | {item.time_slot}) - {item.available_slots} slots")
                sched_index = int(input("Select schedule number: ")) - 1
                selected_schedule = schedule[sched_index]

                count = int(input("Number of visitors: "))

                booking = Booking(
                    f"B{booking_number:03}", visitor, str(date.today()),
                    "Online", count, selected_schedule
                )
                if booking.create_booking():
                    bookings.append(booking)
                    booking_number += 1
                    print("------- BOOKING CONFIRMED: -------", booking.view_booking_details())
                else:
                    print("Booking could not be confirmed. Check available slots.")
            elif choice == "5":
                if not bookings:
                    print("Create a booking first.")
                    continue

                booking = bookings[-1]

                print("\n===== TICKET SYSTEM =====")
                print("1. Sarawakians")
                print("2. Non-Sarawakians")

                residency_choice = input("Select residency (1-2): ").strip()

                residencies = {
                    "1": "Sarawakians",
                    "2": "Non-Sarawakians"
                }

                if residency_choice not in residencies:
                    print("Invalid residency.")
                    continue

                residency = residencies[residency_choice]

                prices = {
                    "Sarawakians": {
                        "Adult": 10.00,
                        "Child": 0.00,
                        "Senior": 5.00,
                        "Student": 5.00,
                        "OKU": 0.00
                    },
                    "Non-Sarawakians": {
                        "Adult": 20.00,
                        "Child": 0.00,
                        "Senior": 10.00,
                        "Student": 5.00,
                        "OKU": 0.00
                    }
                }

                categories = list(prices[residency])

                for i, category in enumerate(categories, start=1):
                    print(f"{i}. {category} - RM{prices[residency][category]:.2f}")

                category_choice = input("Select category (1-5): ").strip()

                if category_choice not in ("1", "2", "3", "4", "5"):
                    print("Invalid category.")
                    continue

                ticket_type = categories[int(category_choice) - 1]

                price = prices[residency][ticket_type]

                ticket = Ticket(
                    f"T{ticket_number:03}",
                    residency,
                    ticket_type,
                    price
                )

                print("Ticket code:", ticket.generate_ticket())

                booking.add_ticket(ticket)
                tickets.append(ticket)
                ticket_number += 1

                print(ticket.display_ticket())

            elif choice == "6":
                if not bookings or not bookings[-1].tickets:
                    print("Create a booking and add a ticket first.")
                    continue

                print("\n===== AVAILABLE DISCOUNTS =====")

                for discount in discounts:
                    print(f"{discount.discount_code} - {discount.discount_percentage}%")

                code = input("Enter discount code: ").strip()

                selected_discount = None

                for discount in discounts:
                    if discount.validate_discount(code):
                        selected_discount = discount
                        break

                if selected_discount is not None:
                    bookings[-1].apply_discount(selected_discount)

                    print("Discount applied successfully!")
                    print(f"New total: RM{bookings[-1].calculate_final_total():.2f}")

                else:
                    print("Invalid discount code.")

            elif choice == "7":
                if not bookings or not bookings[-1].tickets:
                    print("Create a booking and add a ticket first.")
                    continue
                booking = bookings[-1]
                if booking.status == "Paid":
                    print("This booking has already been paid.")
                    continue
                amount = booking.calculate_final_total()
                payment_id = f"P{payment_number:03}"
                args = (payment_id, amount, booking.booking_id, booking.visitor.email)
                print("\n===== PAYMENT SUMMARY =====")
                print(f"Booking ID: {booking.booking_id}")
                print(f"Email: {booking.visitor.email}")
                print(f"Total Amount: RM{amount:.2f}")
                if amount == 0:
                    payment = QRPayment(*args)
                else:
                    print("1. QR Payment")
                    print("2. Online Banking")
                    method = input("Select payment method (1-2): ").strip()
                    if method == "1":
                        payment = QRPayment(*args)
                    elif method == "2":
                        for key, bank in OnlineBanking.SUPPORTED_BANKS.items():
                            print(f"{key}. {bank}")
                        bank_choice = input("Select bank (1-6): ").strip()
                        if bank_choice not in OnlineBanking.SUPPORTED_BANKS:
                            print("Invalid bank selection.")
                            continue
                        payment = OnlineBanking(*args, OnlineBanking.SUPPORTED_BANKS[bank_choice])
                    else:
                        print("Invalid payment method.")
                        continue
                process_payments([payment])
                payments.append(payment)
                payment_number += 1
                if payment.payment_status == "Paid":
                    booking.status = "Paid"

            elif choice == "8":
                print(announcement.display_announcement())

            elif choice == "9":
                while True:
                    print("\n===== FAQ =====")
                    print("1. View All FAQs")
                    print("2. Search FAQ")
                    print("3. Back to Main Menu")
                    faq_choice = input("Choose an option (1-3): ").strip()

                    if faq_choice == "1":
                        for item in FAQ.faq_list:
                            item.view_FAQ()
                    elif faq_choice == "2":
                        keyword = input("Enter keyword: ").strip()
                        if not keyword:
                            print("Please enter a keyword.")
                            continue
                        results = faq.search_FAQ(keyword)
                        if results:
                            for item in results:
                                item.view_FAQ()
                        else:
                            print("No matching FAQ found.")
                    elif faq_choice == "3":
                        break
                    else:
                        print("Invalid option.")

            elif choice == "10":
                print("\n===== CONTACT US =====")
                email = input("Your email: ").strip()
                message = input("Your enquiry: ").strip()
                enquiry = ContactUs(f"E{len(enquiries)+1:03}", email, message)
                if enquiry.submit_enquiry():
                    enquiries.append(enquiry)
                    enquiry.view_contact_details()

            elif choice == "11":
                print("\n===== FEEDBACK =====")
                comments = input("Comments: ").strip()
                rating = int(input("Rating (1-5): "))
                item = Feedback(f"F{len(feedback_items)+1:03}", comments, rating)
                if item.submit_feedback():
                    feedback_items.append(item)
                    item.view_feedback()

            elif choice == "12":
                if not visitors:
                    print("No visitors registered.")
                    continue
                for i, visitor in enumerate(visitors, start=1):
                    print(f"{i}. {visitor}")
                index = int(input("Select visitor number: ")) - 1
                visitor = visitors[index]
                visitor_bookings = visitor.view_bookings(bookings)
                if visitor_bookings:
                    for item in visitor_bookings:
                        print(item.view_booking_details())
                else:
                    print("No bookings found for this visitor.")

            elif choice == "13":
                print("Thank you for using the Visitor Booking System.")
                break

            else:
                print("Please choose a number from 1 to 13.")

        except (ValueError, IndexError, InvalidVisitorCountError, InvalidDiscountError) as error:
            print("Input error:", error)


if __name__ == "__main__":
    main()
