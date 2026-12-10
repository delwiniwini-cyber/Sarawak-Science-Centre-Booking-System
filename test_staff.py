import tempfile
import unittest
from pathlib import Path
from datetime import date
from unittest.mock import patch
import tkinter as tk
from tkinter import ttk
from session import BookingSession
from admission import AdmissionService
from staff import StaffService
from gui import BookingGUI
from test_gui import descendants


def populate(s,a):
    v=s.register('Alicia Tan','alicia@example.com','0123456789')
    s.register('Marcus Lim','marcus@example.com','0198765432')
    b=s.book(v,s.schedules[0],2)
    s.add_ticket(b,'Sarawakians','Adult')
    p=s.start_payment(b,'QR Payment','');s.finish_payment(b,p,True)
    b.schedule.visit_date=date.today().strftime('%d-%m-%Y')
    a.admit(a.issue(b))
    b2=s.book(v,s.schedules[1],1)
    s.cancel(b2) if hasattr(s,'cancel') else b2.cancel_booking()


class StaffTests(unittest.TestCase):
    def test_password_and_export_access(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=StaffService(BookingSession(),AdmissionService());p=Path(tmp)/'register.pdf'
            self.assertFalse(s.login('1235'))
            with self.assertRaises(ValueError):s.export_pdf(p)
            self.assertFalse(p.exists());self.assertTrue(s.login(' 1234 '));s.export_pdf(p)
            self.assertTrue(p.read_bytes().startswith(b'%PDF'));s.logout()
            with self.assertRaises(ValueError):s.rows()
    def test_full_rows_and_pdf(self):
        session=BookingSession();admission=AdmissionService();populate(session,admission)
        staff=StaffService(session,admission);staff.login('1234');rows=staff.rows()
        self.assertEqual(len(rows),3);self.assertEqual(rows[0]['admission'],'Admitted');self.assertEqual(rows[0]['admitted'],2)
        self.assertEqual(rows[1]['booking_status'],'Cancelled');self.assertEqual(rows[2]['booking_status'],'No booking')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'register.pdf';staff.export_pdf(p);self.assertTrue(p.read_bytes().startswith(b'%PDF'))
    def test_staff_gui_workflow(self):
        try:root=tk.Tk()
        except tk.TclError as e:self.skipTest(str(e))
        try:
            app=BookingGUI(root);populate(app.session,app.admission);app.admission_desk();root.update_idletasks()
            self.assertEqual(app.current_title,'Staff / Visitor Records')
            def click(label):
                next(w for w in descendants(app.body) if isinstance(w,tk.Button) and w.cget('text')==label).invoke();root.update_idletasks()
            field=next(w for w in descendants(app.body) if isinstance(w,ttk.Entry));field.insert(0,'wrong');click('Sign in');self.assertFalse(app.staff.signed_in)
            field.insert(0,'1234');click('Sign in');self.assertTrue(app.staff.signed_in)
            tree=next(w for w in descendants(app.body) if isinstance(w,ttk.Treeview));self.assertEqual(len(tree.get_children()),3)
            field=next(w for w in descendants(app.body) if isinstance(w,ttk.Entry) and not isinstance(w,ttk.Combobox));field.insert(0,'Marcus');root.update_idletasks();self.assertEqual(len(tree.get_children()),1)
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)/'staff.pdf'
                with patch('gui.filedialog.asksaveasfilename',return_value=str(p)),patch('gui.messagebox.showinfo'):click('Download full visitor list (PDF)')
                self.assertTrue(p.exists())
            click('Open Admission Desk');self.assertEqual(app.current_title,'Admission Desk');click('Return to Visitor Records');click('Sign out');self.assertFalse(app.staff.signed_in)
            app.admission_desk();self.assertEqual(app.current_title,'Staff / Visitor Records')
        finally:root.destroy()
