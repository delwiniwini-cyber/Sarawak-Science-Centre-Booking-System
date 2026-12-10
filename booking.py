"""Booking class for creating, updating and calculating visitor bookings."""

from exceptions import InvalidVisitorCountError

# [R1] Class definition: Booking.
class Booking:
    """Represents a visitor's booking for a schedule."""

    # [R2] Constructor initialises the instance attributes.
    def __init__(self, booking_id, visitor, booking_date, booking_type, number_of_visitors, schedule):
        """Initialise booking details and validate visitor count."""
        self.booking_id = booking_id
        self.visitor = visitor
        self.booking_date = booking_date
        self.booking_type = booking_type
        self.__number_of_visitors = 1
        self.number_of_visitors = number_of_visitors
        self.schedule = schedule
        self.status = "Pending"
        self.tickets = []
        self.discount = None

    # [R3] Property getter exposes the private number_of_visitors attribute safely.
    @property
    def number_of_visitors(self):
        """Return the number of visitors in this booking."""
        return self.__number_of_visitors

    # [R3] Property setter validates number_of_visitors before updating private state.
    @number_of_visitors.setter
    def number_of_visitors(self, value):
        """Set a positive whole-number visitor count."""
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            # [R8] Reject invalid visitor count with a custom exception.
            raise InvalidVisitorCountError("Visitor count must be a positive whole number.")
        self.__number_of_visitors = value

    def create_booking(self):
        """Confirm a booking if enough schedule slots are available."""
        if self.status != "Pending":
            return False
        if not self.schedule.check_availability(self.number_of_visitors):
            return False
        if not self.schedule.update_availability(-self.number_of_visitors):
            return False
        self.status = "Confirmed"
        return True

    def cancel_booking(self):
        """Cancel a confirmed booking and return its schedule capacity."""
        if self.status != "Confirmed":
            return False
        self.schedule.update_availability(self.number_of_visitors)
        self.status = "Cancelled"
        for ticket in self.tickets:
            ticket.status = "Cancelled"
        return True

    def add_ticket(self, ticket):
        """Attach a ticket type to this booking."""
        self.tickets.append(ticket)

    def calculate_total(self):
        """Calculate ticket unit prices multiplied by visitor count."""
        return sum(ticket.price for ticket in self.tickets) * self.number_of_visitors

    def apply_discount(self, discount):
        """Attach a discount to this booking."""
        self.discount = discount

    def calculate_final_total(self):
        """Calculate the total after any attached discount."""
        total = self.calculate_total()
        return self.discount.calculate_discount(total) if self.discount else total

    def view_booking_details(self):
        """Return a summary of this booking."""
        border = "#" * 40
        return f"\n{border}\nBooking {self.booking_id} | {self.visitor.name} | {self.number_of_visitors} visitor(s) | {self.status}\n{border}"

    # [R7] Class method receives cls to operate on the class.
    @classmethod
    def create_walk_in_booking(cls, booking_id, visitor, booking_date, schedule):
        """Create a walk-in booking for one visitor."""
        return cls(booking_id, visitor, booking_date, "Walk-in", 1, schedule)
