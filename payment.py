
"""Payment and admission fee module for the Science Centre Booking System."""

from abc import ABC, abstractmethod
import qrcode


# ==================================================
# ADMISSION FEE
# ==================================================

class AdmissionFee:
    """Calculate admission fees based on visitor category."""

    FEES = {
        "1": {
            "category": "Children",
            "Sarawakian": 0,
            "Non-Sarawakian": 0,
            "Foreigner": 20
        },
        "2": {
            "category": "Student",
            "Sarawakian": 5,
            "Non-Sarawakian": 5,
            "Foreigner": 25
        },
        "3": {
            "category": "Adult",
            "Sarawakian": 10,
            "Non-Sarawakian": 20,
            "Foreigner": 50
        },
        "4": {
            "category": "Senior Citizen",
            "Sarawakian": 5,
            "Non-Sarawakian": 10,
            "Foreigner": 25
        },
        "5": {
            "category": "OKU",
            "Sarawakian": 0,
            "Non-Sarawakian": 0,
            "Foreigner": 0
        }
    }

    def display_fees(self):
        """Display all admission fee categories."""

        print("\n========== ADMISSION FEES ==========")

        for key, details in self.FEES.items():
            print(f"\n{key}. {details['category']}")
            print(f"   Sarawakian: RM{details['Sarawakian']:.2f}")
            print(f"   Non-Sarawakian: RM{details['Non-Sarawakian']:.2f}")
            print(f"   Foreigner: RM{details['Foreigner']:.2f}")

    def calculate_fee(self, category, visitor_type):
        """Calculate the admission fee."""

        if category not in self.FEES:
            raise ValueError("Invalid visitor category.")

        if visitor_type not in ["Sarawakian", "Non-Sarawakian", "Foreigner"]:
            raise ValueError("Invalid visitor type.")

        return self.FEES[category][visitor_type]


# ==================================================
# PAYMENT (ABSTRACT PARENT CLASS)
# ==================================================

class Payment(ABC):
    """Abstract parent class for payment methods."""

    def __init__(self, payment_id, amount, booking):
        if amount < 0:
            raise ValueError("Payment amount cannot be negative.")

        self.payment_id = payment_id
        self.amount = amount
        self.booking = booking
        self.payment_status = "Pending"

    @abstractmethod
    def initiate_payment(self):
        """Start the payment process."""
        pass

    @abstractmethod
    def confirm_payment(self, successful):
        """Confirm whether payment is successful."""
        pass

    def refund_payment(self):
        """Refund a completed payment."""

        if self.payment_status == "Paid":
            self.payment_status = "Refunded"
            print("Payment has been refunded successfully.")

        else:
            print("Refund is not available for this payment.")

    def display_receipt(self):
        """Display payment receipt."""

        print("\n========== PAYMENT RECEIPT ==========")
        print(f"Payment ID: {self.payment_id}")
        print(f"Booking ID: {self.booking}")
        print(f"Amount: RM{self.amount:.2f}")
        print(f"Payment Status: {self.payment_status}")
        print("=====================================")


# ==================================================
# ONLINE PAYMENT (INTERMEDIATE CLASS)
# ==================================================

class OnlinePayment(Payment):
    """Parent class for online payment methods."""

    def __init__(self, payment_id, amount, booking, account_email):
        super().__init__(payment_id, amount, booking)
        self.account_email = account_email

    def display_payment_info(self):
        """Display online payment information."""

        print("\n========== PAYMENT INFORMATION ==========")
        print(f"Payment ID: {self.payment_id}")
        print(f"Account Email: {self.account_email}")
        print(f"Amount: RM{self.amount:.2f}")


# ==================================================
# QR PAYMENT
# ==================================================

class QRPayment(OnlinePayment):
    """Simulated DuitNow-style QR payment."""

    def __init__(self, payment_id, amount, booking, account_email):
        super().__init__(payment_id, amount, booking, account_email)
        self.qr_code = None

    def initiate_payment(self):
        """Generate a simulated QR code."""

        if self.amount == 0:
            self.payment_status = "Paid"
            print("\nNo payment is required. Admission is FREE.")
            return

        qr_information = (
            "SCIENCE CENTRE - DEMO PAYMENT\n"
            f"Payment ID: {self.payment_id}\n"
            f"Booking ID: {self.booking}\n"
            f"Amount: RM{self.amount:.2f}\n"
            "DEMO ONLY - NOT A REAL BANK PAYMENT"
        )

        self.qr_code = qrcode.make(qr_information)

        filename = f"QR_{self.payment_id}.png"
        self.qr_code.save(filename)

        self.payment_status = "Processing"

        print("\nQR code generated successfully!")
        print(f"QR image saved as: {filename}")
        print("This is a simulated DuitNow-style QR code.")
        print("It does not transfer real money.")

    def confirm_payment(self, successful):
        """Confirm simulated QR payment."""

        if self.payment_status != "Processing":
            print("Payment cannot be confirmed.")
            return

        if successful:
            self.payment_status = "Paid"
            print("\nQR payment successful!")

        else:
            self.payment_status = "Failed"
            print("\nQR payment failed.")


# ==================================================
# ONLINE BANKING (SIMULATED FPX)
# ==================================================

class OnlineBanking(OnlinePayment):
    """Simulated FPX online banking payment."""

    SUPPORTED_BANKS = {
        "1": "Maybank",
        "2": "CIMB Bank",
        "3": "Bank Islam",
        "4": "RHB Bank",
        "5": "Public Bank",
        "6": "Hong Leong Bank"
    }

    def __init__(
        self,
        payment_id,
        amount,
        booking,
        account_email,
        bank_name
    ):
        super().__init__(payment_id, amount, booking, account_email)
        self.bank_name = bank_name

    def initiate_payment(self):
        """Start simulated online banking payment."""

        if self.amount == 0:
            self.payment_status = "Paid"
            print("\nNo payment is required. Admission is FREE.")
            return

        self.payment_status = "Processing"

        print("\n========== ONLINE BANKING ==========")
        print(f"Selected Bank: {self.bank_name}")
        print(f"Payment Amount: RM{self.amount:.2f}")

        print("\nRedirecting to simulated bank payment page...")
        print("This is a demonstration only.")
        print("No real bank login or transaction will occur.")

    def confirm_payment(self, successful):
        """Confirm simulated online banking payment."""

        if self.payment_status != "Processing":
            print("Payment cannot be confirmed.")
            return

        if successful:
            self.payment_status = "Paid"
            print("\nOnline banking payment successful!")

        else:
            self.payment_status = "Failed"
            print("\nOnline banking payment failed.")


# ==================================================
# MAIN PROGRAM
# ==================================================

def main():
    """Run the admission fee and payment system."""

    admission = AdmissionFee()

    print("======================================")
    print("   SCIENCE CENTRE PAYMENT SYSTEM")
    print("======================================")

    # Display admission fees
    admission.display_fees()

    # Select visitor category
    while True:
        category = input("\nSelect visitor category (1-5): ")

        if category in AdmissionFee.FEES:
            break

        print("Invalid category. Please try again.")

    # Select visitor type
    print("\nVisitor Type:")
    print("1. Sarawakian")
    print("2. Non-Sarawakian")
    print("3. Foreigner")

    visitor_types = {
        "1": "Sarawakian",
        "2": "Non-Sarawakian",
        "3": "Foreigner"
    }

    while True:
        visitor_choice = input("Select visitor type (1-3): ")

        if visitor_choice in visitor_types:
            visitor_type = visitor_types[visitor_choice]
            break

        print("Invalid visitor type. Please try again.")

    # Calculate admission fee
    amount = admission.calculate_fee(category, visitor_type)

    print("\n========== BOOKING DETAILS ==========")
    print(f"Visitor Category: {AdmissionFee.FEES[category]['category']}")
    print(f"Visitor Type: {visitor_type}")
    print(f"Admission Fee: RM{amount:.2f}")

    # Free admission
    if amount == 0:
        print("\nYour admission is FREE.")

        payment = QRPayment(
            "P001",
            amount,
            "B001",
            "visitor@example.com"
        )

        payment.initiate_payment()
        payment.display_receipt()
        return

    # Visitor information
    email = input("\nEnter visitor email: ")
    booking_id = input("Enter booking ID: ")
    payment_id = input("Enter payment ID: ")

    # Select payment method
    print("\n========== PAYMENT METHODS ==========")
    print("1. QR Payment (Simulated DuitNow)")
    print("2. Online Banking (Simulated FPX)")

    while True:
        method = input("Select payment method (1-2): ")

        if method in ["1", "2"]:
            break

        print("Invalid payment method. Please try again.")

    # QR Payment
    if method == "1":

        payment = QRPayment(
            payment_id,
            amount,
            booking_id,
            email
        )

    # Online Banking
    else:

        print("\n========== AVAILABLE BANKS ==========")

        for key, bank in OnlineBanking.SUPPORTED_BANKS.items():
            print(f"{key}. {bank}")

        while True:
            bank_choice = input("\nSelect your bank (1-6): ")

            if bank_choice in OnlineBanking.SUPPORTED_BANKS:
                bank_name = OnlineBanking.SUPPORTED_BANKS[bank_choice]
                break

            print("Invalid bank selection. Please try again.")

        payment = OnlineBanking(
            payment_id,
            amount,
            booking_id,
            email,
            bank_name
        )

    # Start payment
    payment.initiate_payment()

    # Simulate payment confirmation
    if payment.payment_status == "Processing":

        print("\nSimulate payment result:")
        print("1. Successful")
        print("2. Failed")

        while True:
            result = input("Select payment result (1-2): ")

            if result in ["1", "2"]:
                break

            print("Invalid selection. Please try again.")

        payment.confirm_payment(result == "1")

    # Display receipt
    payment.display_receipt()


if __name__ == "__main__":
    main()

