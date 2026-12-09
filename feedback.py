from datetime import datetime

class Feedback:

    feedback_list = []

    def __init__(self, feedback_id, comments, rating):
        self.feedback_id = feedback_id
        self.comments = comments
        self.rating = rating 
        self.submission_date = datetime.now()

    def submit_feedback(self):
        if self.comments and 1 <= self.rating <= 5:
            Feedback.feedback_list.append(self)
            print("Feedback submitted successfully!")
            return True

        print("Invalid feedback or rating.")
        return False 

    def view_feedback(self):
        print("\n--- Feedback Details ---")

        for feedback in Feedback.feedback_list:
            print("Feedback ID:", feedback.feedback_id)
            print("Comments:", feedback.comments)
            print("Rating:", feedback.rating)
            print("Submission Date:", feedback.submission_date)
