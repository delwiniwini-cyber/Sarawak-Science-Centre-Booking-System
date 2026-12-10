"""
Discount Management System
Sarawak Science Centre Booking System
"""

from exceptions import InvalidDiscountError
from math import isfinite


# [R1] Class definition: Discount.
class Discount:
    """
    Represent discounts for different visitor categories.
    """

    # Class attribute
    # [R2] Class attribute counts Discount instances.
    _discount_count = 0

    # Constructor
    # [R2] Constructor initialises the instance attributes.
    def __init__(self, discount_id, visitor_category, ticket_type,
                 discount_code, discount_percentage, description):

        self.discount_id = discount_id
        self.visitor_category = visitor_category
        self.ticket_type = ticket_type
        self.discount_code = discount_code
        self.description = description

        # Property setter
        self.discount_percentage = discount_percentage

        Discount._discount_count += 1

    # Property getter
    # [R3] Property getter exposes the private discount_percentage attribute safely.
    @property
    def discount_percentage(self):
        return self.__discount_percentage

    # Property setter
    # [R3] Property setter validates discount_percentage before updating private state.
    @discount_percentage.setter
    def discount_percentage(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
            # [R8] Reject an invalid discount using a custom exception.
            raise InvalidDiscountError(
                "Discount percentage must be a number."
            )

        if value < 0 or value > 100:
            # [R8] Reject an invalid discount using a custom exception.
            raise InvalidDiscountError(
                "Discount must be between 0 and 100%."
            )

        self.__discount_percentage = value

    # Instance method: Calculate discount
    def calculate_discount(self, original_price):

        if isinstance(original_price, bool) or not isinstance(original_price, (int, float)) or not isfinite(original_price):
            raise ValueError("Price must be a number.")

        if original_price < 0:
            raise ValueError("Price cannot be negative.")

        discount_amount = (
            original_price * self.discount_percentage / 100
        )

        final_price = original_price - discount_amount

        return round(final_price, 2)

    # Instance method: Validate discount
    def validate_discount(self, entered_code):

        if not self.validate_discount_code(entered_code):
            return False

        return entered_code.strip().upper() == self.discount_code.upper()

    # Instance method: Display discount
    def display_discount(self):

        print("----------------------------------")
        print("       DISCOUNT INFORMATION")
        print("----------------------------------")
        print(f"Discount ID       : {self.discount_id}")
        print(f"Ticket Type       : {self.ticket_type}")
        print(f"Visitor Category  : {self.visitor_category}")
        print(f"Discount Code     : {self.discount_code}")
        print(f"Discount          : {self.discount_percentage}%")
        print(f"Description       : {self.description}")
        print("----------------------------------")

    # Class method: Count total discounts
    # [R7] Class method receives cls to operate on the class.
    @classmethod
    def get_discount_count(cls):

        return cls._discount_count

    # Static method: Validate discount code format
    # [R7] Static method performs validation without self or cls.
    @staticmethod
    def validate_discount_code(code):

        if not isinstance(code, str):
            return False

        code = code.strip().upper()

        valid_codes = [
            "SARAWAKADULT10",
            "SARAWAKCHILD10",
            "SARAWAKSTUDENT10",
            "SARAWAKOKU10",
            "SARAWAKSENIOR10",
            "NONSARAWAKADULT10",
            "NONSARAWAKCHILD10",
            "NONSARAWAKSTUDENT10",
            "NONSARAWAKOKU10",
            "NONSARAWAKSENIOR10"
        ]

        return code in valid_codes


# ==========================================
# CREATE DISCOUNT OBJECTS
# ==========================================

# [R1] Create predefined Discount objects.
discounts = [

    Discount(
        "D001", "Adult", "Sarawak",
        "SARAWAKADULT10", 10,
        "10% discount for Sarawak Adult visitors"
    ),

    Discount(
        "D002", "Child", "Sarawak",
        "SARAWAKCHILD10", 10,
        "10% discount for Sarawak Child visitors"
    ),

    Discount(
        "D003", "Student", "Sarawak",
        "SARAWAKSTUDENT10", 10,
        "10% discount for Sarawak Student visitors"
    ),

    Discount(
        "D004", "OKU", "Sarawak",
        "SARAWAKOKU10", 10,
        "10% discount for Sarawak OKU visitors"
    ),

    Discount(
        "D005", "Senior", "Sarawak",
        "SARAWAKSENIOR10", 10,
        "10% discount for Sarawak Senior visitors"
    ),

    Discount(
        "D006", "Adult", "Non-Sarawak",
        "NONSARAWAKADULT10", 10,
        "10% discount for Non-Sarawak Adult visitors"
    ),

    Discount(
        "D007", "Child", "Non-Sarawak",
        "NONSARAWAKCHILD10", 10,
        "10% discount for Non-Sarawak Child visitors"
    ),

    Discount(
        "D008", "Student", "Non-Sarawak",
        "NONSARAWAKSTUDENT10", 10,
        "10% discount for Non-Sarawak Student visitors"
    ),

    Discount(
        "D009", "OKU", "Non-Sarawak",
        "NONSARAWAKOKU10", 10,
        "10% discount for Non-Sarawak OKU visitors"
    ),

    Discount(
        "D010", "Senior", "Non-Sarawak",
        "NONSARAWAKSENIOR10", 10,
        "10% discount for Non-Sarawak Senior visitors"
    )

]

# ==========================================
# TEST DISCOUNT SYSTEM
# ==========================================

# ==========================================
# TEST DISCOUNT SYSTEM
# ==========================================

if __name__ == "__main__":

    print("\n===================================")
    print(" SARAWAK SCIENCE CENTRE")
    print("       DISCOUNT SYSTEM")
    print("===================================")

    # Test all discount categories
    for discount in discounts:

        discount.display_discount()

        original_price = 20.00

        final_price = discount.calculate_discount(original_price)

        print(f"Original Price : RM{original_price:.2f}")
        print(f"Discount       : {discount.discount_percentage}%")
        print(f"Final Price    : RM{final_price:.2f}")

    # Test class method
    print("\nTotal Discounts:",
          Discount.get_discount_count())

    # Test static method
    print("\nTest Discount Code:")

    print(
        "Valid code:",
        Discount.validate_discount_code("SARAWAKSTUDENT10")
    )

    print(
        "Invalid code:",
        Discount.validate_discount_code("INVALID123")
    )

    # Test instance method
    print("\nTest Individual Discount Validation:")

    print(
        "Student Code:",
        discounts[2].validate_discount("SARAWAKSTUDENT10")
    )

    print(
        "Wrong Code:",
        discounts[2].validate_discount("SARAWAKADULT10")
    )

    # Test custom exception
    print("\nTest Invalid Discount Percentage:")

    try:
        discounts[0].discount_percentage = 150

    except InvalidDiscountError as error:
        print("Error:", error)

    print("\nDiscount System Testing Completed.")