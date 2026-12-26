
from src.rag.embeddings import EmbeddingModel
from src.rag.vector_store import GroceryVectorStore


print("Step 1: Loading embedding model...")

embedding_model = EmbeddingModel()


print("\nStep 2: Connecting to ChromaDB...")

vector_store = GroceryVectorStore(
    collection_name="grocery_knowledge_chunks"
)


print("\nTotal stored chunks:", vector_store.collection.count())


queries = [
    "দোকানে কি চাল পাওয়া যায়?",
    "What are the delivery charges?",
    "দোকান কখন খোলা থাকে?",
    "Can I return damaged products?"
]


for query in queries:

    print("\n" + "=" * 60)
    print("User Query:", query)

    print("\nGenerating query embedding...")

    query_embedding = embedding_model.generate_embeddings(
        [query]
    )[0]

    print("Searching relevant chunks...")

    results = vector_store.search(
        query_embedding=query_embedding,
        top_k=3
    )

    if not results or not results["documents"][0]:
        print("No relevant documents found.")
        continue

    print("\nRetrieved Results:")

    for index in range(len(results["documents"][0])):

        document = results["documents"][0][index]
        metadata = results["metadatas"][0][index]
        distance = results["distances"][0][index]

        print("\n----------------------------------------")

        print("Rank:", index + 1)
        print("Source:", metadata["source"])
        print("Section:", metadata["section"])
        print("Chunk ID:", metadata["chunk_id"])
        print("Cosine Distance:", round(distance, 4))

        print("\nRetrieved Content:")
        print(document)


print("\nSemantic retrieval testing completed!")
