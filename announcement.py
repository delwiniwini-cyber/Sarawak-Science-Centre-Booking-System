#!/usr/bin/env python
# coding: utf-8

# In[1]:


# [R1] Class definition: Announcement.
class Announcement:
    # [R2] Class attribute counts Announcement instances.
    announcement_count = 0

    # [R2] Constructor initialises the instance attributes.
    def __init__(self, announcement_id, title, message, date, status="Active"):
        self.announcement_id = announcement_id
        self.title = title
        self.message = message
        self.date = date
        self.status = status

        Announcement.announcement_count += 1

    # Getter and setter for title
    # [R3] Property getter controls access to the internal attribute.
    @property
    def title(self):
        return self._title

    # [R3] Property setter validates the value before assignment.
    @title.setter
    def title(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Title cannot be empty.")
        self._title = value

    # Getter and setter for message
    # [R3] Property getter controls access to the internal attribute.
    @property
    def message(self):
        return self._message

    # [R3] Property setter validates the value before assignment.
    @message.setter
    def message(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Message cannot be empty.")
        self._message = value

    # Display announcement
    def display_announcement(self):
        print("\n===== ANNOUNCEMENT =====")
        print("ID:", self.announcement_id)
        print("Title:", self.title)
        print("Message:", self.message)
        print("Date:", self.date)
        print("Status:", self.status)

    # Update announcement
    def update_announcement(self, title, message):
        self.title = title
        self.message = message
        print("Announcement updated successfully.")

    # Class method
    # [R7] Class method receives cls to operate on the class.
    @classmethod
    def get_announcement_count(cls):
        return cls.announcement_count

    # Static method
    # [R7] Static method performs validation without self or cls.
    @staticmethod
    def validate_announcement_id(announcement_id):
        return (
            isinstance(announcement_id, str)
            and announcement_id.startswith("ANN")
            and len(announcement_id) >= 6
        )


# Testing
if __name__ == "__main__":

    announcement1 = Announcement(
        "ANN001",
        "New Science Exhibition",
        "Visit our new science exhibition at Sarawak Science Centre!",
        "28-11-2026"
    )

    announcement2 = Announcement(
        "ANN002",
        "Operating Hours",
        "The centre is open from 9 AM to 5 PM.",
        "29-11-2026"
    )

    announcement1.display_announcement()
    announcement2.display_announcement()

    print("\nTotal Announcements:",
          Announcement.get_announcement_count())

    print("Valid ID:",
          Announcement.validate_announcement_id("ANN001"))


# In[ ]:




