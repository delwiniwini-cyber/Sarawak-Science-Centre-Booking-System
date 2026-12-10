# TechTitans | SSCBS Professional edition

## Start
Extract the entire ZIP. In Anaconda Prompt, navigate into VisitorBookingSystem and run:

```
python -m pip install -r requirements.txt
```

Open `VisitorBookingSystem_test.ipynb` in local Jupyter Notebook and run the first code cell. It now opens Tkinter on the notebook kernel thread directly, without launching a background process. The cell remains busy until the window closes. Alternatively run `python main.py` from an activated Anaconda Prompt.

## Booking and ticket
Register a visitor, create a booking, generate the ticket category, apply an optional discount, choose a payment method and confirm successful classroom payment. The new digital admission pass appears directly on Payment Confirmation. Download the PDF or PNG. My Bookings provides the same pass again. One pass covers the entire booking's visitor count. Failed/pending payments cannot produce an admission pass. Free admission generates a pass without payment confirmation.

## Mobile verification
Connect the laptop and phone to the same reachable Wi-Fi. Keep the desktop application open. Scan the admission QR with a phone camera (not the payment QR). The app uses a dynamically selected port and the detected LAN IPv4 address; if a VPN or network adapter gives the wrong address, set `SSC_LAN_IP` to the laptop Wi-Fi IPv4 address before launching. Allow the Python application through the private-network firewall if prompted. Without an available LAN address, the QR encodes the private pass token for manual verification instead.

Admission Desk is a local workstation control protected by the staff password. Paste the pass code or scanned URL to check it. On the booked date, record group admission once. A mobile refresh shows Admitted. Future and expired bookings cannot be admitted. Sample schedule dates remain the next three days. The phone cannot modify the booking or record admission. The app and all booking/pass records remain session-only; closing the application invalidates old QR links. Use a trusted network and sample visitor information only. No official science-centre connection or real financial transaction.

## OOP Tour
Select R1–R10; choose the actual code block by filename and line range, inspect/copy code, and navigate to the relevant GUI screen. Counts are calculated from application Python files (including nested server handler, abstract classes, exceptions and infrastructure, excluding tests). Live object counts reflect the current session, not the count of declarations. Related-class lists are illustrative selected mappings, not exhaustive exclusive counts. Original rubric mapping preserved; formal marking sheet was not provided.

## Verification
Run `python -m unittest discover -v`. The automated suite includes the original 21 tests plus six new tests. On a graphical desktop the Tkinter tests run; they skip in a headless environment without a display. See TEST_RESULTS.txt and QA_REPORT.md.

## Desktop launch fix (V4)
Extract this version into a new folder. Close previous versions and restart the notebook kernel. Run the first code cell only. A native startup window opens before the booking interface loads; it shows a traceback if interface construction fails. Do not use the old `launch_gui()` cell. The optional setup cell installs dependencies into the notebook environment.

If no window appears, restart the kernel and run the final **Check Tkinter** cell. This opens a small independent Tk window without importing the booking application. If it fails, copy its exact error and the Python path printed above it. In a local Anaconda environment, Tk can be installed using `conda install tk` in the matching environment. A cloud/headless kernel cannot display native Tk windows on your laptop.

Alternative: open Anaconda Prompt in the extracted VisitorBookingSystem folder and run `python main.py` (or use OPEN_SSCBS_WINDOWS.bat if Python is on PATH). The actual Windows machine has not been tested, so the exact original startup problem remains unconfirmed.

## Staff visitor register (V5)
Choose Staff / Visitor Records, enter `1234` and select Sign in. Search by name, booking reference or contact information, filter by booking status, and select a row for details. Download full visitor list (PDF) exports all current-session registrations and bookings, including people without a booking. Refresh after admission; sign out when finished. The Admission Desk also requires staff login. This is a simple local classroom password, not production authentication. Records are still held in memory; export before closing.
