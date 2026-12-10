"""Paid admission passes, local mobile verification and printable ticket exports."""
from datetime import date, datetime
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from secrets import token_urlsafe
from threading import Thread, RLock
from urllib.parse import urlsplit
import os
import socket
import ipaddress
from payment import make_demo_qr


def lan_address():
    """Return a non-loopback IPv4 address, or an explicit host override."""
    candidates = [os.environ.get('SSC_LAN_IP', '')]
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(('8.8.8.8', 80))  # route selection only; no data is sent
            candidates.append(sock.getsockname()[0])
    except OSError:
        pass
    try:
        candidates.extend(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError:
        pass
    for value in candidates:
        try:
            addr = ipaddress.IPv4Address(value)
            if not (addr.is_loopback or addr.is_unspecified or addr.is_link_local or addr.is_multicast):
                return str(addr)
        except ValueError:
            continue
    return None


# [R1] Class definition: AdmissionPass, one group pass per paid booking.
class AdmissionPass:
    # [R2] Store a snapshot of the actual paid booking, not a payment QR.
    def __init__(self, booking):
        if booking.status != 'Paid' or not booking.tickets:
            raise ValueError('Complete payment before issuing an admission pass.')
        self.token = token_urlsafe(24)
        self.booking_id = booking.booking_id
        self.ticket_code = booking.tickets[0].ticket_code
        self.visitor = booking.visitor.name
        self.visit_date = booking.schedule.visit_date
        self.slot = booking.schedule.time_slot
        self.quantity = booking.number_of_visitors
        self.category = booking.tickets[0].ticket_type
        self.total = booking.calculate_final_total()
        self.used_at = None

    @property
    def status(self):
        if self.used_at:
            return 'Admitted'
        day = datetime.strptime(self.visit_date, '%d-%m-%Y').date()
        if day < date.today():
            return 'Expired'
        if day > date.today():
            return 'Confirmed · upcoming visit'
        return 'Valid for today'


# [R10] Keep mobile HTTP and PDF exports separate from the Tkinter presentation.
class AdmissionService:
    def __init__(self):
        self.records = {}
        self.by_booking = {}
        self.lock = RLock()
        self.server = None
        self.address = None

    def issue(self, booking):
        with self.lock:
            if booking.status != 'Paid':
                raise ValueError('Complete payment before issuing an admission pass.')
            if booking.booking_id not in self.by_booking:
                record = AdmissionPass(booking)
                self.records[record.token] = record
                self.by_booking[booking.booking_id] = record
            return self.by_booking[booking.booking_id]

    def find(self, value):
        code = str(value).strip()
        if '://' in code:
            code = urlsplit(code).path.rstrip('/').rsplit('/', 1)[-1]
        with self.lock:
            return self.records.get(code)

    def admit(self, record):
        with self.lock:
            if record is None or self.records.get(record.token) is not record:
                raise ValueError('Admission pass not found.')
            if record.status != 'Valid for today':
                raise ValueError('Cannot admit: ' + record.status)
            record.used_at = datetime.now().strftime('%d-%m-%Y %H:%M')

    def start(self):
        if self.server is not None:
            return
        owner = self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass
            def do_GET(self):
                path = urlsplit(self.path).path
                record = owner.find(path[len('/pass/'):]) if path.startswith('/pass/') else None
                if record:
                    with owner.lock:
                        content = mobile_page(record)
                    status = 200
                else:
                    content = '<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><h1>Admission pass not found</h1><p>Check the QR and keep the booking application open.</p>'
                    status = 404
                body = content.encode('utf-8')
                self.send_response(status)
                self.send_header('Content-Type','text/html; charset=utf-8')
                self.send_header('Content-Length',str(len(body)))
                self.send_header('Cache-Control','no-store')
                self.send_header('Referrer-Policy','no-referrer')
                self.end_headers()
                self.wfile.write(body)
        self.server = ThreadingHTTPServer(('0.0.0.0', 0), Handler)
        self.address = lan_address()
        Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None

    def url(self, record):
        self.start()
        self.address = lan_address()
        if not self.address:
            return None
        return f'http://{self.address}:{self.server.server_port}/pass/{record.token}'

    def qr(self, record):
        try:
            payload = self.url(record) or record.token
        except OSError:
            payload = record.token
        return make_demo_qr(payload)

    def export(self, record, path):
        """Export a PNG QR or a landscape-independent A4 ticket PDF."""
        path = Path(path)
        qr = self.qr(record)
        if path.suffix.lower() == '.png':
            qr.save(path)
            return
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        from reportlab.lib.utils import ImageReader
        from reportlab.lib.utils import simpleSplit
        pdf = canvas.Canvas(str(path), pagesize=A4)
        w,h = A4
        pdf.setTitle('SSCiEX Admission Pass')
        pdf.setFillColor('#12364c'); pdf.rect(0,h-120,w,120,fill=1,stroke=0)
        pdf.setFillColor('#ffffff'); pdf.setFont('Helvetica-Bold',23); pdf.drawString(40,h-48,'SARAWAK SCIENCE CENTRE')
        pdf.setFont('Helvetica',12); pdf.drawString(40,h-72,'VISITOR SERVICES  /  DIGITAL ADMISSION PASS')
        pdf.setFillColor('#abe4ed'); pdf.setFont('Helvetica-Bold',18); pdf.drawString(40,h-100,record.booking_id+'  |  '+record.ticket_code)
        y=h-150
        fields=[('Booking status','Payment recorded'),('Admission status',record.status.replace('·','-')),('Visitor',record.visitor),('Visit date',record.visit_date),('Session',record.slot),('Admission',f'{record.quantity} visitor(s) - {record.category}'),('Total',f'RM {record.total:.2f}')]
        for key,value in fields:
            pdf.setFillColor('#526b7c');pdf.setFont('Helvetica',10);pdf.drawString(40,y,key.upper())
            pdf.setFillColor('#12364c');pdf.setFont('Helvetica-Bold',12)
            for line in simpleSplit(str(value),'Helvetica-Bold',12,w-80):
                y-=16;pdf.drawString(40,y,line)
            y-=22
        size=158
        pdf.drawImage(ImageReader(qr),(w-size)/2,y-size,width=size,height=size)
        y-=size+16
        pdf.setFont('Helvetica',10);pdf.setFillColor('#12364c');pdf.drawCentredString(w/2,y,'Scan to verify this group admission pass.')
        y-=17;pdf.setFont('Helvetica',9);pdf.drawCentredString(w/2,y,'Same Wi-Fi required. Keep the booking application open.')
        y-=15;pdf.drawCentredString(w/2,y,'Classroom booking only; not official admission or a real payment receipt.')
        pdf.showPage();pdf.save()


def mobile_page(record):
    rows = [('Booking',record.booking_id),('Ticket',record.ticket_code),('Visit date',record.visit_date),('Session',record.slot),('Admission',f'{record.quantity} visitor(s) · {record.category}'),('Total',f'RM {record.total:.2f}'),('Payment','Recorded')]
    details=''.join(f'<dt>{escape(k)}</dt><dd>{escape(str(v))}</dd>' for k,v in rows)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="5"><title>SSCiEX admission pass</title><style>*{{box-sizing:border-box}}body{{margin:0;background:#eef5f8;color:#12364c;font:16px/1.5 system-ui,sans-serif}}header{{background:#12364c;color:white;padding:22px}}header small{{color:#abe4ed}}main{{max-width:540px;margin:auto;padding:18px}}article{{background:white;border:1px solid #dbe7eb;border-radius:16px;padding:22px;overflow-wrap:anywhere}}h1{{font-size:25px;margin:0}}.status{{background:#dceff1;color:#075b64;border-radius:9px;padding:14px;font-weight:700}}dt{{font-size:12px;color:#526b7c;text-transform:uppercase}}dd{{margin:3px 0 12px;font-weight:600;border-bottom:1px solid #e5edf0;padding-bottom:10px}}a{{display:block;background:#087e8b;color:white;padding:12px;text-align:center;border-radius:8px;text-decoration:none;font-weight:700}}footer{{font-size:13px;color:#526b7c;margin-top:14px}}</style></head><body><header><small>SSCiEX · VISITOR SERVICES</small><h1>Sarawak Science Centre</h1></header><main><article><h2>Digital admission pass</h2><p class="status">{escape(record.status)}</p><dl>{details}</dl><a href="">Refresh pass</a><footer>Present this group pass at the reception desk. Status refreshes every five seconds.<br>Classroom booking only. Not an official admission ticket.</footer></article></main></body></html>'''
