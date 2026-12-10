"""Optional live Tkinter smoke test: run on a desktop with a graphical display."""
import unittest
from unittest.mock import patch
import tkinter as tk
from tkinter import ttk
from gui import BookingGUI

def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)

# [R10] Desktop integration tests cover GUI navigation and booking workflow.
class DesktopTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"Graphical display unavailable: {error}")
        self.addCleanup(self.cleanup_root)
        self.app = BookingGUI(self.root)
        self.root.update_idletasks()

    def cleanup_root(self):
        try:
            if self.root.winfo_exists():
                self.root.destroy()
        except tk.TclError:
            pass

    def click(self, label):
        matches = [w for w in descendants(self.app.body) if isinstance(w, tk.Button) and w.cget("text")==label]
        self.assertTrue(matches, f"Missing button: {label}")
        matches[0].invoke()
        self.root.update_idletasks()

    def fill_entry(self, widget, value):
        widget.delete(0, "end")
        widget.insert(0, value)

    def test_all_navigation_and_exit(self):
        with patch("gui.messagebox.showwarning") as warning, patch("gui.messagebox.askyesno", return_value=True):
            for label, button in self.app.nav_buttons.items():
                if label != "13  Exit":
                    button.invoke()
                    self.root.update_idletasks()
            warning.assert_not_called()
            self.app.nav_buttons["13  Exit"].invoke()
            with self.assertRaises(tk.TclError):
                self.root.winfo_exists()

    def test_registration_booking_ticket_payment_gui(self):
        with patch("gui.messagebox.showwarning") as warning, patch("gui.messagebox.showinfo"):
            self.app.register()
            entries = [w for w in descendants(self.app.body) if isinstance(w, ttk.Entry)]
            for entry, value in zip(entries, ("12345", "visitor@example.com", "0123456789")):
                self.fill_entry(entry,value)
            self.click("Register Visitor")
            self.assertEqual(len(self.app.session.visitors),0)
            warning.assert_called_once()
            self.fill_entry(entries[0],"Jane Doe")
            self.click("Register Visitor")
            self.assertEqual(len(self.app.session.visitors),1)
            count=[w for w in descendants(self.app.body) if isinstance(w,ttk.Entry) and not isinstance(w,ttk.Combobox)][0]
            self.fill_entry(count,"0")
            self.click("Confirm Booking")
            self.assertEqual(len(self.app.session.bookings),0)
            self.fill_entry(count,"2")
            self.click("Confirm Booking")
            self.click("Generate Ticket")
            code=[w for w in descendants(self.app.body) if isinstance(w,ttk.Entry) and not isinstance(w,ttk.Combobox)][0]
            self.fill_entry(code,"SARAWAKADULT10")
            self.click("Apply Discount")
            self.click("Continue to Payment")
            self.click("Start / Resume Demo Payment")
            self.click("Simulate Successful Payment")
            self.assertEqual(self.app.session.bookings[0].status,"Paid")
            self.assertEqual(self.app.session.bookings[0].calculate_final_total(),18)
            self.click("View My Bookings")

if __name__ == "__main__":
    unittest.main(verbosity=2)
