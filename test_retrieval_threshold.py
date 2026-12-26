
from src.rag.rag_pipeline import GroceryRAGPipeline


print("Initializing Retrieval Distance Analysis...")

rag = GroceryRAGPipeline(top_k=5)


queries = [
    "দোকানে কি চাল পাওয়া যায়?",
    "What are the delivery charges?",
    "দোকান কখন খোলা থাকে?",
    "Can I return damaged products?",
    "Does the store sell mobile phones?",
    "Do you sell smartphones?",
    "Dokan e ki chal pawa jay?",
    "Delivery charge koto?"
]


for query in queries:

    print("\n" + "=" * 65)
    print("USER QUERY:", query)

    result = rag.retrieve_context(query)

    if not result["retrieved_chunks"]:
        print("No chunks retrieved.")
        continue

    print("\nRetrieved chunks and distances:")

    for rank, chunk in enumerate(
        result["retrieved_chunks"],
        start=1
    ):

        print("\nRank:", rank)
        print("Source:", chunk["source"])
        print("Section:", chunk["section"])
        print("Distance:", round(chunk["distance"], 4))
        print("Content:", chunk["content"])


print("\nRetrieval distance analysis completed!")
