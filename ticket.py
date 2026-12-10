#!/usr/bin/env python
# coding: utf-8

# In[1]:


"""Ticket management for Sarawak Science Centre"""


from math import isfinite


# [R1] Class definition: Ticket.
class Ticket:
    """Represent a visitor ticket."""

    # [R2] Constructor initialises the instance attributes.
    def __init__(self, ticket_id, residency, ticket_type, price):
        """Initialise ticket information."""
        self.ticket_id = ticket_id
        self.residency = residency
        self.ticket_type = ticket_type
        self.__price = 0.0
        self.price = price
        self.status = "Available"
        self.ticket_code = None

    # [R3] Property getter exposes the private price attribute safely.
    @property
    def price(self):
        """Get ticket price."""
        return self.__price

    # [R3] Property setter validates price before updating private state.
    @price.setter
    def price(self, value):
        """Set and validate ticket price."""
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not isfinite(value)
            or value < 0
        ):
            raise ValueError("Invalid ticket price.")

        self.__price = float(value)

    def generate_ticket(self):
        """Generate a ticket code."""
        self.ticket_code = f"SSCiEX{self.ticket_id}"
        self.status = "Generated"
        return self.ticket_code

    def display_ticket(self):
        """Display ticket information."""
        return (
            "\nSARAWAK SCIENCE CENTRE"
            f"\nTicket ID: {self.ticket_id}"
            f"\nResidency: {self.residency}"
            f"\nTicket Type: {self.ticket_type}"
            f"\nPrice: RM{self.price:.2f}"
            f"\nTicket Code: {self.ticket_code}"
            f"\nStatus: {self.status}"
        )

    def validate_ticket(self):
        """Validate generated ticket."""
        return (
            self.status == "Generated"
            and self.validate_ticket_code(self.ticket_code)
        )

    # [R7] Static method performs validation without self or cls.
    @staticmethod
    def validate_ticket_code(ticket_code):
        """Check ticket code format."""
        return (
            isinstance(ticket_code, str)
            and ticket_code.startswith("SSCiEX")
            and len(ticket_code) >= 9
        )


# TEST TICKET CLASS (di luar class Ticket)
if __name__ == "__main__":
    tickets = [
        # Sarawak Residents
        Ticket("001", "Sarawakians", "Adult", 10.00),
        Ticket("002", "Sarawakians", "Child", 0.00),
        Ticket("003", "Sarawakians", "Senior", 5.00),
        Ticket("004", "Sarawakians", "Student", 5.00),
        Ticket("005", "Sarawakians", "OKU", 0.00),
        # Non-Sarawak Residents
        Ticket("006", "Non-Sarawakians", "Adult", 20.00),
        Ticket("007", "Non-Sarawakians", "Child", 0.00),
        Ticket("008", "Non-Sarawakians", "Senior", 10.00),
        Ticket("009", "Non-Sarawakians", "Student", 5.00),
        Ticket("010", "Non-Sarawakians", "OKU", 0.00),
    ]

    for ticket in tickets:
        ticket.generate_ticket()
        print(ticket.display_ticket())
        print("Valid:", ticket.validate_ticket())
        print("----------------------------------")


# In[ ]:




