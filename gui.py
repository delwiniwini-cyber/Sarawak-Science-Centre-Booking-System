"""Tkinter prototype for the original Sarawak Science Centre Booking System.

Run this file beside the original Python classes: python gui.py
All transactions are simulated; session data is stored in memory.
"""
from pathlib import Path
import os
import random
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from admission import AdmissionService
from staff import StaffService
from PIL import Image, ImageTk, ImageDraw, ImageOps
from session import BookingSession, PRICES
from discount import discounts
from payment import QRPayment, OnlineBanking
from exceptions import BookingError

BASE = Path(__file__).resolve().parent
NAVY, TEAL, INK, MUTED, BG, WHITE = "#12364c", "#087e8b", "#163448", "#526b7c", "#eef5f8", "#ffffff"


def science_art(width=880, height=220):
    """Original space/science illustration, embedded so no download is needed."""
    im = Image.new("RGB", (width, height), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(height):
        a = y / height
        d.line((0, y, width, y), fill=(int(12+7*a), int(36+33*a), int(65+42*a)))
    rng = random.Random(31)
    for _ in range(95):
        x,y = rng.randrange(width),rng.randrange(height)
        r = rng.choice([1,1,2])
        d.ellipse((x-r,y-r,x+r,y+r), fill=rng.choice(["#c8ecff","#6ebfcf","#e9f6ff"]))
    cx,cy = int(width*.74),int(height*.48)
    r = int(height*.32)
    d.ellipse((cx-r-4,cy-r-4,cx+r+4,cy+r+4), outline="#55c5d6",width=2)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill="#217baf")
    d.ellipse((cx-r*.65,cy-r*.8,cx+r*.15,cy+r*.07),fill="#4bb5c6")
    d.ellipse((cx-r*.1,cy+r*.05,cx+r*.76,cy+r*.57),fill="#125582")
    d.arc((cx-r*1.6,cy-r*.5,cx+r*1.6,cy+r*.5),0,360,fill="#b2eae9",width=4)
    ax,ay = int(width*.23), int(height*.51)
    for angle in (0,60,120):
        layer=Image.new("RGBA",(160,160))
        ld=ImageDraw.Draw(layer)
        ld.ellipse((9,55,151,105), outline="#68d8e1", width=3)
        layer=layer.rotate(angle,resample=Image.Resampling.BICUBIC)
        im.paste(layer,(ax-80,ay-80),layer)
    d=ImageDraw.Draw(im)
    d.ellipse((ax-11,ay-11,ax+11,ay+11),fill="#f4ca6d")
    return im


# Each page has its own replaceable picture. Put JPG, JPEG or PNG files in
# the "images" folder next to gui.py. Missing/unreadable files use built-in art.
PAGE_BANNERS = {
    "Discover. Explore. Experience.": ("science_centre", "Discover science", "Explore • Learn • Experience"),
    "Visitor Registration": ("visitor", "Visitor registration", "Your science adventure starts here"),
    "Available Schedules": ("schedule", "Plan your visit", "Choose a date and time"),
    "Science Activities": ("activity", "Explore science", "Discover activities and experiments"),
    "Create Booking": ("booking", "Reserve your visit", "Prepare for your next adventure"),
    "Generate Ticket": ("ticket", "Your admission ticket", "Get ready to explore"),
    "Apply Discount": ("discount", "Enjoy your savings", "Check eligible discounts"),
    "Make Payment": ("payment", "Demo payment", "Choose a payment method"),
    "Payment Confirmation": ("payment_confirmation", "Demo payment confirmation", "Review your transaction"),
    "Announcements": ("announcement", "What's new?", "Stay up to date"),
    "Frequently Asked Questions": ("faq", "Need some answers?", "Find useful visitor information"),
    "Contact Us": ("contact", "Get in touch", "We're here to help"),
    "Visitor Feedback": ("feedback", "Share your experience", "Tell us what you think"),
    "My Bookings": ("my_bookings", "Your visit details", "Review tickets and bookings"),
}


def page_art(key, heading, description, width=880, height=170):
    """Distinct, self-contained science-themed illustrations for all pages."""
    from PIL import ImageFont
    palettes = {
        "visitor": ("#63d9db", "#153b60"), "schedule": ("#a6cceb", "#28466e"),
        "activity": ("#7de4ad", "#115c60"), "booking": ("#f6ca7b", "#30466d"),
        "ticket": ("#ffe29c", "#344b71"), "discount": ("#b5e999", "#225a60"),
        "payment": ("#82d7ed", "#204b71"), "payment_confirmation": ("#82e3ca", "#20576b"), "announcement": ("#ffd08b", "#563f69"),
        "faq": ("#b8b5fd", "#394971"), "contact": ("#79dce4", "#1c5268"),
        "feedback": ("#ffc3ae", "#604265"), "my_bookings": ("#87e5c9", "#20576b"),
    }
    accent, end = palettes[key]
    im = Image.new("RGB", (width, height))
    d = ImageDraw.Draw(im)
    start = (14, 40, 63)
    stop = tuple(int(end[i:i+2], 16) for i in (1, 3, 5))
    for x in range(width):
        a = x / max(1, width - 1)
        d.line((x, 0, x, height), fill=tuple(round(s*(1-a)+t*a) for s,t in zip(start,stop)))
    rng = random.Random(key)
    for _ in range(45):
        x, y = rng.randrange(width), rng.randrange(height)
        r = rng.choice((1, 1, 2))
        d.ellipse((x-r,y-r,x+r,y+r), fill="#456b7f")
    # A consistent right-hand illustration, with a different icon for each page.
    x, y = width - 175, height // 2
    d.ellipse((x-76,y-76,x+76,y+76), outline="#587f91", width=2)
    d.ellipse((x-62,y-62,x+62,y+62), fill="#14394d", outline=accent, width=2)
    def line(points, color=accent, w=5):
        d.line([(x+a,y+b) for a,b in points], fill=color, width=w, joint="curve")
    def rect(a,b,c,e, radius=7, fill=None):
        d.rounded_rectangle((x+a,y+b,x+c,y+e), radius=radius, outline=accent, width=4, fill=fill)
    def circle(a,b,r, fill=None):
        d.ellipse((x+a-r,y+b-r,x+a+r,y+b+r), outline=accent, width=4, fill=fill)
    def star(a,b,r):
        import math
        pts=[(x+a+math.cos(-math.pi/2+i*math.pi/5)*(r if i%2==0 else r*.44),
              y+b+math.sin(-math.pi/2+i*math.pi/5)*(r if i%2==0 else r*.44)) for i in range(10)]
        d.polygon(pts,fill=accent)
    if key == "visitor":
        circle(0,-21,15)
        d.arc((x-34,y-1,x+34,y+48),180,360,fill=accent,width=5)
        line([(-34,24),(-34,35),(34,35),(34,24)])
    elif key == "schedule":
        rect(-39,-33,39,35)
        line([(-39,-15),(39,-15)])
        for a in (-21,21): line([(a,-41),(a,-25)])
        for a in (-22,0,22):
            for b in (0,19): circle(a,b,3,accent)
    elif key == "activity":
        line([(-15,-42),(-15,-10),(-37,28),(-31,39),(31,39),(37,28),(15,-10),(15,-42)])
        line([(-23,-42),(23,-42)])
        line([(-28,14),(28,14)])
        for a,b,r in [(-13,26,4),(12,24,6),(25,-31,4)]: circle(a,b,r,accent)
    elif key == "booking":
        rect(-33,-36,33,39)
        rect(-15,-43,15,-28,4,"#14394d")
        line([(-17,4),(-4,17),(23,-12)])
        line([(-18,29),(19,29)],w=3)
    elif key == "ticket":
        rect(-44,-29,44,29,8)
        for b in (-20,-9,2,13,24): line([(17,b),(17,b+4)],w=3)
        star(-13,0,17)
    elif key == "discount":
        line([(-41,-5),(-5,-41),(35,-41),(41,-35),(41,5),(5,41),(-41,-5)])
        circle(23,-23,5)
        circle(-12,-8,7); circle(13,17,7)
        line([(-16,22),(16,-14)])
    elif key == "payment":
        rect(-43,-29,43,29)
        line([(-43,-12),(43,-12)],w=8)
        line([(-31,12),(-3,12)],w=4); line([(10,12),(29,12)],w=4)
    elif key == "payment_confirmation":
        rect(-38,-34,38,35)
        line([(-20,1),(-6,16),(22,-15)],w=6)
    elif key == "announcement":
        line([(-38,-15),(-14,-15),(27,-35),(27,28),(-14,9),(-38,9),(-38,-15)])
        line([(-24,9),(-15,34),(-3,34),(-12,11)])
        line([(37,-22),(47,-29)]); line([(39,-3),(51,-3)]); line([(37,16),(47,22)])
    elif key == "faq":
        circle(0,0,38)
        d.arc((x-14,y-27,x+14,y+2),180,420,fill=accent,width=6)
        line([(10,-2),(0,8),(0,15)],w=5)
        circle(0,26,3,accent)
    elif key == "contact":
        rect(-42,-27,42,27)
        line([(-41,-24),(0,7),(41,-24)])
    elif key == "feedback":
        rect(-42,-34,42,20)
        line([(-15,20),(-15,38),(9,20)])
        for a in (-26,0,26): star(a,-6,11)
    elif key == "my_bookings":
        rect(-37,-36,25,27)
        rect(-25,-24,37,39,7,"#14394d")
        for b in (-10,5,20):
            line([(-13,b),(-8,b+5),(0,b-4)],w=3)
            line([(9,b),(24,b)],w=3)
    # Use fonts supplied by Windows or Pillow; fallback still displays text.
    def font(size, bold=False):
        candidates = ("segoeuib.ttf","DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf","DejaVuSans.ttf")
        for name in candidates:
            try: return ImageFont.truetype(name,size)
            except OSError: pass
        try: return ImageFont.load_default(size=size)
        except TypeError: return ImageFont.load_default()
    d.rectangle((32,42,37,111), fill=accent)
    d.text((55,43),heading,fill="#ffffff",font=font(31,True))
    d.text((56,88),description,fill="#bce3ed",font=font(19))
    return im


def banner_image(title):
    """Load a custom local banner or fall back to the matching built-in image."""
    key, heading, description = PAGE_BANNERS[title]
    size = (880,220 if key == "science_centre" else 170)
    for extension in (".jpg",".jpeg",".png"):
        path = BASE / "images" / (key + extension)
        if path.is_file():
            try:
                with Image.open(path) as original:
                    return ImageOps.fit(ImageOps.exif_transpose(original).convert("RGB"),size,
                                        Image.Resampling.LANCZOS)
            except (OSError, ValueError, Image.DecompressionBombError):
                continue
    if key == "science_centre":
        return science_art(*size)
    return page_art(key, heading, description, *size)


def activity_art(activity_id):
    """Illustrative placeholder for an activity; replace with a local photo."""
    colors = ["#28594d","#17688a","#65466e","#425775","#4b437b",
              "#365d69","#6b445b","#645639","#34634e","#315775"]
    try: idx = int(activity_id[-3:])-1
    except (ValueError, TypeError): idx = 0
    im = Image.new("RGB",(480,300),colors[idx%len(colors)])
    d = ImageDraw.Draw(im)
    accent = "#9ce6df"
    gold = "#ffda8c"
    rng = random.Random(activity_id)
    for _ in range(45):
        x,y=rng.randrange(480),rng.randrange(300)
        r=rng.choice((1,2,3))
        d.ellipse((x-r,y-r,x+r,y+r),fill="#7e9ca3")
    d.ellipse((132,42,348,258),outline="#a1c3cb",width=2)
    d.ellipse((150,60,330,240),fill="#173b4d")
    def line(points, fill=accent, width=7):
        d.line(points,fill=fill,width=width,joint="curve")
    def ellipse(box, fill=None, outline=accent, width=5):
        d.ellipse(box,fill=fill,outline=outline,width=width)
    if idx==0: # dinosaur silhouette
        d.polygon([(158,171),(188,150),(211,126),(238,126),(260,103),(294,93),
                   (318,108),(309,128),(271,134),(259,166),(276,193),(269,211),
                   (241,211),(232,180),(213,191),(207,213),(184,213),(190,181)],fill=accent)
        ellipse((293,108,302,117),fill="#173b4d",outline="#173b4d",width=1)
    elif idx==1:
        d.polygon([(240,80),(191,149),(187,176),(199,202),(221,217),(259,217),
                   (281,202),(293,176),(289,149)],fill="#62cde7")
        d.arc((202,155,253,202),70,170,fill="white",width=6)
    elif idx==2:
        line([(220,88),(220,136),(184,199),(195,215),(285,215),(296,199),(260,136),(260,88)])
        line([(210,88),(270,88)])
        d.polygon([(205,169),(275,169),(290,200),(280,207),(200,207),(190,200)],fill="#ab83ed")
        ellipse((247,108,263,124),fill=gold,outline=gold)
    elif idx==3:
        for x,y,r in [(216,135,37),(267,181,32)]:
            for a,b in [(0,-1),(1,0),(0,1),(-1,0)]:
                d.rectangle((x+a*r-10,y+b*r-10,x+a*r+10,y+b*r+10),fill=accent)
            ellipse((x-r,y-r,x+r,y+r),fill=accent,outline=accent)
            ellipse((x-13,y-13,x+13,y+13),fill="#173b4d",outline="#173b4d")
    elif idx==4:
        d.polygon([(175,150),(240,94),(240,206)],outline=accent,width=5)
        line([(153,129),(218,150)],"white",5)
        for k,col in enumerate(["#ff8a8a","#ffd788","#8cd9a4","#78bcff","#b49aff"]):
            line([(240,150),(323,115+k*19)],col,5)
    elif idx==5:
        d.polygon([(247,81),(193,160),(233,160),(218,220),(288,135),(248,135),(267,81)],fill=gold)
    elif idx==6:
        d.polygon([(240,83),(252,133),(304,113),(268,153),(304,190),(254,177),
                   (240,222),(225,177),(176,190),(212,153),(176,113),(228,133)],fill=gold)
        ellipse((229,141,251,163),fill="white",outline="white")
    elif idx==7:
        d.polygon([(240,90),(305,124),(305,189),(240,222),(175,189),(175,124)],outline=accent,width=6)
        line([(175,124),(240,158),(305,124)]);line([(240,158),(240,222)])
        line([(208,107),(272,141)],gold,4)
    elif idx==8:
        d.ellipse((193,95,286,192),fill="#70c79a")
        line([(200,209),(275,110)],"#d6f1c9",6)
        line([(226,175),(209,137)],"#d6f1c9",4)
        line([(243,151),(275,149)],"#d6f1c9",4)
    elif idx==9:
        d.rounded_rectangle((191,87,289,215),radius=10,fill="#277c8b",outline=accent,width=5)
        ellipse((216,112,264,160),outline=gold)
        line([(225,136),(255,136)],gold,3)
        line([(240,114),(240,158)],gold,3)
        line([(212,180),(268,180)],accent,4)
    else:
        ellipse((196,106,284,194),fill=accent)
    return im


def activity_image(activity_id, home=False):
    """Home-specific images override shared activity pictures, with safe fallbacks."""
    keys = (["home_"+activity_id, activity_id] if home else [activity_id])
    for key in keys:
        for extension in (".jpg",".jpeg",".png"):
            path=BASE/"images"/(key+extension)
            if path.is_file():
                try:
                    with Image.open(path) as original:
                        return ImageOps.fit(ImageOps.exif_transpose(original).convert("RGB"),
                                            (480,300),Image.Resampling.LANCZOS)
                except (OSError,ValueError,Image.DecompressionBombError):
                    continue
    return activity_art(activity_id)


def adjust_wrap(widget, width):
    # Avoid reconfiguring identical widths during repeated Windows resize events.
    if int(widget.cget("wraplength")) != width:
        widget.configure(wraplength=width)


class BookingGUI:
    """Tkinter presentation layer. The default application opened by main.py."""
    def __init__(self, root):
        self.root = root
        self.session = BookingSession()
        self.admission = AdmissionService()
        self.staff = StaffService(self.session, self.admission)
        self.history = []
        self.current_view = None
        self.current_title = None
        self.returning = False
        self.tour_selected = 0
        self.root.bind("<Destroy>", self.close_admission, add="+")
        self.active_booking = None
        self.photos = []
        self.root.title("Sarawak Science Centre | Visitor Booking System")
        self.root.geometry(f"{min(1150,self.root.winfo_screenwidth()-40)}x{min(760,self.root.winfo_screenheight()-100)}")
        self.root.minsize(780, 540)
        self.root.configure(bg=BG)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 10), padding=7)
        style.configure("TCombobox", padding=5)
        style.configure("Treeview", rowheight=30, font=("Segoe UI",10))
        style.configure("Treeview.Heading", font=("Segoe UI",10,"bold"))
        header = tk.Frame(root, bg=NAVY, padx=22, pady=15)
        header.pack(fill="x")
        tk.Label(header,text="SARAWAK SCIENCE CENTRE",bg=NAVY,fg=WHITE,font=("Segoe UI",20,"bold")).pack(anchor="w")
        tk.Label(header,text="VISITOR BOOKING SYSTEM  /  OOP LAB PROTOTYPE",bg=NAVY,fg="#abe4ed",font=("Segoe UI",9)).pack(anchor="w")
        shell=tk.Frame(root,bg=BG)
        shell.pack(fill="both",expand=True)
        sidebar_shell=tk.Frame(shell,bg="#183f54",width=220)
        sidebar_shell.pack(side="left",fill="y")
        sidebar_shell.pack_propagate(False)
        nav_canvas=tk.Canvas(sidebar_shell,bg="#183f54",highlightthickness=0)
        nav_bar=ttk.Scrollbar(sidebar_shell,orient="vertical",command=nav_canvas.yview)
        nav_bar.pack(side="right",fill="y")
        nav_canvas.pack(side="left",fill="both",expand=True)
        nav_canvas.configure(yscrollcommand=nav_bar.set)
        sidebar=tk.Frame(nav_canvas,bg="#183f54",padx=9,pady=6)
        nav_window=nav_canvas.create_window((0,0),window=sidebar,anchor="nw")
        sidebar.bind("<Configure>",lambda e:nav_canvas.configure(scrollregion=nav_canvas.bbox("all")))
        nav_canvas.bind("<Configure>",lambda e:nav_canvas.itemconfigure(nav_window,width=e.width))
        # [R9] Menu-driven GUI: all 13 numbered options are connected to callbacks.
        menu = [
            ("Home", self.home),
            ("01  Register Visitor", self.register),
            ("02  View Schedule", self.schedule),
            ("03  View Activities", self.activity_page),
            ("04  Create Booking", self.booking),
            ("05  Generate Ticket", self.ticket),
            ("06  Apply Discount", self.discount_page),
            ("07  Make Payment", self.payment),
            ("08  Announcements", self.announcement),
            ("09  FAQ", self.faq),
            ("10  Contact Us", self.contact),
            ("11  Submit Feedback", self.feedback),
            ("12  View My Bookings", self.my_bookings),
            ("OOP Tour", self.oop_tour),
            ("Staff / Visitor Records", self.staff_page),
            ("Admission Desk", self.admission_desk),
            ("13  Exit", self.exit),
        ]
        self.nav_buttons = {}
        # [R9] Build clickable menu buttons that execute their linked functions.
        for title, command in menu:
            button = tk.Button(sidebar, text=title, command=self.guard(command), anchor="w", relief="flat", borderwidth=0, highlightthickness=0,
                               bg="#183f54", fg=WHITE, activebackground=TEAL, activeforeground=WHITE,
                               font=("Segoe UI",10), padx=9, pady=2, cursor="hand2")
            button.pack(fill="x", pady=0)
            self.nav_buttons[title] = button
        pane=tk.Frame(shell,bg=BG)
        pane.pack(side="left",fill="both",expand=True)
        self.canvas=tk.Canvas(pane,bg=BG,highlightthickness=0)
        bar=ttk.Scrollbar(pane,orient="vertical",command=self.canvas.yview)
        bar.pack(side="right",fill="y")
        self.canvas.pack(side="left",fill="both",expand=True)
        self.canvas.configure(yscrollcommand=bar.set)
        self.body=tk.Frame(self.canvas,bg=BG,padx=25,pady=20)
        self.window=self.canvas.create_window((0,0),window=self.body,anchor="nw")
        self.body.bind("<Configure>",lambda e:self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",lambda e:self.canvas.itemconfigure(self.window,width=e.width))
        self.root.bind("<MouseWheel>", self.scroll_page)
        self.root.bind("<Button-4>", self.scroll_page)
        self.root.bind("<Button-5>", self.scroll_page)
        self.status=tk.StringVar(value="Demo mode • No real payments • Data resets on exit")
        tk.Label(root,textvariable=self.status,anchor="w",bg=NAVY,fg="#d8edf3",padx=15,pady=7).pack(fill="x",side="bottom")
        self.root.protocol("WM_DELETE_WINDOW",self.exit)
        self.home()

    def scroll_page(self, event):
        """Scroll the content area without hijacking text fields or comboboxes."""
        if isinstance(event.widget, (tk.Text, ttk.Combobox, ttk.Entry)):
            return
        direction = -1 if getattr(event, "num", 0) == 4 else 1 if getattr(event, "num", 0) == 5 else -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(direction * 3, "units")

    def close_admission(self,event):
        if event.widget is self.root:
            self.admission.close()

    def back(self):
        if not self.history:
            self.home()
            return
        callback=self.history.pop()
        self.returning=True
        try: callback()
        finally: self.returning=False

    def clear(self,title,subtitle="",callback=None):
        routes={"Discover. Explore. Experience.":self.home,"Visitor Registration":self.register,
                "Available Schedules":self.schedule,"Science Activities":self.activity_page,
                "Create Booking":self.booking,"Generate Ticket":self.ticket,"Apply Discount":self.discount_page,
                "Make Payment":self.payment,"Announcements":self.announcement,
                "Frequently Asked Questions":self.faq,"Contact Us":self.contact,
                "Visitor Feedback":self.feedback,"My Bookings":self.my_bookings,"OOP Tour":self.oop_tour,
                "Admission Desk":self.admission_desk,"Staff / Visitor Records":self.staff_page}
        if self.current_view and self.current_title!=title and not self.returning:
            self.history.append(self.current_view)
            self.history=self.history[-60:]
        self.current_view=callback or routes.get(title,self.home)
        self.current_title=title
        for widget in self.body.winfo_children(): widget.destroy()
        self.photos.clear()
        self.canvas.yview_moveto(0)
        active = {
            "Discover. Explore. Experience.":"Home", "Visitor Registration":"01",
            "Available Schedules":"02", "Science Activities":"03", "Create Booking":"04",
            "Generate Ticket":"05", "Apply Discount":"06", "Make Payment":"07",
            "Payment Confirmation":"07", "Announcements":"08", "Frequently Asked Questions":"09",
            "Contact Us":"10", "Visitor Feedback":"11", "My Bookings":"12", "OOP Tour":"OOP Tour", "Admission Desk":"Admission Desk", "Staff / Visitor Records":"Staff / Visitor Records", "Digital Admission Pass":"12",
        }.get(title, "")
        for name, button in self.nav_buttons.items():
            button.configure(bg=TEAL if active and name.startswith(active) else "#183f54")
        if title!="Discover. Explore. Experience.":
            nav=tk.Frame(self.body,bg=BG);nav.pack(fill="x",pady=(0,10))
            for label,fn in (("← Back",self.back),("Home",self.home)):
                tk.Button(nav,text=label,command=self.guard(fn),bg="#e0edf1",fg=INK,relief="flat",font=("Segoe UI",10,"bold"),padx=14,pady=7).pack(side="left",padx=(0,8))
        heading=tk.Label(self.body,text=title,bg=BG,fg=INK,font=("Segoe UI",23,"bold"),anchor="w",justify="left")
        heading.pack(fill="x")
        heading.bind("<Configure>",lambda e:adjust_wrap(heading,max(200,e.width-8)))
        if subtitle: self.label(self.body,subtitle,True)
        if title in PAGE_BANNERS and title not in ("Discover. Explore. Experience.", "Payment Confirmation"):
            self.page_banner(self.body,title)

    def card(self,parent=None):
        frame=tk.Frame(parent or self.body,bg=WHITE,padx=17,pady=15,highlightbackground="#dbe7eb",highlightthickness=1)
        frame.pack(fill="x",pady=6)
        return frame

    def label(self,parent,text,small=False):
        label=tk.Label(parent,text=text,bg=parent["bg"],fg=MUTED if small else INK,
                 font=("Segoe UI",10 if small else 12,"normal" if small else "bold"),
                 wraplength=480,justify="left",anchor="w")
        label.pack(fill="x",pady=(3,3))
        label.bind("<Configure>",lambda e:adjust_wrap(label,max(120,e.width-8)))

    def entry(self,parent,label,default=""):
        self.label(parent,label,True)
        var=tk.StringVar(value=default)
        ttk.Entry(parent,textvariable=var).pack(fill="x",pady=(0,8))
        return var

    def combo(self,parent,label,values):
        self.label(parent,label,True)
        var=tk.StringVar(value=values[0] if values else "")
        ttk.Combobox(parent,textvariable=var,values=values,state="readonly").pack(fill="x",pady=(0,8))
        return var

    def button(self,parent,text,fn,secondary=False):
        tk.Button(parent,text=text,command=fn,bg="#e0edf1" if secondary else TEAL,
                  fg=INK if secondary else WHITE,activebackground="#a6d8dd",
                  relief="flat",font=("Segoe UI",10,"bold"),padx=16,pady=8,
                  cursor="hand2").pack(anchor="w",pady=5)

    def notify(self,text):
        self.status.set(text)
        messagebox.showinfo("Science Centre",text,parent=self.root)

    def guard(self,fn):
        def run():
            try: fn()
            # [R8] Catch invalid input, display an error and allow the user to retry.
            except (ValueError, BookingError, IndexError, KeyError, OSError) as err:
                self.status.set(f"Please check: {err}")
                messagebox.showwarning("Invalid input / action",str(err),parent=self.root)
        return run

    def image(self,parent,image,maxsize=(690,220)):
        image.thumbnail(maxsize,Image.Resampling.LANCZOS)
        photo=ImageTk.PhotoImage(image)
        self.photos.append(photo)
        tk.Label(parent,image=photo,bg=parent["bg"],borderwidth=0).pack(pady=6)

    def page_banner(self,parent,title):
        artwork=banner_image(title)
        frame=tk.Frame(parent,bg=parent["bg"])
        frame.pack(fill="x",pady=(4,10))
        label=tk.Label(frame,bg=parent["bg"],borderwidth=0)
        label.pack(fill="x")
        last_width=0
        def resize(event):
            nonlocal last_width
            width=min(880,event.width)
            if width < 20 or width == last_width:
                return
            last_width=width
            height=max(1,round(artwork.height*width/artwork.width))
            picture=artwork.resize((width,height),Image.Resampling.LANCZOS)
            label.banner_photo=ImageTk.PhotoImage(picture)
            label.configure(image=label.banner_photo)
        frame.bind("<Configure>",resize)

    def home(self):
        self.clear("Discover. Explore. Experience.","Plan your science centre visit using our interactive booking prototype.")
        c=self.card()
        self.page_banner(c,"Discover. Explore. Experience.")
        self.label(c,"Welcome to Sarawak Science Centre")
        self.label(c,"TechTitans • Educational prototype • Explore activities and reserve a demo visit.",True)
        self.button(c,"Book your visit",self.register)
        self.button(c,"Explore activities",self.activity_page,True)
        self.button(c,"OOP Tour — learn how the system works",self.oop_tour,True)
        gallery=self.card()
        self.label(gallery,"Featured Science Activities")
        self.label(gallery,"Explore some of the activities available in our booking prototype.",True)
        tiles=tk.Frame(gallery,bg=WHITE)
        tiles.pack(fill="x")
        featured_ids=("ACT001","ACT003","ACT009")
        featured=[a for key in featured_ids for a in self.session.activities if a.activity_id==key]
        for i,a in enumerate(featured):
            tiles.columnconfigure(i,weight=1,uniform="featured")
            tile=tk.Frame(tiles,bg="#eef5f8",padx=5,pady=7)
            tile.grid(row=0,column=i,sticky="nsew",padx=3,pady=4)
            self.image(tile,activity_image(a.activity_id,home=True),(142,89))
            tk.Label(tile,text=a.activity_name,bg="#eef5f8",fg=INK,
                     font=("Segoe UI",10,"bold"),wraplength=125,justify="center").pack(pady=4)
        self.button(gallery,"View all science activities",self.activity_page,True)
        stats=self.card()
        self.label(stats,f"{len(self.session.visitors)} registered visitors    |    {len(self.session.bookings)} bookings")
        self.label(stats,"Demo sequence: Register → Schedule → Booking → Ticket → Discount → Payment",True)

    def register(self):
        self.clear("Visitor Registration","Register first to create a booking. Use sample details for the demonstration.")
        c=self.card()
        name=self.entry(c,"Full name")
        email=self.entry(c,"Email address")
        phone=self.entry(c,"Phone number")
        def submit():
            v=self.session.register(name.get(),email.get(),phone.get())
            self.notify(f"Registration successful! Visitor ID: {v.visitor_id}")
            self.booking()
        self.button(c,"Register Visitor",self.guard(submit))
        self.button(c,"View existing bookings",self.my_bookings,True)

    def schedule(self):
        self.clear("Available Schedules","Sample dates for the next three days. Capacities update as bookings are confirmed or cancelled.")
        for s in self.session.schedules:
            c=self.card()
            self.label(c,f"{s.schedule_id}  |  {s.visit_date}  |  {s.time_slot}")
            self.label(c,f"{s.available_slots} slots available",True)
        self.button(self.body,"Create Booking",self.booking)

    def activity_page(self):
        self.clear("Science Activities","Browse or update the original Activity objects. Changes last for this session.")
        for a in self.session.activities:
            c=self.card()
            picture=tk.Frame(c,bg=WHITE)
            picture.pack(side="left",padx=(0,14))
            self.image(picture,activity_image(a.activity_id),(160,100))
            details=tk.Frame(c,bg=WHITE)
            details.pack(side="left",fill="both",expand=True)
            self.label(details,f"{a.activity_id} • {a.activity_name}")
            tk.Label(details,text=a.description,bg=WHITE,fg=MUTED,font=("Segoe UI",10),
                     wraplength=300,justify="left").pack(anchor="w",pady=3)
            available=a.check_activity_availability()
            tk.Label(details,text="Available" if available else "Unavailable",bg=WHITE,
                     fg="#087d59" if available else "#a33d37",font=("Segoe UI",10,"bold")).pack(anchor="w",pady=3)
        c=self.card()
        self.label(c,"Activity management (demo)")
        selected=self.combo(c,"Activity",[a.activity_id for a in self.session.activities])
        name=self.entry(c,"New name (leave blank to keep)")
        description=self.entry(c,"New description (leave blank to keep)")
        availability=self.combo(c,"Availability",["Available","Unavailable"])
        def load_activity(*_):
            a = next(a for a in self.session.activities if a.activity_id == selected.get())
            availability.set("Available" if a.is_available else "Unavailable")
            name.set("")
            description.set("")
        selected.trace_add("write", load_activity)
        load_activity()
        def update():
            self.session.update_activity(selected.get(), name.get(), description.get(), availability.get())
            self.notify("Activity updated.")
            self.activity_page()
        self.button(c,"Save Activity Update",self.guard(update))

    def booking(self):
        self.clear("Create Booking","Choose a registered visitor, a sample schedule and the number of visitors.")
        if not self.session.visitors:
            self.label(self.body,"Please register a visitor first.")
            self.button(self.body,"Register Visitor",self.register)
            return
        c=self.card()
        vs=self.session.visitors; ss=self.session.schedules
        vm={f"{v.visitor_id} – {v.name}":v for v in vs}
        sm={f"{s.schedule_id} – {s.visit_date} | {s.time_slot} ({s.available_slots} left)":s for s in ss}
        v=self.combo(c,"Visitor",list(vm))
        s=self.combo(c,"Schedule",list(sm))
        n=self.entry(c,"Number of visitors","1")
        def submit():
            # [R9] GUI booking action delegates to the application controller and model.
            self.active_booking=self.session.book(vm[v.get()],sm[s.get()],n.get())
            self.notify(f"Booking confirmed! {self.active_booking.booking_id}")
            self.ticket()
        self.button(c,"Confirm Booking",self.guard(submit))

    def booking_picker(self,parent,eligible):
        if not eligible:
            self.label(parent,"No eligible booking. Please create a booking and complete the preceding step.",True)
            return None, {}
        mapping={f"{b.booking_id} – {b.visitor.name} ({b.status})":b for b in eligible}
        var=self.combo(parent,"Choose booking",list(mapping))
        for key,b in mapping.items():
            if b is self.active_booking: var.set(key)
        return var,mapping

    def ticket(self):
        self.clear("Generate Ticket","Original ticket prices from main.py. One ticket category applies to the entire booking.")
        c=self.card()
        eligible=[b for b in self.session.bookings if b.status=="Confirmed" and not b.tickets]
        v, mapping=self.booking_picker(c,eligible)
        if v is None:
            self.button(c,"Create Booking",self.booking); self.button(c,"View My Bookings",self.my_bookings,True); return
        reg=self.combo(c,"Residency",list(PRICES))
        cat=self.combo(c,"Ticket category",list(PRICES["Sarawakians"]))
        total=tk.StringVar()
        def refresh(*_):
            b=mapping[v.get()]
            unit=PRICES[reg.get()][cat.get()]
            total.set(f"RM {unit:.2f} each × {b.number_of_visitors} = RM {unit*b.number_of_visitors:.2f}")
        for var in (v,reg,cat): var.trace_add("write",refresh)
        refresh()
        tk.Label(c,textvariable=total,bg=WHITE,fg=TEAL,font=("Segoe UI",15,"bold")).pack(anchor="w",pady=8)
        def submit():
            b=mapping[v.get()]
            t=self.session.add_ticket(b,reg.get(),cat.get())
            self.active_booking=b
            self.notify(f"Ticket generated: {t.ticket_code}\nTotal: RM{b.calculate_total():.2f}")
            self.discount_page()
        self.button(c,"Generate Ticket",self.guard(submit))

    def discount_page(self):
        self.clear("Apply Discount","Discount codes use the categories defined in your original discount.py.")
        c=self.card()
        v,m=self.booking_picker(c,[b for b in self.session.bookings if b.status=="Confirmed" and b.tickets])
        if v is None: self.button(c,"Generate Ticket",self.ticket); return
        hint=tk.StringVar()
        def refresh(*_):
            b=m[v.get()]; t=b.tickets[0]
            region="Sarawak" if t.residency=="Sarawakians" else "Non-Sarawak"
            codes=[d.discount_code for d in discounts if d.visitor_category==t.ticket_type and d.ticket_type==region]
            hint.set(f"Eligible code: {', '.join(codes)} | Current total: RM{b.calculate_final_total():.2f}")
        v.trace_add("write",refresh);refresh()
        tk.Label(c,textvariable=hint,bg=WHITE,fg=TEAL,wraplength=650,justify="left").pack(anchor="w",pady=8)
        code=self.entry(c,"Discount code")
        def apply():
            b=m[v.get()]; amount=self.session.discount(b,code.get());self.active_booking=b
            self.notify(f"Discount applied. New total: RM{amount:.2f}")
            refresh()
        def skip():
            self.active_booking=m[v.get()];self.payment()
        self.button(c,"Apply Discount",self.guard(apply))
        self.button(c,"Continue to Payment",skip,True)

    def payment(self):
        self.clear("Make Payment","SIMULATION ONLY — no real bank login, transfer or payment required.")
        c=self.card()
        v,m=self.booking_picker(c,[b for b in self.session.bookings if b.status=="Confirmed" and b.tickets])
        if v is None: self.button(c,"View My Bookings",self.my_bookings); return
        amount=tk.StringVar()
        def refresh(*_): amount.set(f"Total: RM{m[v.get()].calculate_final_total():.2f}")
        v.trace_add("write",refresh);refresh()
        tk.Label(c,textvariable=amount,bg=WHITE,fg=TEAL,font=("Segoe UI",20,"bold")).pack(anchor="w",pady=10)
        method=self.combo(c,"Payment method",["QR Payment","Online Banking"])
        bank=self.combo(c,"Bank (for online banking only)",list(OnlineBanking.SUPPORTED_BANKS.values()))
        def start():
            b=m[v.get()]; self.active_booking=b
            pending=next((p for p in self.session.payments if p.booking==b.booking_id and p.payment_status=="Processing"),None)
            p=pending or self.session.start_payment(b,method.get(),bank.get())
            self.payment_result(b,p)
        self.button(c,"Start / Resume Demo Payment",self.guard(start))

    def payment_result(self,b,p):
        self.clear("Payment Confirmation","Review your transaction and retrieve your admission pass.",lambda:self.payment_result(b,p))
        c=self.card()
        self.label(c,f"{p.payment_id} • Booking {b.booking_id}")
        self.label(c,f"Amount: RM{p.amount:.2f}    |    Status: {p.payment_status}")
        if p.payment_status=="Processing":
            if isinstance(p,QRPayment) and p.qr_code is not None:
                qr=p.qr_code.convert("RGB")
                self.image(c,qr,(230,230))
                self.label(c,"DEMO QR — not a valid bank payment QR",True)
            elif isinstance(p,OnlineBanking):
                self.label(c,f"Simulated bank: {p.bank_name}",True)
            def complete(success):
                self.session.finish_payment(b,p,success)
                self.payment_result(b,p)
            self.button(c,"Simulate Successful Payment",self.guard(lambda:complete(True)))
            self.button(c,"Simulate Failed Payment",self.guard(lambda:complete(False)),True)
        else:
            self.label(c,f"{'Payment recorded' if p.payment_status=='Paid' else 'Payment unsuccessful'} • {b.visitor.name}",True)
            if p.payment_status=="Paid":
                self.admission_panel(self.body,b)
            self.button(self.body,"View My Bookings",self.my_bookings)
            if p.payment_status=="Failed": self.button(c,"Retry Payment",self.payment,True)

    def admission_panel(self,parent,b):
        record=self.admission.issue(b)
        c=self.card(parent)
        self.label(c,"DIGITAL ADMISSION PASS")
        self.label(c,f"{record.booking_id}  |  {record.ticket_code}  |  {record.status}")
        self.label(c,f"{record.visitor}  •  {record.quantity} visitor(s)  •  {record.category}",True)
        self.label(c,f"{record.visit_date}  •  {record.slot}  •  RM {record.total:.2f}",True)
        try:
            link=self.admission.url(record)
            qr=self.admission.qr(record)
        except OSError:
            from payment import make_demo_qr
            link=None;qr=make_demo_qr(record.token)
        pass_layout=tk.Frame(c,bg=WHITE);pass_layout.pack(fill="x",pady=4)
        picture=tk.Frame(pass_layout,bg=WHITE);picture.grid(row=0,column=0,sticky="n",padx=(0,12))
        # Integer-scale QR modules preserve sharp edges for camera scanning.
        import qrcode
        crisp=qrcode.QRCode(box_size=4,border=4);crisp.add_data(link or record.token);crisp.make(fit=True)
        photo=ImageTk.PhotoImage(crisp.make_image(fill_color="black",back_color="white").convert("RGB"))
        self.photos.append(photo);tk.Label(picture,image=photo,bg=WHITE,borderwidth=0).pack()
        actions=tk.Frame(pass_layout,bg=WHITE);actions.grid(row=0,column=1,sticky="nsew");pass_layout.columnconfigure(1,weight=1)
        self.label(actions,"Scan with your phone on the same Wi-Fi. Keep this application running." if link else "LAN address unavailable. Use the pass code at the admission desk.",True)
        self.label(actions,"Pass code: "+record.token,True)
        def save(extension):
            path=filedialog.asksaveasfilename(parent=self.root,initialfile=f"SSCiEX_{record.booking_id}{extension}",defaultextension=extension,filetypes=[("PDF admission pass","*.pdf")] if extension==".pdf" else [("PNG QR image","*.png")])
            if path:
                self.admission.export(record,path)
                self.notify("Admission pass saved successfully.")
        self.button(actions,"Download pass (PDF)",self.guard(lambda:save(".pdf")))
        self.button(actions,"Download QR (PNG)",self.guard(lambda:save(".png")),True)
        if link:
            self.button(actions,"Copy mobile pass link",lambda:(self.root.clipboard_clear(),self.root.clipboard_append(link)),True)
        self.label(c,"Classroom booking only. No real payment or official admission.",True)
        def fit_pass(event):
            narrow=event.width<520
            target=(1,0) if narrow else (0,1)
            info=actions.grid_info()
            if (int(info["row"]),int(info["column"]))!=target:
                actions.grid_configure(row=target[0],column=target[1],columnspan=2 if narrow else 1,sticky="nsew")
                picture.grid_configure(columnspan=2 if narrow else 1,sticky="n",padx=0 if narrow else (0,12))
                pass_layout.columnconfigure(0,weight=1 if narrow else 0)
        pass_layout.bind("<Configure>",fit_pass)
        return record

    def show_admission(self,b):
        self.clear("Digital Admission Pass","Present this group ticket at the reception desk.",lambda:self.show_admission(b))
        self.admission_panel(self.body,b)
        self.button(self.body,"Return to My Bookings",self.my_bookings,True)

    def staff_page(self):
        self.clear("Staff / Visitor Records", "Reception access • Check visitor registrations, bookings, payments and admissions.")
        if not self.staff.signed_in:
            c=self.card(); self.label(c,"Staff sign in")
            self.label(c,"Enter the staff password to access the visitor register.",True)
            password=tk.StringVar(); show=tk.BooleanVar(value=False)
            entry=ttk.Entry(c,textvariable=password,show="*");entry.pack(fill="x",pady=(8,4))
            ttk.Checkbutton(c,text="Show password",variable=show,command=lambda:entry.configure(show="" if show.get() else "*")).pack(anchor="w")
            message=tk.StringVar()
            tk.Label(c,textvariable=message,bg=WHITE,fg="#a42c24",anchor="w").pack(fill="x")
            def sign_in():
                if self.staff.login(password.get()): self.staff_page()
                else:
                    message.set("Incorrect password. Please try again.");password.set("");entry.focus_set()
            self.button(c,"Sign in",sign_in);entry.bind("<Return>",lambda e:sign_in())
            return
        rows=self.staff.rows()
        c=self.card();self.label(c,"Visitor register")
        self.label(c,f"Registered visitors: {len(self.session.visitors)}  |  Bookings: {len(self.session.bookings)}  |  Admitted guests: {sum(r['admitted'] for r in rows)}",True)
        def export():
            self.staff.require_login()
            path=filedialog.asksaveasfilename(parent=self.root,title="Save visitor and booking register",defaultextension=".pdf",filetypes=[("PDF document","*.pdf")],initialfile="SSCiEX_Visitor_Register.pdf")
            if path:
                self.staff.export_pdf(path);self.notify("Visitor register saved successfully.")
        self.button(c,"Download full visitor list (PDF)",self.guard(export))
        self.label(c,"Exports all current-session records, regardless of search filters.",True)
        search=self.entry(c,"Search by visitor name, booking reference, email or phone")
        filter_var=self.combo(c,"Booking status",["All records","Paid","Confirmed","Cancelled","No booking"])
        tableframe=tk.Frame(c,bg=WHITE);tableframe.pack(fill="both",expand=True,pady=8)
        columns=("visitor","name","booking","date","guests","payment","admission")
        tree=ttk.Treeview(tableframe,columns=columns,show="headings",height=8,selectmode="browse")
        for col,title,width in zip(columns,("Visitor ID","Visitor name","Booking","Visit date","Guests","Payment","Admission"),(80,155,85,100,65,105,180)):
            tree.heading(col,text=title);tree.column(col,width=width,minwidth=55,stretch=False)
        sy=ttk.Scrollbar(tableframe,orient="vertical",command=tree.yview);sy.pack(side="right",fill="y")
        sx=ttk.Scrollbar(tableframe,orient="horizontal",command=tree.xview);sx.pack(side="bottom",fill="x")
        tree.configure(yscrollcommand=sy.set,xscrollcommand=sx.set);tree.pack(fill="both",expand=True)
        count=tk.StringVar();tk.Label(c,textvariable=count,bg=WHITE,fg=MUTED,anchor="w").pack(fill="x")
        detail=self.card();self.label(detail,"Selected visitor / booking details")
        detail_text=tk.StringVar(value="Select a row to view contact and booking information.")
        detail_label=tk.Label(detail,textvariable=detail_text,bg=WHITE,fg=INK,anchor="w",justify="left",wraplength=420)
        detail_label.pack(fill="x");detail_label.bind("<Configure>",lambda e:adjust_wrap(detail_label,max(120,e.width-8)))
        visible={}
        def render(*_):
            tree.delete(*tree.get_children());visible.clear()
            term=search.get().strip().casefold();status=filter_var.get()
            for r in rows:
                if status!="All records" and r['booking_status']!=status:continue
                if term and not any(term in str(r[k]).casefold() for k in ('name','booking','email','phone','visitor_id')):continue
                iid=tree.insert('', 'end',values=(r['visitor_id'],r['name'],r['booking'],r['date'],r['quantity'],r['payment'],r['admission']))
                visible[iid]=r
            count.set(f"Showing {len(visible)} of {len(rows)} records")
            detail_text.set("Select a row to view contact and booking information.")
        def select(*_):
            selection=tree.selection()
            if not selection or selection[0] not in visible:return
            r=visible[selection[0]]
            total='Not available' if r['total'] is None else f"RM {r['total']:.2f}"
            detail_text.set(f"{r['name']}  |  {r['visitor_id']}\nEmail: {r['email']}\nPhone: {r['phone']}\nBooking: {r['booking']}  |  {r['booking_status']}\nVisit: {r['date']}  |  {r['slot']}\nCategory: {r['category']}  |  Total: {total}\nPayment: {r['payment']}  |  Admission: {r['admission']}")
        search.trace_add('write',render);filter_var.trace_add('write',render);tree.bind('<<TreeviewSelect>>',select);render()
        actions=self.card();self.label(actions,"Reception actions")
        self.button(actions,"Refresh visitor records",self.staff_page,True)
        self.button(actions,"Open Admission Desk",self.admission_desk,True)
        self.button(actions,"Sign out",lambda:(self.staff.logout(),self.staff_page()),True)

    def admission_desk(self):
        if not self.staff.signed_in:
            self.staff_page();return
        self.clear("Admission Desk","Local reception workstation: check a paid group pass and record arrival on the booked date.")
        c=self.card();code=self.entry(c,"Pass code or scanned mobile link")
        out=self.card()
        def verify():
            self.staff.require_login()
            for child in out.winfo_children():child.destroy()
            record=self.admission.find(code.get())
            if record is None:
                self.label(out,"Admission pass not found.");return
            self.label(out,f"{record.booking_id} · {record.status}")
            self.label(out,f"{record.visitor} | {record.quantity} visitor(s) | {record.visit_date} | {record.slot}",True)
            if record.status=="Valid for today":
                def admit():
                    self.staff.require_login();self.admission.admit(record);verify()
                self.button(out,"Record group admission",self.guard(admit))
            elif record.used_at:
                self.label(out,"Admission already recorded: "+record.used_at,True)
        self.button(c,"Verify admission pass",self.guard(verify))
        self.button(c,"Return to Visitor Records",self.staff_page,True)

    def announcement(self):
        self.clear("Announcements")
        a=self.session.announcement
        c=self.card();self.label(c,a.title);self.label(c,a.message,True)
        self.label(c,f"{a.date} | {a.status}",True)

    def faq(self):
        self.clear("Frequently Asked Questions")
        c=self.card();query=self.entry(c,"Search question")
        results=tk.Frame(self.body,bg=BG);results.pack(fill="x")
        def render():
            for w in results.winfo_children(): w.destroy()
            items=self.session.faq.search_FAQ(query.get())
            if not items: self.label(results,"No matching FAQ found.")
            for f in items:
                card=self.card(results);self.label(card,f.question);self.label(card,f.answer,True)
        def search():
            if not query.get().strip():
                raise ValueError("Enter a keyword or select View All FAQs.")
            if len(query.get()) > 100:
                raise ValueError("Search keyword must be at most 100 characters.")
            render()
        def view_all():
            query.set("")
            render()
        self.button(c,"Search FAQ",self.guard(search))
        self.button(c,"View All FAQs",view_all,True)
        render()

    def contact(self):
        self.clear("Contact Us","Enquiries are stored locally for the current demo session, not sent externally.")
        c=self.card(); email=self.entry(c,"Email")
        self.label(c,"Enquiry",True);message=tk.Text(c,height=5,font=("Segoe UI",11));message.pack(fill="x")
        def submit():
            item=self.session.contact(email.get(),message.get("1.0","end"))
            self.notify(f"Enquiry recorded! Reference: {item.contact_id}");message.delete("1.0","end")
        self.button(c,"Submit Enquiry",self.guard(submit))

    def feedback(self):
        self.clear("Visitor Feedback","Tell us about your visit.")
        c=self.card(); rating=self.combo(c,"Rating (5 = excellent)",["5","4","3","2","1"])
        self.label(c,"Comments",True);comments=tk.Text(c,height=5,font=("Segoe UI",11));comments.pack(fill="x")
        def submit():
            item=self.session.feedback(comments.get("1.0","end"),rating.get())
            self.notify(f"Feedback recorded! Reference: {item.feedback_id}");comments.delete("1.0","end")
        self.button(c,"Submit Feedback",self.guard(submit))

    def my_bookings(self):
        self.clear("My Bookings","Review booking status, tickets and payment records.")
        if not self.session.visitors:
            self.label(self.body,"No registered visitors yet.");self.button(self.body,"Register",self.register);return
        c=self.card()
        m={f"{v.visitor_id} – {v.name}":v for v in self.session.visitors}
        visitor=self.combo(c,"Select visitor",list(m))
        results=tk.Frame(self.body,bg=BG);results.pack(fill="x")
        def render():
            for w in results.winfo_children(): w.destroy()
            bookings=self.session.my_bookings(m[visitor.get()])
            if not bookings: self.label(results,"No bookings found.")
            for b in bookings:
                c2=self.card(results)
                self.label(c2,f"{b.booking_id}  |  {b.status}")
                self.label(c2,f"{b.schedule.visit_date} • {b.schedule.time_slot} • {b.number_of_visitors} visitor(s)",True)
                self.label(c2,f"Total: RM{b.calculate_final_total():.2f}",True)
                for t in b.tickets:
                    self.label(c2,f"Ticket: {t.ticket_code} | {t.residency} | {t.ticket_type}",True)
                for p in self.session.payments:
                    if p.booking==b.booking_id: self.label(c2,f"Payment: {p.payment_id} | {p.payment_status} | RM{p.amount:.2f}",True)
                def next_step(b=b):
                    self.active_booking=b
                    if any(p.booking == b.booking_id and p.payment_status == "Processing" for p in self.session.payments):
                        self.payment()
                    elif b.tickets:
                        self.discount_page()
                    else:
                        self.ticket()
                if b.status=="Paid":
                    self.button(c2,"View / download admission pass",self.guard(lambda b=b:self.show_admission(b)))
                if b.status=="Confirmed":
                    self.button(c2,"Continue Booking",next_step)
                    def cancel(b=b):
                        if messagebox.askyesno("Cancel booking", f"Cancel {b.booking_id} and release its slots?", parent=self.root):
                            self.session.cancel(b)
                            self.notify("Booking cancelled. Schedule capacity restored.")
                            render()
                    self.button(c2,"Cancel Unpaid Booking",self.guard(cancel),True)
        visitor.trace_add("write",lambda *_:render());render()

    def oop_tour(self):
        """Developer studio: actual code, line numbers, class inventory and live objects."""
        from oop_tour import REQUIREMENTS, DEFINITIONS, RELATED, class_inventory, source_sections, source_files
        self.clear("OOP Tour", "Developer studio • Select a requirement to inspect the current source files and system objects.")
        c=self.card()
        inventory=class_inventory()
        self.label(c,f"{len(inventory)} application class declarations  |  {len(source_files())} Python modules  |  10 requirements")
        self.label(c,"Application classes counted from source; test classes excluded.",True)
        nav=tk.Frame(c,bg=WHITE);nav.pack(fill="x",pady=8)
        for i in range(10):
            nav.columnconfigure(i%5,weight=1,uniform="tour")
            tk.Button(nav,text=f"R{i+1}",bg=TEAL if i==self.tour_selected else "#e0edf1",fg=WHITE if i==self.tour_selected else INK,relief="flat",font=("Segoe UI",11,"bold"),pady=8,command=self.guard(lambda i=i:self.select_tour(i))).grid(row=i//5,column=i%5,sticky="ew",padx=3,pady=3)
        i=self.tour_selected;r,title,application=REQUIREMENTS[i]
        self.label(c,f"{r} — {title}")
        self.label(c,"What it means: "+DEFINITIONS[i],True)
        self.label(c,"Application in this system: "+application,True)
        names=RELATED[r] or [name for _,name,_ in inventory]
        self.label(c,f"{len(names)} mapped class declarations • See class list below",True)
        sections=source_sections(r)
        if sections:
            self.label(c,"Actual source code • Choose an implementation")
            keys=[f"{f} · {name} (lines {start}–{end})" for f,name,start,end,_ in sections]
            selection=self.combo(c,"Source location",keys)
            codeframe=tk.Frame(c,bg=NAVY);codeframe.pack(fill="both",pady=4)
            text=tk.Text(codeframe,height=14,wrap="none",bg="#102d40",fg="#e1f0f5",font=("Consolas",10),padx=12,pady=10,relief="flat",width=1)
            sy=ttk.Scrollbar(codeframe,orient="vertical",command=text.yview);sy.pack(side="right",fill="y")
            sx=ttk.Scrollbar(codeframe,orient="horizontal",command=text.xview);sx.pack(side="bottom",fill="x")
            text.configure(yscrollcommand=sy.set,xscrollcommand=sx.set);text.pack(fill="both",expand=True)
            def update(*_):
                text.configure(state="normal");text.delete("1.0","end");text.insert("1.0",sections[keys.index(selection.get())][4]);text.configure(state="disabled")
            selection.trace_add("write",update);update()
            self.button(c,"Copy selected source",lambda:(self.root.clipboard_clear(),self.root.clipboard_append(sections[keys.index(selection.get())][4])),True)
        self.label(c,"Related classes: "+", ".join(names),True)
        actions=[self.register,self.schedule,self.ticket,self.payment,self.payment,self.payment,self.discount_page,self.booking,self.my_bookings,self.admission_desk]
        self.button(c,"Open related system page",actions[i])
        pager=tk.Frame(c,bg=WHITE);pager.pack(fill="x",pady=5)
        for label,j in (("← Previous",i-1),("Next →",i+1)):
            tk.Button(pager,text=label,bg="#e0edf1",fg=INK,padx=15,pady=7,relief="flat",state="normal" if 0<=j<10 else "disabled",command=lambda j=j:self.select_tour(j)).pack(side="left",padx=(0,8))
        live=self.card();self.label(live,"Live object relationships")
        self.label(live,f"Visitors: {len(self.session.visitors)} | Schedules: {len(self.session.schedules)} | Activities: {len(self.session.activities)} | Bookings: {len(self.session.bookings)} | Tickets: {len(self.session.tickets)} | Payments: {len(self.session.payments)} | Admission passes: {len(self.admission.records)}",True)
        for booking in self.session.bookings:
            self.label(live,f"Booking({booking.booking_id}) → Visitor({booking.visitor.visitor_id}) → Schedule({booking.schedule.schedule_id})",True)
            self.label(live,f"{booking.status} | {booking.number_of_visitors} visitor(s) | RM {booking.calculate_final_total():.2f}",True)
            for ticket in booking.tickets:self.label(live,f"Ticket({ticket.ticket_id}) | {ticket.ticket_type}",True)
            for payment in self.session.payments:
                if payment.booking==booking.booking_id:self.label(live,f"{type(payment).__name__}({payment.payment_id}) | {payment.payment_status}",True)
        if not self.session.bookings:self.label(live,"Create a booking to see actual objects and their relationships here.",True)
        self.button(live,"Go to My Bookings",self.my_bookings,True)
        self.button(live,"View full class inventory",lambda:messagebox.showinfo("Class inventory","\n".join(f"{name} — {filename}:{line}" for filename,name,line in inventory),parent=self.root),True)

    def select_tour(self,index):
        if 0<=index<10:
            self.tour_selected=index
            self.oop_tour()

    # [R9] Menu option 13 closes the program through the GUI.
    def exit(self):
        if messagebox.askyesno("Exit","Close the prototype? Session data will be lost.",parent=self.root):
            self.root.destroy()


def run_gui():
    """Use the same direct startup path as the notebook and main.py."""
    from main import main
    main()

if __name__ == "__main__":
    run_gui()
