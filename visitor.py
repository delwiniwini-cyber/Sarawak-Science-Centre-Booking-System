from validation import validate_name, validate_email, validate_phone


# [R1] Class definition: Visitor.
class Visitor:
    """Represents a visitor who can make bookings."""

    # [R2] Class attribute shared by Visitor instances.
    visitor_count = 0

    # [R2] Constructor initialises the instance attributes.
    def __init__(self, visitor_id, name, email, phone):
        """Create a visitor and increase the visitor counter."""
        self.visitor_id = visitor_id
        self.name = validate_name(name)
        self.email = validate_email(email)
        self.phone = validate_phone(phone)
        Visitor.visitor_count += 1

    def register(self):
        """Confirm that the visitor has been registered."""
        return True

    def login(self, email):
        """Check whether the supplied email belongs to this visitor."""
        return self.email.lower() == email.lower()

    def view_bookings(self, bookings):
        """Return this visitor's bookings."""
        return [booking for booking in bookings if booking.visitor == self]

    def __str__(self):
        """Return a readable visitor summary."""
        return f"{self.visitor_id}: {self.name} ({self.email})"
