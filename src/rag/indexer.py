
from src.rag.document_loader import load_text_documents
from src.rag.text_splitter import TextSplitter
from src.rag.embeddings import EmbeddingModel
from src.rag.vector_store import GroceryVectorStore


class GroceryKnowledgeIndexer:

    def __init__(self):

        self.embedding_model = EmbeddingModel()

        self.text_splitter = TextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

        self.vector_store = GroceryVectorStore()

    def index_documents(
        self,
        folder_path: str = "data/grocery_knowledge"
    ):
        """
        Load, split, embed, and store grocery knowledge.
        """

        print("\nStep 1: Loading documents...")

        documents = load_text_documents(folder_path)

        print("Original documents:", len(documents))

        if not documents:
            print("No documents found. Indexing stopped.")
            return

        print("\nStep 2: Splitting documents into sections...")

        chunks = self.text_splitter.split_documents(
            documents
        )

        print("Total chunks generated:", len(chunks))

        if not chunks:
            print("No chunks generated. Indexing stopped.")
            return

        print("\nStep 3: Generating chunk embeddings...")

        texts = [
            chunk["content"]
            for chunk in chunks
        ]

        embeddings = self.embedding_model.generate_embeddings(
            texts
        )

        print("Embeddings generated:", len(embeddings))

        print("\nStep 4: Storing chunks in ChromaDB...")

        self.vector_store.add_documents(
            chunks,
            embeddings
        )

        print("\nStep 5: Verifying vector database...")

        total_chunks = self.vector_store.collection.count()

        print("Total records in ChromaDB:", total_chunks)

        print("\nGrocery knowledge indexing completed!")
