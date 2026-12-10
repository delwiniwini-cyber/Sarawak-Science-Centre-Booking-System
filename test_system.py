"""Automated tests for all 13 options; run: python -m unittest -v test_system."""
import unittest
from unittest.mock import Mock, patch
from datetime import date, datetime
from booking import Booking
from visitor import Visitor
from ticket import Ticket
from discount import Discount
from payment import Payment, OnlinePayment, QRPayment, OnlineBanking
from exceptions import BookingError, InvalidVisitorCountError, InvalidDiscountError
from session import BookingSession
from gui import BookingGUI, PAGE_BANNERS, banner_image, activity_image
from oop_tour import REQUIREMENTS
import launcher
import inspect

# [R10] Automated tests cover the menu actions, validation and OOP contracts.
class BookingTests(unittest.TestCase):
    def setUp(self):
        self.s = BookingSession()

    def visitor(self):
        return self.s.register("Delwini Anak Example", "demo@example.com", "+60 12-3456789")

    def booking(self, count=2):
        return self.s.book(self.visitor(), self.s.schedules[0], count)

    def ticketed(self, category="Adult"):
        b = self.booking()
        self.s.add_ticket(b, "Sarawakians", category)
        return b

    def test_01_registration_valid(self):
        v = self.visitor()
        self.assertTrue(v.login("DEMO@example.com"))
        self.assertEqual(v.visitor_id,"V001")
        self.assertEqual(self.s.visitors,[v])

    def test_01_registration_invalid_and_retry(self):
        for name,email,phone in [
            ("12345","a@example.com","0123456789"),
            ("John123","a@example.com","0123456789"),
            (" ","a@example.com","0123456789"),
            ("Jane","test@","0123456789"),
            ("Jane","test@domain","0123456789"),
            ("Jane","a..b@example.com","0123456789"),
            ("Jane","a@example.com","abc1234"),
            ("Jane","a@example.com","123"),
            ("Jane","a@example.com"," "),
        ]:
            with self.subTest(name=name,email=email,phone=phone):
                with self.assertRaises(ValueError): self.s.register(name,email,phone)
        self.assertEqual(self.s.visitors,[])
        self.visitor()
        with self.assertRaises(ValueError): self.s.register("Jane","DEMO@example.com","0123456789")
        self.assertEqual(len(self.s.visitors),1)

    def test_02_schedules_capacity_and_future_dates(self):
        self.assertEqual(len(self.s.schedules),6)
        for schedule in self.s.schedules:
            self.assertGreater(datetime.strptime(schedule.visit_date,"%d-%m-%Y").date(),date.today())
            self.assertEqual(len(schedule.activities),10)
        b=self.booking()
        self.assertEqual(b.schedule.available_slots,28)
        self.s.cancel(b)
        self.assertEqual(b.schedule.available_slots,30)

    def test_03_activity_update_and_validation(self):
        a=self.s.update_activity("ACT001","Dinosaur Lab","Explore new fossils","Unavailable")
        self.assertFalse(a.check_activity_availability())
        self.assertEqual(a.activity_name,"Dinosaur Lab")
        self.assertIs(self.s.schedules[0].activities[0],a)
        with self.assertRaises(ValueError): self.s.update_activity("ACT999","","","Available")
        with self.assertRaises(ValueError): self.s.update_activity("ACT001","123","","Available")
        with self.assertRaises(ValueError): self.s.update_activity("ACT001","New","123","Available")
        with self.assertRaises(ValueError): self.s.update_activity("ACT001","","","Wrong")
        self.assertEqual(a.activity_name,"Dinosaur Lab")
        self.assertFalse(a.is_available)
        self.s.update_activity("ACT001","","","Available")
        self.assertTrue(a.is_available)

    def test_04_booking_invalid_count_and_capacity(self):
        v=self.visitor(); schedule=self.s.schedules[0]
        for count in ["abc","0","-1","2.5","",True,1.5]:
            with self.subTest(count=count):
                with self.assertRaises(InvalidVisitorCountError): self.s.book(v,schedule,count)
        with self.assertRaises(ValueError): self.s.book(v,schedule,31)
        with self.assertRaises(ValueError): self.s.book(Visitor("V999","Other","other@example.com","0123456789"),schedule,1)
        self.assertEqual(schedule.available_slots,30)
        self.assertEqual(self.s.bookings,[])
        b=self.s.book(v,schedule,"30")
        self.assertEqual(b.status,"Confirmed")
        self.assertEqual(schedule.available_slots,0)
        with self.assertRaises(ValueError): self.s.book(v,schedule,1)

    def test_05_generate_ticket_and_invalid_choices(self):
        b=self.booking()
        with self.assertRaises(ValueError): self.s.discount(b,"SARAWAKADULT10")
        with self.assertRaises(ValueError): self.s.start_payment(b,"QR Payment","")
        for residency,category in [("wrong","Adult"),("Sarawakians","wrong")]:
            with self.assertRaises(ValueError): self.s.add_ticket(b,residency,category)
        t=self.s.add_ticket(b,"Non-Sarawakians","Adult")
        self.assertTrue(t.validate_ticket())
        self.assertEqual(b.calculate_total(),40)
        with self.assertRaises(ValueError): self.s.add_ticket(b,"Sarawakians","Child")
        self.assertEqual(len(b.tickets),1)
        self.s.cancel(b)
        self.assertFalse(t.validate_ticket())
        with self.assertRaises(ValueError): self.s.start_payment(b,"QR Payment","")

    def test_06_discount_matching_and_invalid(self):
        b=self.ticketed()
        for bad in ("","SAVE10","NONSARAWAKADULT10","SARAWAKSTUDENT10"):
            with self.assertRaises(ValueError): self.s.discount(b,bad)
        self.assertEqual(b.calculate_final_total(),20)
        self.assertEqual(self.s.discount(b," sarawakadult10 "),18)
        self.assertEqual(self.s.discount(b,"SARAWAKADULT10"),18) # no stacking

    def test_07_qr_failed_retry_and_paid_lock(self):
        b=self.ticketed()
        self.s.discount(b,"SARAWAKADULT10")
        with self.assertRaises(ValueError): self.s.start_payment(b,"invalid","")
        p=self.s.start_payment(b,"QR Payment","")
        self.assertIsInstance(p,QRPayment)
        self.assertGreater(p.qr_code.width,0)
        self.assertEqual(p.amount,18)
        self.assertEqual(p.payment_status,"Processing")
        with self.assertRaises(ValueError): self.s.start_payment(b,"QR Payment","")
        with self.assertRaises(ValueError): self.s.discount(b,"SARAWAKADULT10")
        self.assertEqual(self.s.finish_payment(b,p,False),"Failed")
        self.assertEqual(b.status,"Confirmed")
        p2=self.s.start_payment(b,"QR Payment","")
        self.assertNotEqual(p.payment_id,p2.payment_id)
        self.assertEqual(self.s.finish_payment(b,p2,True),"Paid")
        self.assertEqual(b.status,"Paid")
        for action in (lambda:self.s.start_payment(b,"QR Payment",""),lambda:self.s.discount(b,"SARAWAKADULT10"),lambda:self.s.cancel(b)):
            with self.assertRaises(ValueError): action()

    def test_07_online_banking_and_invalid_bank(self):
        b=self.ticketed()
        with self.assertRaises(ValueError): self.s.start_payment(b,"Online Banking","Fake bank")
        p=self.s.start_payment(b,"Online Banking","Maybank")
        self.assertIsInstance(p,OnlineBanking)
        self.assertIsInstance(p,OnlinePayment)
        with self.assertRaises(ValueError): self.s.finish_payment(b,p,"yes")
        self.assertEqual(self.s.finish_payment(b,p,True),"Paid")

    def test_07_free_admission(self):
        b=self.ticketed("Child")
        self.assertEqual(b.calculate_final_total(),0)
        p=self.s.start_payment(b,"QR Payment","")
        self.assertEqual(p.payment_status,"Paid")
        self.assertEqual(b.status,"Paid")

    def test_08_announcement(self):
        a=self.s.announcement
        self.assertEqual(a.status,"Active")
        self.assertTrue(a.validate_announcement_id(a.announcement_id))
        with self.assertRaises(ValueError): a.title=" "
        self.assertEqual(a.title,"Welcome")

    def test_09_faq_search(self):
        self.assertEqual(len(self.s.faq.search_FAQ("")),4)
        self.assertEqual(len(self.s.faq.search_FAQ("BOOK")),2)
        self.assertEqual(self.s.faq.search_FAQ("no such keyword"),[])

    def test_10_contact_and_invalid(self):
        for email,message in [("bad","Hello"),("a@example.com"," "),("a@","Hello")]:
            with self.assertRaises(ValueError): self.s.contact(email,message)
        self.assertEqual(self.s.enquiries,[])
        item=self.s.contact("a@example.com","When can I visit?")
        self.assertEqual(item.contact_id,"E001")
        self.assertEqual(self.s.enquiries,[item])

    def test_11_feedback_and_invalid(self):
        for comments,rating in [("",5),("Good",0),("Good",6),("Good","x"),("Good",2.5)]:
            with self.assertRaises(ValueError): self.s.feedback(comments,rating)
        f=self.s.feedback("Enjoyed the visit",5)
        self.assertEqual(f.rating,5)
        self.assertEqual(self.s.feedback_items,[f])

    def test_12_visitor_booking_isolation_and_status(self):
        v=self.visitor()
        v2=self.s.register("Jane Doe","jane@example.com","0123456789")
        b=self.s.book(v,self.s.schedules[0],2)
        self.assertEqual(self.s.my_bookings(v),[b])
        self.assertEqual(self.s.my_bookings(v2),[])
        self.s.cancel(b)
        self.assertEqual(self.s.my_bookings(v)[0].status,"Cancelled")

    def test_13_exit_cancel_and_confirm(self):
        # Exercise actual exit handler without a physical display.
        app=BookingGUI.__new__(BookingGUI)
        app.root=Mock()
        with patch("gui.messagebox.askyesno",return_value=False): app.exit()
        app.root.destroy.assert_not_called()
        with patch("gui.messagebox.askyesno",return_value=True): app.exit()
        app.root.destroy.assert_called_once()

    def test_13_notebook_launch_nonblocking_and_duplicate_prevention(self):
        original=(launcher._process, launcher._ready, launcher._log)
        try:
            launcher._process=None
            children=[]
            def start(*args, **kwargs):
                child=Mock()
                child.poll.return_value=None
                launcher._ready.write_text('window initialised')
                children.append(child)
                return child
            with patch("launcher.subprocess.Popen",side_effect=start) as popen:
                first=launcher.launch_gui()
                self.assertIs(launcher.launch_gui(),first)
                popen.assert_called_once()
                first.poll.return_value=0
                self.assertIsNot(launcher.launch_gui(),first)
                self.assertEqual(popen.call_count,2)
        finally:
            launcher._process, launcher._ready, launcher._log=original

    def test_launcher_preserves_slow_startup_and_prevents_duplicate(self):
        original=(launcher._process, launcher._ready, launcher._log)
        try:
            launcher._process=None
            child=Mock()
            child.poll.return_value=None
            with patch("launcher.subprocess.Popen",return_value=child) as popen:
                self.assertIs(launcher.launch_gui(timeout=0),child)
                self.assertIs(launcher.launch_gui(timeout=0),child)
                child.terminate.assert_not_called()
                child.kill.assert_not_called()
                popen.assert_called_once()
                self.assertIn("starting",launcher.launch_status())
                launcher._ready.write_text("window initialised")
                self.assertIn("window is open",launcher.launch_status())
        finally:
            launcher._process, launcher._ready, launcher._log=original

    def test_launcher_reports_startup_failure(self):
        original=(launcher._process, launcher._ready, launcher._log)
        try:
            launcher._process=None
            child=Mock()
            child.poll.return_value=1
            def start(*args, **kwargs):
                kwargs['stdout'].write('ModuleNotFoundError: missing package\n')
                kwargs['stdout'].flush()
                return child
            with patch('launcher.subprocess.Popen',side_effect=start):
                with self.assertRaisesRegex(RuntimeError,'ModuleNotFoundError'):
                    launcher.launch_gui()
        finally:
            launcher._process, launcher._ready, launcher._log=original

    def test_oop_contracts(self):
        self.assertTrue(inspect.isabstract(Payment))
        self.assertTrue(issubclass(QRPayment,OnlinePayment))
        self.assertTrue(issubclass(OnlineBanking,Payment))
        self.assertTrue(issubclass(InvalidDiscountError,BookingError))
        self.assertTrue(issubclass(InvalidVisitorCountError,BookingError))
        v=self.visitor()
        b=Booking.create_walk_in_booking("W001",v,str(date.today()),self.s.schedules[0])
        self.assertEqual(b.number_of_visitors,1)
        self.assertTrue(Ticket.validate_ticket_code("SSCiEXT001"))
        with self.assertRaises(InvalidVisitorCountError): b.number_of_visitors=0
        with self.assertRaises(ValueError): Ticket("T","Sarawakians","Adult",float("nan"))
        with self.assertRaises(InvalidDiscountError): Discount("X","Adult","Sarawak","SARAWAKADULT10",110,"bad")
        self.assertEqual([item[0] for item in REQUIREMENTS],[f"R{i}" for i in range(1,11)])

    def test_artwork(self):
        for title in PAGE_BANNERS:
            self.assertEqual(banner_image(title).width,880)
        for a in self.s.activities:
            self.assertEqual(activity_image(a.activity_id).size,(480,300))

if __name__ == "__main__":
    unittest.main(verbosity=2)
