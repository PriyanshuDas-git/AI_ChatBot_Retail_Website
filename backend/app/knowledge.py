
import re
from pathlib import Path


KNOWLEDGE_FILE = (
    Path(__file__).resolve().parent.parent
    / "knowledge"
    / "retail_knowledge.txt"
)


def load_knowledge():
    if not KNOWLEDGE_FILE.exists():
        raise FileNotFoundError("Knowledge document not found")

    text = KNOWLEDGE_FILE.read_text(encoding="utf-8")

    chunks = re.split(r"(?=\n\d+\.)", text)

    return [
        chunk.strip()
        for chunk in chunks
        if chunk.strip()
    ]


def search_knowledge(question: str, top_k: int = 2):
    chunks = load_knowledge()

    stop_words = {
        "the", "is", "a", "an", "and", "or", "to",
        "of", "in", "for", "my", "what", "how", "when",
        "do", "does", "can", "i", "me", "are", "will"
    }

    question_words = {
        word.lower()
        for word in re.findall(r"\w+", question)
        if word.lower() not in stop_words
    }

    results = []

    for chunk in chunks:
        chunk_words = {
            word.lower()
            for word in re.findall(r"\w+", chunk)
        }

        score = len(question_words.intersection(chunk_words))

        if score > 0:
            results.append((score, chunk))

    results.sort(key=lambda item: item[0], reverse=True)

    return [chunk for score, chunk in results[:top_k]]

