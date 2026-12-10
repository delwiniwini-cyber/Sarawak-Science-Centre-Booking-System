"""Create independent in-memory demonstration data for each application session."""
from copy import deepcopy
from datetime import date, timedelta
from activity import activities
from schedule import Schedule
from announcement import Announcement
from faq import FAQ

def get_sample_data():
    activity_items = deepcopy(activities)
    schedules = []
    for index, capacity in enumerate((30,25,20,20,30,25)):
        visit_date = date.today() + timedelta(days=index//2 + 1)
        slot = ("10:00 AM - 12:00 PM", "02:00 PM - 04:00 PM")[index % 2]
        # [R1] Create Schedule objects for the available visit slots.
        schedule = Schedule(f"S{index+1:03}", visit_date.strftime("%d-%m-%Y"), slot, capacity)
        for item in activity_items:
            schedule.add_activity(item)
        schedules.append(schedule)
    # [R1] Create the announcement object.
    announcement = Announcement("ANN001", "Welcome", "Welcome to the Visitor Booking System. All visits and payments shown here are classroom demonstrations.", str(date.today()))
    FAQ.faq_list.clear()
    # [R1] Create a FAQ object.
    faq = FAQ("F001", "How do I book?", "Register, choose a schedule, generate a ticket and complete the demo payment.")
    FAQ("F002", "Can I use a discount?", "Enter the discount code matching your ticket category and residency.")
    FAQ("F003", "Is payment real?", "No. Both QR and online banking are simulations.")
    FAQ("F004", "Where can I view my booking?", "Open View My Bookings and choose your registered visitor.")
    return schedules, activity_items, announcement, faq
