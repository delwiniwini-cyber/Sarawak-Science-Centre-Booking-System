VISITOR BOOKING SYSTEM
======================

HOW TO RUN
1. Extract the VisitorBookingSystem folder.
2. Open a terminal or command prompt in that folder.
3. Run: python main.py

FILES
- main.py: menu and program entry point
- visitor.py, booking.py, schedule.py, activity.py, ticket.py, discount.py:
  core booking classes
- payment.py: abstract Payment class and online payment subclasses
- announcement.py, faq.py, contact_us.py, feedback.py: visitor information features
- exceptions.py: custom exceptions

ASSIGNMENT REQUIREMENTS COVERED
R1: More than eight classes.
R2: Constructors and a class attribute (Visitor.visitor_count).
R3: Three private attributes with properties and setters:
    Booking.number_of_visitors, Ticket.price, Discount.discount_percentage.
R4: Abstract Payment class with two abstract methods.
R5: Three-level payment inheritance:
    Payment -> OnlinePayment -> QRPayment / OnlineBanking.
R6: Polymorphism: QRPayment and OnlineBanking are used through common methods.
R7: Booking classmethod and Ticket staticmethod.
R8: BookingError with two child exceptions.
R9: Menu-driven program in main.py, separate from class files.
R10: Multiple Python files and docstrings.

DEMO NOTES
- Register a visitor before creating a booking.
- Create a booking, add a ticket, optionally apply code SAVE10, then pay.
- The demo discount percentage is entered by the user.
- The data is stored in memory only and resets when the program closes.
- This is an educational console project, not a production booking/payment service.
