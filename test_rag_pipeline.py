
from src.rag.rag_pipeline import GroceryRAGPipeline


print("Initializing Grocery RAG Pipeline...")

rag = GroceryRAGPipeline(top_k=3)


queries = [
    "দোকানে কি চাল পাওয়া যায়?",
    "What are the delivery charges?",
    "Can I return damaged products?"
]


for query in queries:

    print("\n" + "=" * 65)
    print("USER QUERY:", query)

    result = rag.retrieve_context(query)

    print("\n--- PREPARED CONTEXT ---")
    print(result["context"])

    print("\n--- SOURCE INFORMATION ---")

    for source in result["sources"]:
        print(source)

    print("\n--- RETRIEVED CHUNKS ---")

    for chunk in result["retrieved_chunks"]:

        print("\nSource:", chunk["source"])
        print("Section:", chunk["section"])
        print("Chunk ID:", chunk["chunk_id"])
        print("Distance:", round(chunk["distance"], 4))


print("\nRAG context preparation test completed!")
