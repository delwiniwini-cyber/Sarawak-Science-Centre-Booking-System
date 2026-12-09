"""Custom exceptions used by the Visitor Booking System."""

class BookingError(Exception):
    """Base exception for booking-related errors."""


class InvalidVisitorCountError(BookingError):
    """Raised when the visitor count is not a positive integer."""


class InvalidDiscountError(BookingError):
    """Raised when a discount percentage is outside the valid range."""
