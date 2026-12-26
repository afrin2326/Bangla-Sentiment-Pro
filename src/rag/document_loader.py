
from pathlib import Path
from typing import List, Dict


def load_text_documents(folder_path: str) -> List[Dict[str, str]]:
    """
    Load all .txt files from a folder.

    Each document contains:
    - content: The actual text
    - source: The original file name
    """

    documents = []

    folder = Path(folder_path)

    if not folder.exists():
        raise FileNotFoundError(f"Folder not found: {folder_path}")

    for file_path in folder.glob("*.txt"):

        content = file_path.read_text(encoding="utf-8").strip()

        if not content:
            continue

        document = {
            "content": content,
            "source": file_path.name
        }

        documents.append(document)

    return documents
