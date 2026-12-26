from src.owner.owner_assistant import answer_owner_question

questions = [
    "How many products are available?",
    "Which products have low stock?",
    "What is the total sales?",
    "Show all products",
    "দোকানে মোট পণ্য কয়টি?",
    "কোন পণ্যের স্টক কম?",
    "মোট বিক্রি কত?"
]

for question in questions:
    print("\nQuestion:", question)
    print("Answer:", answer_owner_question(question))
    print("-" * 50)