
from src.rag.embeddings import EmbeddingModel
from src.rag.vector_store import GroceryVectorStore


print("Loading embedding model...")

embedding_model = EmbeddingModel()

print("Connecting to ChromaDB...")

vector_store = GroceryVectorStore()


query = "দোকানে কি চাল পাওয়া যায়?"

print("\nUser Question:", query)


print("\nGenerating query embedding...")

query_embedding = embedding_model.generate_embeddings(
    [query]
)[0]


print("\nSearching relevant documents...")

results = vector_store.search(
    query_embedding=query_embedding,
    top_k=2
)


print("\nRetrieved Documents:")

if results and results["documents"]:
    for index, document in enumerate(results["documents"][0]):

        source = results["metadatas"][0][index]["source"]
        distance = results["distances"][0][index]

        print(f"\nResult {index + 1}")
        print("Source:", source)
        print("Distance:", distance)
        print("Content:", document[:300])

else:
    print("No relevant documents found.")


print("\nSemantic retrieval test completed!")
