from src.rag.rag_pipeline import GroceryRAGPipeline


rag = GroceryRAGPipeline(top_k=5)

thresholds = [0.40, 0.50, 0.60, 0.70, 0.80]

queries = [
    "দোকানে কি চাল পাওয়া যায়?",
    "What are the delivery charges?",
    "দোকান কখন খোলা থাকে?",
    "Can I return damaged products?",
    "Does the store sell mobile phones?",
    "Do you sell smartphones?"
]


for query in queries:

    print("\n" + "=" * 65)
    print("QUERY:", query)

    result = rag.retrieve_context(query)

    distances = [
        chunk["distance"]
        for chunk in result["retrieved_chunks"]
    ]

    if not distances:
        print("No results retrieved.")
        continue

    best_distance = min(distances)

    print("Best distance:", round(best_distance, 4))

    for threshold in thresholds:

        accepted = best_distance <= threshold

        print(
            f"Threshold {threshold:.2f}: "
            f"{'ACCEPT' if accepted else 'REJECT'}"
        )


print("\nThreshold comparison completed!")