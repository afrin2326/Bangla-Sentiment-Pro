
import chromadb
from pathlib import Path
from typing import List, Dict, Any


class GroceryVectorStore:

    def __init__(
        self,
        persist_directory: str = "./vector_db",
        collection_name: str = "grocery_knowledge_chunks"
    ):
        """
        Initialize ChromaDB with persistent storage.
        """

        Path(persist_directory).mkdir(
            parents=True,
            exist_ok=True
        )

        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(
        self,
        documents: List[Dict[str, Any]],
        embeddings: List[List[float]]
    ):
        """
        Store document chunks, embeddings, and metadata.
        """

        if len(documents) != len(embeddings):
            raise ValueError(
                "Documents and embeddings count must match."
            )

        if not documents:
            return

        ids = []
        metadatas = []

        for index, doc in enumerate(documents):

            source = doc["source"]
            section = doc.get("section", "general")
            chunk_id = doc.get("chunk_id", index)

            ids.append(
                f"{source}_{section}_{chunk_id}"
            )

            metadatas.append({
                "source": source,
                "section": section,
                "chunk_id": int(chunk_id)
            })

        self.collection.upsert(
            ids=ids,
            documents=[
                doc["content"] for doc in documents
            ],
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(
            f"Successfully stored {len(documents)} chunks."
        )

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 3
    ):
        """
        Retrieve the most relevant document chunks.
        """

        if not query_embedding:
            return []

        total_documents = self.collection.count()

        if total_documents == 0:
            return []

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, total_documents),
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        return results
