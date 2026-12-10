TECHTITANS — SARAWAK SCIENCE CENTRE EXHIBITION BOOKING SYSTEM
Revised version | Educational OOP prototype
==========================================================

HOW TO RUN (WINDOWS / ANACONDA)
1. Extract the entire ZIP. Keep the images folder beside the .py files.
2. In Anaconda Prompt, use cd to enter the VisitorBookingSystem folder.
   Example: cd "C:\Users\User\Downloads\TechTitans_Revised\VisitorBookingSystem"
   Adjust this path to your extracted folder.
3. Install the dependencies ONCE in the same Python environment:
      python -m pip install -r requirements.txt
4. Start the graphical application:
      python main.py
   (python gui.py also works.)
5. Select 13 Exit or click X; confirm Exit. The GUI closes normally.

HOW TO RUN IN JUPYTER NOTEBOOK / ANACONDA NAVIGATOR
1. Launch Jupyter Notebook using Anaconda Navigator.
2. Navigate into the extracted VisitorBookingSystem folder.
3. Open VisitorBookingSystem_test.ipynb.
4. Run the first CODE cell (Shift+Enter).
   It starts the same application in a separate desktop window.
   The notebook kernel remains available; you do NOT need to interrupt it.
5. Close the GUI using menu 13 Exit. Run the optional status cell to check closure.
   If the notebook was moved outside the project folder, move it back before running.
   A desktop GUI requires a local graphical desktop; remote/headless Jupyter cannot
   display a native Tkinter window on a separate computer.
   If tkinter is missing from your Anaconda environment: conda install tk

PRESENTATION DEMO
- Register visitor: Jane Doe / jane@example.com / 0123456789.
- Try registering a name of 12345 first. Error appears, form remains editable,
  and invalid information is not stored.
- Choose a schedule and 2 visitors. The capacity reduces by 2.
- Generate a Sarawakians Adult ticket (RM10 each, total RM20).
- Enter SARAWAKADULT10. Final total becomes RM18.
- Try an incorrect discount; it must not change the total.
- Start QR Payment; select Failed first. Retry and select Successful.
  Alternatively choose Online Banking and a supported demo bank.
- View My Bookings; check Paid, ticket code, amount and payment attempts.
- Test the remaining pages: activities, announcement, FAQ, contact and feedback.
- Open OOP Tour, explain the ten requirements and trace the live objects.
- Select 13 Exit; open the notebook's optional status cell to confirm closure.

FILES
main.py                    Default GUI entry point
gui.py                     Tkinter views, buttons, error dialogs, and exit handler
session.py                 Application controller; coordinates original model objects
sample_data.py             Sample schedules, announcement, activities and FAQ
validation.py              Input validation functions
visitor.py                 Visitor
booking.py                 Booking
schedule.py                Schedule
activity.py                Activity
ticket.py                  Ticket
discount.py                Discount
payment.py                 AdmissionFee, Payment, OnlinePayment, QRPayment, OnlineBanking
announcement.py            Announcement
faq.py                     FAQ
contact_us.py              ContactUs
feedback.py                Feedback
exceptions.py              BookingError and its specialized exceptions
oop_tour.py                R1–R10 code-to-concept mapping for academic demonstration
launcher.py                Non-blocking notebook launcher
test_system.py             Automated functional/OOP tests
test_gui.py                Optional live desktop GUI smoke tests
TEST_RESULTS.txt           Actual test output from the development environment
LECTURER_FEEDBACK_CHECKLIST.md  Improvement and presentation verification checklist
images/                    Original group-supplied images and GUI fallback artwork

RUBRIC / REQUIREMENTS
Mapping follows the original project README and lecturer's ScienceSphere slides
(pages 31–40). The separate formal marking sheet was not included in the ZIP.
See OOP Tour or LECTURER_FEEDBACK_CHECKLIST.md for traceability.
Each requirement is marked at its actual implementation using Python comments
# [R1] through # [R10]. See R1_R10_TAG_INDEX.md for file names and line numbers.
No marks are claimed or guaranteed.

TESTING
Run: python -m unittest discover -v
19 functional tests passed in the development environment; the two additional
desktop GUI tests were skipped there because no graphical display was available.
On your Windows desktop, run the command again so the live Tkinter tests can run,
then manually check all menu buttons and visual layout before submission.

CLASSROOM DEMO LIMITATIONS
- No real payment, transfer, bank credentials, authentication or official SSCiEX
  connection. QR is a generated text QR containing simulated transaction details.
- Booking information is held in memory only and resets on closing the GUI.
- One ticket category applies to the entire booking, as in the supplied gui.py.
  For a mixed group, create separate bookings for different categories.
- Prices and schedules are sample data, not verified official centre fees/times.
  Dates are generated for the next three days to make demonstration practical.
- Images from the supplied ZIP are preserved. Verify permission and add their
  original source/credit before final submission; fallback images are illustrative.

PROFESSIONAL EDITION UPDATE
See START_HERE.md for installation, QR admission, live source tour and current
verification. The payment QR is separate from the paid admission pass. The new
Admission Desk operates only on the local desktop; the mobile link is read-only.
All records remain in memory. The mobile admission server closes with the GUI.
The requirements file now includes ReportLab for the downloadable PDF ticket.
