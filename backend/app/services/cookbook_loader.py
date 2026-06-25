import os
import re
from pathlib import Path
from langchain.schema import Document


COOKBOOK_META = {
    "apicius.txt": {
        "cookbook_name": "Apicius - De Re Coquinaria",
        "era": "Ancient Rome (4th-5th century CE)",
    },
    "forme_of_cury.txt": {
        "cookbook_name": "The Forme of Cury",
        "era": "Medieval England (1390 CE)",
    },
    "epulario.txt": {
        "cookbook_name": "Epulario, or The Italian Feast",
        "era": "Renaissance Italy (1516 CE)",
    },
}


def load_cookbooks() -> list[Document]:
    """Load cookbook text files and chunk by recipe boundary."""
    docs: list[Document] = []
    cookbooks_dir = Path(__file__).parent.parent / "data" / "cookbooks"

    for filename, meta in COOKBOOK_META.items():
        filepath = cookbooks_dir / filename
        if not filepath.exists():
            continue

        text = filepath.read_text(encoding="utf-8")

        # Split by RECIPE or Chapter headings
        chunks = re.split(r'\n(?=(?:RECIPE \d+:|Chapter \d+:|BOOK [IVX]+))', text)

        # The first chunk is header/intro text — keep as one doc
        for i, chunk in enumerate(chunks):
            chunk = chunk.strip()
            if len(chunk) < 50:
                continue

            # Extract a page reference from the heading
            heading_match = re.match(r'^(RECIPE \d+|Chapter \d+|BOOK [IVX]+[^\\n]*)', chunk)
            page_ref = heading_match.group(0).strip() if heading_match else f"Section {i+1}"

            docs.append(Document(
                page_content=chunk,
                metadata={
                    "cookbook_name": meta["cookbook_name"],
                    "era": meta["era"],
                    "page_reference": page_ref,
                    "source": filename,
                }
            ))

    return docs
