
from src.rag.rag_chatbot import GroceryRAGChatbot


print("Initializing Grocery RAG Chatbot...")

chatbot = GroceryRAGChatbot()


queries = [
    "দোকানে কি চাল পাওয়া যায়?",
    "What are the delivery charges?",
    "Can I return damaged products?",
    "Does the store sell mobile phones?"
]


for query in queries:

    print("\n" + "=" * 65)
    print("USER:", query)

    try:

        result = chatbot.chat(query)

        print("\n--- CHATBOT ANSWER ---")
        print(result["answer"])

        print("\n--- SOURCES ---")

        if result["sources"]:

            for source in result["sources"]:
                print(
                    f"Source: {source['source']} | "
                    f"Section: {source['section']} | "
                    f"Chunk ID: {source['chunk_id']}"
                )

        else:
            print("No sources found.")

    except Exception as error:

        print("\nChatbot Error:", error)


print("\nEnd-to-end RAG chatbot testing completed!")
