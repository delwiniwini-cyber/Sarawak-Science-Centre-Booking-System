class FAQ:

    faq_list = []

    def __init__(self, faq_id, question, answer):
        self.faq_id = faq_id
        self.question = question 
        self.answer = answer

        FAQ.faq_list.append(self)

    def view_FAQ(self):
        print("\n--- Frequently Asked Question ---")
        print("FAQ ID:", self.faq_id)
        print("Question:", self.question)
        print("Answer:", self.answer)

    def search_FAQ(self, keyword):
        results = []

        for faq in FAQ.faq_list:
            if keyword.lower() in faq.question.lower():
                results.append(faq)

        return results
