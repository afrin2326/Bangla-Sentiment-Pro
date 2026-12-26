from src.rag.rag_pipeline import GroceryRAGPipeline


print("Initializing Retrieval Relevance Analysis...")

rag = GroceryRAGPipeline(top_k=5)


test_cases = [
    {
        "query": "দোকানে কি চাল পাওয়া যায়?",
        "expected": "faq_0"
    },
    {
        "query": "What are the delivery charges?",
        "expected": "policy_0"
    },
    {
        "query": "দোকান কখন খোলা থাকে?",
        "expected": "faq_2"
    },
    {
        "query": "Can I return damaged products?",
        "expected": "policy_2"
    },
    {
        "query": "Does the store sell mobile phones?",
        "expected": None
    },
    {
        "query": "Do you sell smartphones?",
        "expected": None
    }
]


for test in test_cases:

    query = test["query"]
    expected = test["expected"]

    print("\n" + "=" * 65)
    print("QUERY:", query)
    print("EXPECTED SECTION:", expected)

    result = rag.retrieve_context(query)

    if not result["retrieved_chunks"]:
        print("No chunks retrieved.")
        continue

    print("\nRetrieved results:")

    for rank, chunk in enumerate(
        result["retrieved_chunks"],
        start=1
    ):

        section = chunk["section"]
        distance = chunk["distance"]

        is_expected = (
            expected is not None
            and section == expected
        )

        print(f"\nRank: {rank}")
        print("Section:", section)
        print("Distance:", round(distance, 4))
        print("Expected match:", is_expected)
        print("Content:", chunk["content"])


print("\nRelevance analysis completed!")