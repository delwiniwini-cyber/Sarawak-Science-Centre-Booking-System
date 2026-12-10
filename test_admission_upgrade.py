"""Regression coverage for admission passes and the source-linked developer studio."""
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from urllib.request import build_opener, ProxyHandler
from urllib.error import HTTPError
from unittest.mock import patch
from session import BookingSession
from admission import AdmissionService
from oop_tour import REQUIREMENTS, source_sections, class_inventory, RELATED

class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.s=BookingSession();self.a=AdmissionService();self.addCleanup(self.a.close)
        visitor=self.s.register('Example Visitor','example@example.com','0123456789')
        self.b=self.s.book(visitor,self.s.schedules[0],2)
        self.s.add_ticket(self.b,'Sarawakians','Adult')
    def paid(self,method='QR Payment'):
        from payment import OnlineBanking
        p=self.s.start_payment(self.b,method,next(iter(OnlineBanking.SUPPORTED_BANKS.values())))
        self.s.finish_payment(self.b,p,True)
        return self.a.issue(self.b)
    def test_unpaid_failed_and_paid(self):
        with self.assertRaises(ValueError):self.a.issue(self.b)
        p=self.s.start_payment(self.b,'QR Payment','')
        with self.assertRaises(ValueError):self.a.issue(self.b)
        self.s.finish_payment(self.b,p,False)
        with self.assertRaises(ValueError):self.a.issue(self.b)
        record=self.paid();self.assertIs(record,self.a.issue(self.b));self.assertEqual(record.quantity,2)
        self.assertNotEqual(record.token,self.b.tickets[0].ticket_code)
    def test_online_banking_and_download(self):
        record=self.paid('Online Banking')
        with tempfile.TemporaryDirectory() as d:
            png=Path(d)/'pass.png';pdf=Path(d)/'pass.pdf'
            self.a.export(record,png);self.a.export(record,pdf)
            self.assertTrue(png.read_bytes().startswith(b'\x89PNG'));self.assertTrue(pdf.read_bytes().startswith(b'%PDF'))
    def test_free_admission(self):
        self.b.tickets[0].price=0
        p=self.s.start_payment(self.b,'QR Payment','')
        self.assertEqual(p.payment_status,'Paid');self.assertEqual(self.a.issue(self.b).total,0)
    def test_mobile_verification_and_duplicate(self):
        self.b.schedule.visit_date=date.today().strftime('%d-%m-%Y')
        record=self.paid();self.a.start();base=f'http://127.0.0.1:{self.a.server.server_port}/pass/'
        opener=build_opener(ProxyHandler({}))
        with opener.open(base+record.token,timeout=5) as result:
            self.assertIn('Valid for today',result.read().decode())
        self.assertIs(self.a.find(base+record.token),record)
        self.a.admit(record)
        with self.assertRaises(ValueError): self.a.admit(record)
        with opener.open(base+record.token,timeout=5) as result:
            self.assertIn('Admitted',result.read().decode())
        with self.assertRaises(HTTPError) as error:opener.open(base+'unknown',timeout=5)
        self.assertEqual(error.exception.code,404)
    def test_future_and_expired_rejected(self):
        record=self.paid();self.assertIn('upcoming',record.status)
        with self.assertRaises(ValueError):self.a.admit(record)
        record.visit_date=(date.today()-timedelta(days=1)).strftime('%d-%m-%Y')
        with self.assertRaises(ValueError):self.a.admit(record)
    def test_source_tour(self):
        inventory=class_inventory();names={name for _,name,_ in inventory}
        self.assertIn('AdmissionPass',names);self.assertNotIn('AdmissionTests',names)
        for r,_,_ in REQUIREMENTS:
            with self.subTest(r=r):
                self.assertTrue(source_sections(r));self.assertTrue(set(RELATED[r] or []).issubset(names))
                for filename,anchor,start,end,code in source_sections(r):
                    self.assertLessEqual(start,end);self.assertTrue(code.strip())
                    original=Path(filename).read_text().splitlines()
                    self.assertEqual(code,'\n'.join(f'{i+1:4}  {original[i]}' for i in range(start-1,end)))
if __name__=='__main__':unittest.main()
