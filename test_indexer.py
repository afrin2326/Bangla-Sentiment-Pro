
from src.rag.indexer import GroceryKnowledgeIndexer


print("Initializing Grocery Knowledge Indexer...")

indexer = GroceryKnowledgeIndexer()

print("\nStarting indexing process...")

indexer.index_documents()

print("\nIndexing test completed!")
