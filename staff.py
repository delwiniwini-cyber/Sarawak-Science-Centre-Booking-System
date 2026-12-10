"""Local staff access and visitor register export for the classroom system."""
from datetime import datetime
from hmac import compare_digest
from xml.sax.saxutils import escape


class StaffService:
    """Read current BookingSession objects; never create duplicate booking records."""
    def __init__(self, session, admission):
        self.session = session
        self.admission = admission
        self._signed_in = False

    @property
    def signed_in(self):
        return self._signed_in

    def login(self, password):
        self._signed_in = compare_digest(str(password).strip().encode('utf-8'), b'1234')
        return self._signed_in

    def logout(self):
        self._signed_in = False

    def require_login(self):
        if not self.signed_in:
            raise ValueError('Please sign in to the staff area first.')

    def rows(self):
        """One row per booking, plus registered visitors without any booking."""
        self.require_login()
        rows = []
        for visitor in self.session.visitors:
            bookings = [b for b in self.session.bookings if b.visitor is visitor]
            identity = dict(visitor_id=visitor.visitor_id, name=visitor.name,
                            email=visitor.email, phone=visitor.phone)
            if not bookings:
                rows.append(dict(identity, booking='-', date='-', slot='-', quantity=0,
                                 category='-', total=None, booking_status='No booking',
                                 payment='Not applicable', admission='Not applicable', admitted=0))
            for b in bookings:
                payments = [p for p in self.session.payments if p.booking == b.booking_id]
                payment = 'Paid' if b.status == 'Paid' else (payments[-1].payment_status if payments else 'Not paid')
                with self.admission.lock:
                    record = self.admission.by_booking.get(b.booking_id)
                    admission = record.status if record else ('Pass not issued' if b.status == 'Paid' else 'Not eligible')
                    admitted = record.quantity if record and record.used_at else 0
                rows.append(dict(identity, booking=b.booking_id, date=b.schedule.visit_date,
                                 slot=b.schedule.time_slot, quantity=b.number_of_visitors,
                                 category=b.tickets[0].ticket_type if b.tickets else 'Not selected',
                                 total=b.calculate_final_total() if b.tickets else None,
                                 booking_status=b.status, payment=payment, admission=admission,
                                 admitted=admitted))
        return rows

    def export_pdf(self, path):
        """Generate the full current register, including visitors without bookings."""
        rows = self.rows()
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, LongTable, TableStyle
        doc = SimpleDocTemplate(str(path), pagesize=landscape(A4), leftMargin=26, rightMargin=26,
                                topMargin=67, bottomMargin=42, title='SSCiEX Visitor and Booking Register')
        navy, teal = colors.HexColor('#12364c'), colors.HexColor('#087e8b')
        normal = ParagraphStyle('Cell', fontName='Helvetica', fontSize=8, leading=11, textColor=navy, splitLongWords=True)
        heading = ParagraphStyle('Heading', parent=normal, fontName='Helvetica-Bold', textColor=colors.white)
        summary = ParagraphStyle('Summary', parent=normal, fontSize=10, leading=14)
        def cell(value, style=normal):
            return Paragraph(escape(str(value).replace('·', '-')).replace('\n','<br/>'), style)
        cols = ['Visitor / Contact', 'Booking', 'Visit / Session', 'Guests / Category', 'Amount', 'Booking status', 'Payment', 'Admission']
        data = [[cell(c, heading) for c in cols]]
        for r in rows:
            data.append([cell(r['visitor_id']+'\n'+r['name']+'\n'+r['email']+'\n'+r['phone']),
                         cell(r['booking']), cell(r['date']+'\n'+r['slot']),
                         cell(str(r['quantity'])+'\n'+r['category'] if r['booking']!='-' else '-'),
                         cell('-' if r['total'] is None else f"RM {r['total']:.2f}"),
                         cell(r['booking_status']), cell(r['payment']),
                         cell(r['admission']+(f"\n{r['admitted']} admitted" if r['admitted'] else ''))])
        if not rows:
            data.append([cell('No visitors registered in this session.')]+[cell('')]*7)
        table=LongTable(data,colWidths=[174,63,115,84,65,80,82,116],repeatRows=1, hAlign='LEFT')
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('VALIGN',(0,0),(-1,-1),'TOP'),
                                   ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#eef5f8')]),
                                   ('LINEBELOW',(0,0),(-1,0),2,teal),('BOTTOMPADDING',(0,0),(-1,-1),7),
                                   ('TOPPADDING',(0,0),(-1,-1),7),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6)]))
        active = [r for r in rows if r['booking']!='-' and r['booking_status']!='Cancelled']
        counts=f"Registered visitors: {len(self.session.visitors)}   |   Bookings: {len(self.session.bookings)}   |   Active booked guests: {sum(r['quantity'] for r in active)}   |   Admitted guests: {sum(r['admitted'] for r in rows)}"
        stamp=datetime.now().strftime('%d %b %Y, %H:%M')
        def page(canvas, doc):
            w,h=landscape(A4)
            canvas.setFillColor(navy); canvas.rect(0,h-55,w,55,fill=1,stroke=0)
            canvas.setFillColor(colors.white); canvas.setFont('Helvetica-Bold',17); canvas.drawString(26,h-25,'SARAWAK SCIENCE CENTRE')
            canvas.setFont('Helvetica',10); canvas.drawString(26,h-42,'STAFF SERVICES  /  VISITOR AND BOOKING REGISTER')
            canvas.setFillColor(navy); canvas.setFont('Helvetica',8); canvas.drawString(26,26,'Internal staff use | Current session | Generated '+stamp)
            canvas.drawRightString(w-26,26,f'Page {doc.page}')
        doc.build([cell(counts,summary),Spacer(1,8),table],onFirstPage=page,onLaterPages=page)
