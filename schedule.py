"""Schedule class for managing visit dates, slots and activities."""


# [R1] Class definition: Schedule.
class Schedule:
    """Represents a visit date and its available visitor capacity."""

    # [R2] Constructor initialises the instance attributes.
    def __init__(self, schedule_id, visit_date, time_slot, available_slots):
        """Initialise schedule information."""
        self.schedule_id = schedule_id
        self.visit_date = visit_date
        self.time_slot = time_slot
        self.available_slots = available_slots
        self.activities = []

    def view_schedule(self):
        """Return a styled, readable schedule summary."""
        return (
            f"[{self.schedule_id}] Date: {self.visit_date}\n"
            f"       Time: {self.time_slot}\n"
            f"       Capacity: {self.available_slots} slots left"
        )

    def check_availability(self, number_of_visitors=1):
        """Check whether enough slots remain."""
        return number_of_visitors > 0 and self.available_slots >= number_of_visitors

    def update_availability(self, change):
        """Change the number of available slots without allowing a negative value."""
        new_total = self.available_slots + change
        if new_total < 0:
            return False
        self.available_slots = new_total
        return True

    def add_activity(self, activity):
        """Add an activity to this schedule."""
        self.activities.append(activity)
