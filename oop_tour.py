"""Traceability guide using the R1–R10 mapping in the supplied project README."""
REQUIREMENTS = [
    ("R1", "Classes and objects", "Visitor, Booking, Schedule, Activity, Ticket, Discount, Announcement, FAQ, ContactUs, Feedback and payment classes. Registering creates a Visitor object."),
    ("R2", "Constructors and class attributes", "Visitor.__init__ initializes visitor_id, name, email and phone; Visitor.visitor_count is shared across instances."),
    ("R3", "Encapsulation", "Booking.number_of_visitors, Ticket.price and Discount.discount_percentage use property getters and validated setters for internal attributes."),
    ("R4", "Abstraction", "Payment inherits ABC and declares initiate_payment() and confirm_payment() as abstract methods."),
    ("R5", "Inheritance", "Payment → OnlinePayment → QRPayment / OnlineBanking. The subclasses reuse their parent constructors through super()."),
    ("R6", "Polymorphism", "BookingSession calls initiate_payment() and confirm_payment() on the selected QRPayment or OnlineBanking object through the same interface."),
    ("R7", "Class and static methods", "Booking.create_walk_in_booking() is a class method; Ticket.validate_ticket_code() is a static method. Discount also supplies class and static methods."),
    ("R8", "Custom exceptions", "BookingError is the parent of InvalidVisitorCountError and InvalidDiscountError. The GUI catches errors and allows correction."),
    ("R9", "Interactive application", "main.py starts the GUI; gui.py connects booking and payment buttons to BookingSession. Paid bookings open the AdmissionPass interface."),
    ("R10", "Code structure", "Separate model, controller, GUI, admission service and launcher modules; tests check validation, booking, payment, QR and source mapping."),
]

# Source anchors identify exact implementation blocks, rather than copied examples.
ANCHORS = {
    'R1': [('visitor.py','Visitor'),('session.py','BookingSession.register'),('session.py','BookingSession.book'),('admission.py','AdmissionPass'),('staff.py','StaffService')],
    'R2': [('visitor.py','Visitor.__init__'),('visitor.py','Visitor.visitor_count'),('schedule.py','Schedule.__init__')],
    'R3': [('booking.py','Booking.number_of_visitors'),('ticket.py','Ticket.price'),('discount.py','Discount.discount_percentage')],
    'R4': [('payment.py','Payment.initiate_payment'),('payment.py','Payment.confirm_payment')],
    'R5': [('payment.py','OnlinePayment.__init__'),('payment.py','QRPayment.__init__'),('payment.py','OnlineBanking.__init__')],
    'R6': [('session.py','BookingSession.start_payment'),('session.py','BookingSession.finish_payment'),('payment.py','QRPayment.confirm_payment'),('payment.py','OnlineBanking.confirm_payment')],
    'R7': [('booking.py','Booking.create_walk_in_booking'),('ticket.py','Ticket.validate_ticket_code')],
    'R8': [('exceptions.py','BookingError'),('exceptions.py','InvalidVisitorCountError'),('gui.py','BookingGUI.guard')],
    'R9': [('gui.py','BookingGUI.booking'),('gui.py','BookingGUI.payment_result'),('gui.py','BookingGUI.show_admission'),('gui.py','BookingGUI.staff_page')],
    'R10': [('main.py','main'),('launcher.py','launch_gui'),('admission.py','AdmissionService.export'),('staff.py','StaffService.export_pdf')],
}
RELATED = {
    'R1': None,
    'R2': ['Visitor','Schedule','Booking','Ticket','AdmissionPass'],
    'R3': ['Booking','Ticket','Discount'],
    'R4': ['Payment','OnlinePayment'],
    'R5': ['Payment','OnlinePayment','QRPayment','OnlineBanking'],
    'R6': ['QRPayment','OnlineBanking','BookingSession'],
    'R7': ['Booking','Ticket','Discount'],
    'R8': ['BookingError','InvalidVisitorCountError','InvalidDiscountError','BookingGUI'],
    'R9': ['BookingGUI','BookingSession','Booking','AdmissionService','StaffService'],
    'R10': None,
}
DEFINITIONS = [
    'A class is a blueprint; an object is a particular instance created from it.',
    'A constructor initialises instance attributes. A class attribute belongs to the class and can be shared.',
    'Encapsulation controls access to internal state through methods and validated properties.',
    'Abstraction specifies required behaviour without prescribing the full implementation.',
    'Inheritance lets a subclass reuse and extend a parent class.',
    'Polymorphism lets different objects respond to the same method call in different ways.',
    'A class method receives cls; a static method receives neither self nor cls automatically.',
    'Exceptions report invalid operations; a handler can recover and let the visitor correct input.',
    'An interactive GUI connects controls and events to the application controller and model objects.',
    'Code organisation separates responsibilities into modules, making maintenance and testing easier.',
]


def source_files():
    from pathlib import Path
    return sorted(p for p in Path(__file__).resolve().parent.glob('*.py') if not p.name.startswith('test_'))


def class_inventory():
    import ast
    return [(p.name,n.name,n.lineno) for p in source_files() for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) if isinstance(n,ast.ClassDef)]


def source_sections(requirement):
    import ast
    files={p.name:p for p in source_files()}
    result=[]
    for filename,anchor in ANCHORS[requirement]:
        lines=files[filename].read_text(encoding='utf-8').splitlines()
        nodes=ast.parse('\n'.join(lines)).body
        for part in anchor.split('.'):
            matches=[n for n in nodes if getattr(n,'name',None)==part or (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==part for t in n.targets))]
            if not matches: break
            node=matches[0]
            nodes=getattr(node,'body',[])
        else:
            # For properties include the setter as well as the getter.
            if anchor.endswith(('.price','.number_of_visitors','.discount_percentage')):
                end=max(n.end_lineno for n in matches)
            else: end=node.end_lineno
            start=min([node.lineno]+[d.lineno for d in getattr(node,'decorator_list',[])])
            result.append((filename,anchor,start,end,'\n'.join(f'{i+1:4}  {lines[i]}' for i in range(start-1,end))))
    return result
