
from typing import Dict, List, Any

from src.rag.embeddings import EmbeddingModel
from src.rag.vector_store import GroceryVectorStore


class GroceryRAGPipeline:

    def __init__(self, top_k: int = 3):

        self.embedding_model = EmbeddingModel()

        self.vector_store = GroceryVectorStore(
            collection_name="grocery_knowledge_chunks"
        )

        self.top_k = top_k

    def retrieve_context(self, query: str) -> Dict[str, Any]:
        """
        Retrieve relevant knowledge chunks for a user query.
        """

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        # Step 1: Generate query embedding

        query_embedding = self.embedding_model.generate_embeddings(
            [query]
        )[0]

        # Step 2: Retrieve relevant chunks

        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=self.top_k
        )

        # Step 3: Handle empty retrieval results

        if not results or not results["documents"][0]:

            return {
                "query": query,
                "context": "",
                "sources": [],
                "retrieved_chunks": []
            }

        # Step 4: Prepare structured context

        context_parts = []
        sources = []
        retrieved_chunks = []

        for index, document in enumerate(results["documents"][0]):

            metadata = results["metadatas"][0][index]
            distance = results["distances"][0][index]

            source = metadata.get("source", "unknown")
            section = metadata.get("section", "general")
            chunk_id = metadata.get("chunk_id", index)

            context_parts.append(
                f"[Source: {source} | Section: {section}]\n"
                f"{document}"
            )

            source_info = {
                "source": source,
                "section": section,
                "chunk_id": chunk_id
            }

            if source_info not in sources:
                sources.append(source_info)

            retrieved_chunks.append({
                "content": document,
                "source": source,
                "section": section,
                "chunk_id": chunk_id,
                "distance": float(distance)
            })

        context = "\n\n".join(context_parts)

        return {
            "query": query,
            "context": context,
            "sources": sources,
            "retrieved_chunks": retrieved_chunks
        }
