class Activity:
    """Represent a science centre activity."""
    def __init__(self, activity_id, activity_name, description, is_available=True):
        self.activity_id = activity_id
        self.activity_name = activity_name
        self.description = description
        self.is_available = is_available

    def view_activity(self):
        status = "Available" if self.is_available else "Unavailable"
        return (f"Activity ID: {self.activity_id}\nActivity Name: {self.activity_name}\n"
                f"Description: {self.description}\nStatus: {status}")

    def check_activity_availability(self):
        return self.is_available

    def update_activity(self, new_name, new_description):
        if new_name.strip():
            self.activity_name = new_name.strip()
        if new_description.strip():
            self.description = new_description.strip()

    def set_availability(self, is_available):
        self.is_available = is_available

    def __str__(self):
        return self.view_activity()


activities = [
    Activity('ACT001', 'Dinosaur Exploration', 'Explore dinosaurs, fossils and prehistoric life.', True),
    Activity('ACT002', 'Water Play', 'Discover water movement and fluid dynamics.', True),
    Activity('ACT003', 'Chemistry Experiments', 'Learn about chemical reactions and experiments.', True),
    Activity('ACT004', 'Forces and Mechanics', 'Explore motion, balance and friction.', True),
    Activity('ACT005', 'Light and Sound', 'Discover light, colours and sound vibrations.', True),
    Activity('ACT006', 'Electricity and Magnetism', 'Explore electrical circuits and magnetic forces.', True),
    Activity('ACT007', 'Science Shows', 'Watch live science demonstrations and experiments.', True),
    Activity('ACT008', 'Maker Space', 'Build, design and experiment with creative projects.', True),
    Activity('ACT009', 'Biodiversity Exploration', "Learn about Sarawak's biodiversity and environment.", True),
    Activity('ACT010', 'Science Explorer Passport', 'Complete self-guided gallery activities and collect stamps.', True),
]


def view_activities():
    """Display all available activities."""

    print("\n===== SARAWAK SCIENCE CENTRE ACTIVITIES =====")

    if not activities:
        print("No activities available.")
        return

    for activity in activities:

        status = "Available" if activity.is_available else "Unavailable"

        print("\nActivity ID:", activity.activity_id)
        print("Activity Name:", activity.activity_name)
        print("Description:", activity.description)
        print("Status:", status)
        print("----------------------------------------")


def check_activity_availability():
    """Check the availability of a specific activity."""

    activity_id = input("\nEnter Activity ID: ").strip().upper()

    for activity in activities:

        if activity.activity_id == activity_id:

            status = "Available" if activity.is_available else "Unavailable"

            print("\n===== ACTIVITY AVAILABILITY =====")
            print("Activity:", activity.activity_name)
            print("Status:", status)

            return

    print("\nActivity ID not found.")


def update_activity():
    """Update existing activity information."""

    activity_id = input("\nEnter Activity ID to update: ").strip().upper()

    for activity in activities:

        if activity.activity_id == activity_id:

            print("\n===== UPDATE ACTIVITY =====")
            print("Current Activity:", activity.activity_name)
            print("Current Description:", activity.description)

            print("\nLeave blank to keep the current information.")

            new_name = input("Enter New Activity Name: ")
            new_description = input("Enter New Description: ")

            activity.update_activity(new_name, new_description)

            print("\nActivity updated successfully!")

            print("\n===== UPDATED INFORMATION =====")
            print("Activity ID:", activity.activity_id)
            print("Activity Name:", activity.activity_name)
            print("Description:", activity.description)

            return

    print("\nActivity ID not found.")


def set_availability():
    """Change the availability status of an activity."""

    activity_id = input("\nEnter Activity ID: ").strip().upper()

    for activity in activities:

        if activity.activity_id == activity_id:

            print("\n===== SET ACTIVITY AVAILABILITY =====")
            print("Activity:", activity.activity_name)

            current_status = (
                "Available" if activity.is_available
                else "Unavailable"
            )

            print("Current Status:", current_status)

            print("\n1. Activate Activity")
            print("2. Deactivate Activity")

            choice = input("\nChoose an option: ").strip()

            if choice == "1":

                activity.set_availability(True)
                print("\nActivity activated successfully!")

            elif choice == "2":

                activity.set_availability(False)
                print("\nActivity deactivated successfully!")

            else:

                print("\nInvalid choice. No changes were made.")
                return

            new_status = (
                "Available" if activity.is_available
                else "Unavailable"
            )

            print("New Activity Status:", new_status)

            return

    print("\nActivity ID not found.")


def activity_menu():
    """Run the Activity Management System."""

    while True:

        print("\n========================================")
        print("       SARAWAK SCIENCE CENTRE")
        print("          ACTIVITY MANAGEMENT")
        print("========================================")

        print("1. View All Activities")
        print("2. Check Activity Availability")
        print("3. Update Activity")
        print("4. Set Activity Availability")
        print("5. Back to Main Menu")

        print("========================================")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":

            view_activities()

        elif choice == "2":

            check_activity_availability()

        elif choice == "3":

            update_activity()

        elif choice == "4":

            set_availability()

        elif choice == "5":

            print("\nReturning to main menu.")
            break

        else:

            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":
    activity_menu()
