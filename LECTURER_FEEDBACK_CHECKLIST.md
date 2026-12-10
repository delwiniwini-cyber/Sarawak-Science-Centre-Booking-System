# TechTitans — Lecturer feedback response

## Improvements implemented

| Lecturer's feedback | Improvement | Evidence |
|---|---|---|
| 1. GUI | Main entry now launches a Tkinter interface with 13 numbered functions, Home and OOP Tour, navigation, forms, menus, pictures and error dialogs. | main.py, gui.py, notebook |
| 2. Validation | Name, email, phone, visitor count, capacity, ticket/discount choices, bank, activity updates, enquiry and rating validated. Invalid submissions preserve the form and do not create invalid records. | validation.py, class modules, session.py |
| 3. Stability and exit | GUI uses Tk event loop; Exit and window X destroy the root after confirmation. Jupyter launches a separate process, without a blocking console input loop. | launcher.py, gui.py, notebook |
| 4. OOP organisation | Original models retained, controller separated, properties validated, unified exception hierarchy, and code-to-class explanations included. | session.py, modules, oop_tour.py |
| 5. Functionality | Capacity, ticket price, discounts, failed/retried payment, paid status, cancellation and visitor-specific records stay connected. Functional tests cover every numbered option. | test_system.py, TEST_RESULTS.txt |
| 6. Design and interactivity | Existing group's photos and design retained, page navigation highlighted; booking journey connected; QR and bank simulation clearly labeled. Reference slides used for the GUI/backend structure and R1–R10 concepts. | gui.py, README.txt |
| 7. Assessment | R1–R10 traceability and live OOP Tour added. | oop_tour.py; see below |

## R1–R10 traceability

The following mapping is based on the original team's README and lecturer's ScienceSphere instructional slides (pages 31–40). Check any detailed numerical criteria in the separate marking rubric before submission.

| Requirement | Evidence to demonstrate |
|---|---|
| R1 Classes and objects | Original models in separate modules; registering/booking creates instances. |
| R2 Constructor and state | Visitor.__init__, Booking.__init__, Visitor.visitor_count. |
| R3 Encapsulation | Booking.__number_of_visitors, Ticket.__price, Discount.__discount_percentage with property getters and setters. |
| R4 Abstraction | Payment(ABC) and two @abstractmethod declarations. |
| R5 Inheritance | Payment → OnlinePayment → QRPayment / OnlineBanking. |
| R6 Polymorphism | BookingSession.start_payment / finish_payment invoke the same methods on different concrete payment methods. |
| R7 Static and class methods | Discount.validate_discount_code is actually used for code validation; Ticket.validate_ticket_code; Booking.create_walk_in_booking and Discount.get_discount_count. |
| R8 Custom exceptions | BookingError → InvalidVisitorCountError / InvalidDiscountError; try/except in GUI guard; invalid input can be corrected. |
| R9 GUI mapping | Register button → BookingSession.register → Visitor; booking button → BookingSession.book → Booking.create_booking → Schedule.update_availability. |
| R10 Modules and testing | Separate files, docstrings, automated test suite, optional desktop checks, README. |

## Manual testing checklist (perform on the presentation computer)

The automated functional suite has passed. Live desktop tests were not executed in the headless development environment, so check the GUI on Windows and record the observed outcome. Do not mark a manual test as passed until actually completed.

| No. | Menu | Correct input / action | Invalid or edge case | Expected result |
|---|---|---|---|---|
| 1 | Register Visitor | Jane Doe, jane@example.com, 0123456789 | 12345 as name; bad email; alphabetic phone; duplicate email | Error and retry; valid visitor receives an ID |
| 2 | View Schedule | Open schedules | All slots booked | Remaining slots show 0, further booking rejected |
| 3 | View Activities | Browse, select activity and update availability | Numeric-only new name | Activity list updates; invalid name rejected |
| 4 | Create Booking | Select registered visitor, schedule, count 2 | 0, -1, 2.5, abc, over capacity | Booking confirms only for valid count; capacity decreases correctly |
| 5 | Generate Ticket | Sarawakians Adult | No booking; duplicate category | Correct ticket code and calculation; duplicate ticket prevented |
| 6 | Apply Discount | SARAWAKADULT10 | Incorrect/mismatched code | RM20 becomes RM18; wrong code does not change total |
| 7 | Make Payment | QR or Online Banking | Failed transaction, retry, duplicate paid transaction | Payment status and amount correct; paid booking locked |
| 8 | Announcements | Open page | No editable input | Current demo announcement appears |
| 9 | FAQ | View all; search "book" | Empty search or unmatched keyword | Prompt for keyword or show no matching FAQ |
| 10 | Contact Us | Valid email and enquiry | Invalid email or blank message | Valid enquiry recorded locally with reference; invalid rejected |
| 11 | Submit Feedback | Rating 5 and comments | Blank comments; rating limited to 1–5 | Valid feedback saved; error when comments blank |
| 12 | View My Bookings | Select a visitor | Visitor with no bookings; cancel unpaid booking | Only selected visitor's bookings appear; cancellation restores capacity |
| 13 | Exit | Confirm exit | Decline exit | GUI closes only after confirmation; notebook kernel stays available |

## Suggested roles during demonstration (based on existing project responsibilities)
- Visitor, Booking and Schedule: registration validation, capacity, relationships.
- Activity and Payment: activity availability and polymorphism/payment retry.
- Ticket, Discount and Announcement: encapsulation and discount validation.
- Contact, FAQ and Feedback: data validation, searching, and class objects.

Use OOP Tour to explain the actual source files and live instances. The full
separate marking rubric was not available; compare this checklist to that
rubric before final submission. This project is a desktop GUI rather than a
browser replica of the lecturer's example.
