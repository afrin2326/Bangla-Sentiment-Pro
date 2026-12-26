
from src.rag.document_loader import load_text_documents
from src.rag.text_splitter import TextSplitter


print("Step 1: Loading grocery knowledge documents...")

documents = load_text_documents(
    "data/grocery_knowledge"
)

print("Original documents:", len(documents))


print("\nStep 2: Initializing section-based TextSplitter...")

splitter = TextSplitter(
    chunk_size=500,
    chunk_overlap=50
)


print("\nStep 3: Splitting documents into sections...")

chunks = splitter.split_documents(documents)

print("Total chunks generated:", len(chunks))


print("\nStep 4: Displaying generated chunks...")

for chunk in chunks:

    print("\n--------------------------------")
    print("Source:", chunk["source"])
    print("Chunk ID:", chunk["chunk_id"])
    print("Section:", chunk["section"])
    print("Content:")
    print(chunk["content"])


print("\nStep 5: Checking chunk structure...")

for source in ["faq.txt", "store_policy.txt"]:

    source_chunks = [
        chunk for chunk in chunks
        if chunk["source"] == source
    ]

    print(f"{source}: {len(source_chunks)} chunks")


print("\nSection-based chunking test completed!")
