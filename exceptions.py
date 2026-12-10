"""Custom exceptions used by the Visitor Booking System."""

# [R8] Custom exception used in booking validation and error handling.
class BookingError(Exception):
    """Base exception for booking-related errors."""


# [R8] Custom exception used in booking validation and error handling.
class InvalidVisitorCountError(BookingError):
    """Raised when the visitor count is not a positive integer."""


# [R8] Custom exception used in booking validation and error handling.
class InvalidDiscountError(BookingError):
    """Raised when a discount percentage is outside the valid range."""
