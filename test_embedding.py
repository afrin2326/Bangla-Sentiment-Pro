
from src.rag.embeddings import EmbeddingModel

print("Embedding module imported successfully!")

model = EmbeddingModel()

print("Embedding model loaded successfully!")

texts = [
    "দোকানে কি চাল পাওয়া যায়?",
    "Does the store sell rice?"
]

vectors = model.generate_embeddings(texts)

print("Number of vectors:", len(vectors))
print("Vector dimension:", len(vectors[0]))
print("First vector sample:", vectors[0][:5])

print("Embedding test successful!")
