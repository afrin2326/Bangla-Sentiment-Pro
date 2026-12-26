
import re
from typing import List, Dict


class TextSplitter:

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ):
        """
        Initialize the text splitter.

        chunk_size: Maximum characters in each chunk.
        chunk_overlap: Overlapping characters for large sections.
        """

        if chunk_size <= 0:
            raise ValueError(
                "chunk_size must be greater than zero."
            )

        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be non-negative and smaller than chunk_size."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_documents(
        self,
        documents: List[Dict[str, str]]
    ) -> List[Dict]:

        """
        Split documents into meaningful sections.
        """

        chunks = []

        for document in documents:

            content = document["content"].strip()
            source = document["source"]

            if not content:
                continue

            sections = self._split_into_sections(
                content,
                source
            )

            for section in sections:

                section_content = section["content"]

                if len(section_content) <= self.chunk_size:

                    chunks.append({
                        "content": section_content,
                        "source": source,
                        "chunk_id": len(chunks),
                        "section": section["section"]
                    })

                else:

                    smaller_chunks = self._split_large_section(
                        section_content
                    )

                    for smaller_chunk in smaller_chunks:

                        chunks.append({
                            "content": smaller_chunk,
                            "source": source,
                            "chunk_id": len(chunks),
                            "section": section["section"]
                        })

        return chunks

    def _split_into_sections(
        self,
        content: str,
        source: str
    ) -> List[Dict[str, str]]:

        """
        Identify document type and split accordingly.
        """

        if source.lower().endswith("faq.txt"):

            return self._split_faq(content)

        if source.lower().endswith("store_policy.txt"):

            return self._split_policy(content)

        return [{
            "content": content,
            "section": "general"
        }]

    def _split_faq(
        self,
        content: str
    ) -> List[Dict[str, str]]:

        """
        Keep each FAQ question and answer together.
        Exclude the document heading.
        """

        parts = re.split(
            r"(?=Q:\s*)",
            content
        )

        sections = []

        for part in parts:

            part = part.strip()

            if not part.startswith("Q:"):
                continue

            sections.append({
                "content": part,
                "section": f"faq_{len(sections)}"
            })

        return sections

    def _split_policy(
        self,
        content: str
    ) -> List[Dict[str, str]]:

        """
        Split numbered policy sections.
        Exclude the document heading.
        """

        parts = re.split(
            r"(?=^\d+\.\s)",
            content,
            flags=re.MULTILINE
        )

        sections = []

        for part in parts:

            part = part.strip()

            if not re.match(r"^\d+\.\s", part):
                continue

            sections.append({
                "content": part,
                "section": f"policy_{len(sections)}"
            })

        return sections

    def _split_large_section(
        self,
        content: str
    ) -> List[str]:

        """
        Split oversized sections with character overlap.
        """

        chunks = []

        start = 0

        while start < len(content):

            end = start + self.chunk_size

            chunk_text = content[start:end].strip()

            if chunk_text:
                chunks.append(chunk_text)

            if end >= len(content):
                break

            start = end - self.chunk_overlap

        return chunks
