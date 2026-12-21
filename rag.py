import os
import re
import json
import time
import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pypdf import PdfReader

load_dotenv()
client = genai.Client()

NOTES_DIR = "study_notes"
INDEX_FILE = "study_index.json"
MAX_CHARS = 200  # small for this demo; real notes can use about 800
EMBED_MODEL = "gemini-embedding-001"
DIMS = 768


# ---------- READ AND CHUNK ----------
def read_file(path):
    """Reads a .txt, .md or .pdf file and returns its text."""
    if path.lower().endswith(".pdf"):
        reader = PdfReader(path)
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def split_into_chunks(text, max_chars=MAX_CHARS):
    """Cuts text into small pieces, keeping whole paragraphs together."""
    pieces = []
    for paragraph in re.split(r"(?m)^(?=(?:\d+\.\s|Experiment \d+))", text):
        paragraph = paragraph.strip()
        while len(paragraph) > max_chars:
            cut = paragraph.rfind(". ", 0, max_chars)
            cut = cut + 1 if cut > 0 else max_chars
            pieces.append(paragraph[:cut].strip())
            paragraph = paragraph[cut:].strip()
        if paragraph:
            pieces.append(paragraph)

    chunks, current = [], ""
    for piece in pieces:
        if len(current) + len(piece) + 2 <= max_chars:
            current = (current + "\n\n" + piece).strip()
        else:
            if current:
                chunks.append(current)
            current = piece
    if current:
        chunks.append(current)
    return chunks


def load_chunks():
    """Reads every note file in the study_notes folder and returns all chunks."""
    all_chunks = []
    if not os.path.isdir(NOTES_DIR):
        return all_chunks
    for name in sorted(os.listdir(NOTES_DIR)):
        if name.lower().endswith((".txt", ".md", ".pdf")):
            text = read_file(os.path.join(NOTES_DIR, name))
            for chunk in split_into_chunks(text):
                all_chunks.append({"source": name, "text": chunk})
    return all_chunks


# ---------- EMBEDDINGS ----------
def embed(texts, task_type):
    """Turns a list of texts into a table of normalized number-vectors."""
    vectors = []
    for start in range(0, len(texts), 50):
        batch = texts[start:start + 50]
        for attempt in range(1, 4):
            try:
                result = client.models.embed_content(
                    model=EMBED_MODEL,
                    contents=batch,
                    config=types.EmbedContentConfig(
                        task_type=task_type,
                        output_dimensionality=DIMS,
                    ),
                )
                break
            except Exception as err:
                if "503" in str(err) and attempt < 3:
                    print("Server busy, retrying...")
                    time.sleep(8)
                else:
                    raise
        vectors.extend(item.values for item in result.embeddings)
    arr = np.array(vectors, dtype="float32")
    return arr / np.linalg.norm(arr, axis=1, keepdims=True)


def build_index():
    """Embeds all note chunks and saves them to study_index.json."""
    chunks = load_chunks()
    if not chunks:
        print("No notes found. Put .txt, .md or .pdf files in the study_notes folder.")
        return False
    vectors = embed([c["text"] for c in chunks], "RETRIEVAL_DOCUMENT")
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump({"chunks": chunks, "vectors": vectors.tolist()}, f)
    print(f"Index built: {len(chunks)} chunks saved to {INDEX_FILE}")
    return True


# ---------- SEARCH ----------
def search_notes(question, top_k=2):
    """Returns the top_k chunks of the notes that best match the question."""
    if not os.path.exists(INDEX_FILE):
        if not build_index():
            return []
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    vectors = np.array(data["vectors"], dtype="float32")
    query = embed([question], "RETRIEVAL_QUERY")[0]
    scores = vectors @ query
    best = np.argsort(scores)[::-1][:top_k]
    return [(float(scores[i]), data["chunks"][i]) for i in best]


if __name__ == "__main__":
    print("Study helper test. Type a question about your notes.")
    print("Type 'rebuild' after changing your notes, or 'exit' to quit.")
    while True:
        question = input("Question: ").strip()
        if question.lower() == "exit":
            break
        if question.lower() == "rebuild":
            build_index()
            continue
        if not question:
            continue
        try:
            results = search_notes(question)
        except Exception as err:
            print("ERROR:", err)
            continue
        for score, chunk in results:
            print(f"\n[score {score:.2f}] from {chunk['source']}")
            print(chunk["text"])
        print()