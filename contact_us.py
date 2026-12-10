from datetime import datetime

class ContactUs:
    def __init__(self, contact_id, visitor_email, enquiry):
        self.contact_id = contact_id
        self.visitor_email = visitor_email
        self.enquiry = enquiry
        self.enquiry_date = datetime.now()

    def submit_enquiry(self):
        if self.visitor_email and self.enquiry:
            print("Enquiry submitted successfully!")
            return True 

        else:
            print("Please complete all information.")
            return False

    def view_contact_details(self):
        print("\n--- Contact Us Details ---")
        print("Contact ID:", self.contact_id)
        print("Visitor Email:", self.visitor_email)
        print("Enquiry:", self.enquiry)
        print("Enquiry Date:", self.enquiry_date)
