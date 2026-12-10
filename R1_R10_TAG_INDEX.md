# R1–R10 source tag index

Generated from current application files. The original rubric mapping is preserved. Test classes are excluded from application class counts.

## R1 — Classes and objects
- `activity.py:4` — Class definition: Activity.
- `activity.py:41` — Create the original Activity objects.
- `admission.py:38` — Class definition: AdmissionPass, one group pass per paid booking.
- `announcement.py:7` — Class definition: Announcement.
- `booking.py:5` — Class definition: Booking.
- `contact_us.py:4` — Class definition: ContactUs.
- `discount.py:10` — Class definition: Discount.
- `discount.py:136` — Create predefined Discount objects.
- `faq.py:1` — Class definition: FAQ.
- `feedback.py:4` — Class definition: Feedback.
- `payment.py:35` — Class definition: AdmissionFee.
- `payment.py:99` — Class definition: Payment.
- `payment.py:151` — Class definition: OnlinePayment.
- `payment.py:175` — Class definition: QRPayment.
- `payment.py:234` — Class definition: OnlineBanking.
- `sample_data.py:15` — Create Schedule objects for the available visit slots.
- `sample_data.py:20` — Create the announcement object.
- `sample_data.py:23` — Create a FAQ object.
- `schedule.py:4` — Class definition: Schedule.
- `session.py:41` — Instantiate Visitor during registration.
- `session.py:55` — Instantiate Booking and link Visitor and Schedule objects.
- `session.py:76` — Instantiate Ticket for a booking.
- `session.py:108` — Instantiate the selected concrete payment class.
- `session.py:132` — Instantiate ContactUs when an enquiry is submitted.
- `session.py:140` — Instantiate Feedback when a visitor submits feedback.
- `ticket.py:13` — Class definition: Ticket.
- `visitor.py:4` — Class definition: Visitor.

## R2 — Constructors and class attributes
- `activity.py:7` — Constructor initialises the instance attributes.
- `admission.py:40` — Store a snapshot of the actual paid booking, not a payment QR.
- `announcement.py:9` — Class attribute counts Announcement instances.
- `announcement.py:12` — Constructor initialises the instance attributes.
- `booking.py:9` — Constructor initialises the instance attributes.
- `contact_us.py:6` — Constructor initialises the instance attributes.
- `discount.py:17` — Class attribute counts Discount instances.
- `discount.py:21` — Constructor initialises the instance attributes.
- `faq.py:4` — Shared class attribute stores FAQ objects.
- `faq.py:7` — Constructor initialises the instance attributes.
- `feedback.py:7` — Shared class attribute stores submitted feedback objects.
- `feedback.py:10` — Constructor initialises the instance attributes.
- `payment.py:104` — Constructor initialises the payment object's state.
- `payment.py:156` — Constructor initialises the payment object's state.
- `payment.py:180` — Constructor initialises the payment object's state.
- `payment.py:248` — Constructor initialises the payment object's state.
- `schedule.py:8` — Constructor initialises the instance attributes.
- `ticket.py:17` — Constructor initialises the instance attributes.
- `visitor.py:8` — Class attribute shared by Visitor instances.
- `visitor.py:11` — Constructor initialises the instance attributes.

## R3 — Encapsulation
- `announcement.py:23` — Property getter controls access to the internal attribute.
- `announcement.py:28` — Property setter validates the value before assignment.
- `announcement.py:36` — Property getter controls access to the internal attribute.
- `announcement.py:41` — Property setter validates the value before assignment.
- `booking.py:23` — Property getter exposes the private number_of_visitors attribute safely.
- `booking.py:29` — Property setter validates number_of_visitors before updating private state.
- `discount.py:37` — Property getter exposes the private discount_percentage attribute safely.
- `discount.py:43` — Property setter validates discount_percentage before updating private state.
- `ticket.py:28` — Property getter exposes the private price attribute safely.
- `ticket.py:34` — Property setter validates price before updating private state.

## R4 — Abstraction
- `payment.py:100` — Abstract parent class; subclasses must implement its abstract methods.
- `payment.py:114` — Abstract method defines a required interface for concrete payment classes.
- `payment.py:120` — Abstract method defines a required interface for concrete payment classes.

## R5 — Inheritance
- `payment.py:152` — Inheritance: derived class extends the parent class.
- `payment.py:158` — Reuse the inherited constructor with super().
- `payment.py:176` — Inheritance: derived class extends the parent class.
- `payment.py:182` — Reuse the inherited constructor with super().
- `payment.py:235` — Inheritance: derived class extends the parent class.
- `payment.py:257` — Reuse the inherited constructor with super().

## R6 — Polymorphism
- `payment.py:186` — Method overriding: this payment type implements its own behaviour.
- `payment.py:213` — Method overriding: this payment type implements its own behaviour.
- `payment.py:263` — Method overriding: this payment type implements its own behaviour.
- `payment.py:282` — Method overriding: this payment type implements its own behaviour.
- `session.py:110` — Call the same interface on QRPayment or OnlineBanking; the concrete method runs.
- `session.py:125` — Polymorphic confirmation uses the same method name for either payment type.

## R7 — Class and static methods
- `announcement.py:64` — Class method receives cls to operate on the class.
- `announcement.py:70` — Static method performs validation without self or cls.
- `booking.py:81` — Class method receives cls to operate on the class.
- `discount.py:100` — Class method receives cls to operate on the class.
- `discount.py:107` — Static method performs validation without self or cls.
- `ticket.py:73` — Static method performs validation without self or cls.

## R8 — Custom exceptions
- `booking.py:34` — Reject invalid visitor count with a custom exception.
- `discount.py:47` — Reject an invalid discount using a custom exception.
- `discount.py:53` — Reject an invalid discount using a custom exception.
- `exceptions.py:3` — Custom exception used in booking validation and error handling.
- `exceptions.py:8` — Custom exception used in booking validation and error handling.
- `exceptions.py:13` — Custom exception used in booking validation and error handling.
- `gui.py:470` — Catch invalid input, display an error and allow the user to retry.
- `session.py:52` — Convert invalid count input to a booking-specific exception.

## R9 — Interactive application
- `gui.py:331` — Menu-driven GUI: all 13 numbered options are connected to callbacks.
- `gui.py:351` — Build clickable menu buttons that execute their linked functions.
- `gui.py:598` — GUI booking action delegates to the application controller and model.
- `gui.py:916` — Menu option 13 closes the program through the GUI.
- `main.py:3` — Start the menu-driven GUI application.

## R10 — Code structure
- `admission.py:67` — Keep mobile HTTP and PDF exports separate from the Tkinter presentation.
- `launcher.py:8` — Separate notebook launcher starts a non-blocking GUI process.
- `main.py:4` — Separate entry point imports the presentation module.
- `session.py:27` — Controller module keeps application operations separate from presentation and models.
