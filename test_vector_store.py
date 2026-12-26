
from src.rag.document_loader import load_text_documents
from src.rag.embeddings import EmbeddingModel
from src.rag.vector_store import GroceryVectorStore


print("Step 1: Loading grocery knowledge documents...")

documents = load_text_documents(
    "data/grocery_knowledge"
)

print("Documents loaded:", len(documents))


print("\nStep 2: Loading embedding model...")

embedding_model = EmbeddingModel()

print("Embedding model ready!")


print("\nStep 3: Generating document embeddings...")

texts = [
    document["content"]
    for document in documents
]

embeddings = embedding_model.generate_embeddings(texts)

print("Embeddings generated:", len(embeddings))


print("\nStep 4: Connecting to ChromaDB...")

vector_store = GroceryVectorStore()


print("\nStep 5: Storing documents in ChromaDB...")

vector_store.add_documents(
    documents,
    embeddings
)


print("\nStep 6: Checking database...")

print(
    "Total documents in ChromaDB:",
    vector_store.collection.count()
)

print("\nVector database setup successful!")
