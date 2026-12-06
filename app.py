import argparse
import json
from pathlib import Path
from typing import List

import ollama
import pymupdf
from pydantic import BaseModel, Field


class Flashcard(BaseModel):
    front: str = Field(
        ...,
        description=(
            "A clear active-recall question starting with How, Why, What, or When "
            "(never just a bare noun or concept title)"
        ),
    )
    back: str = Field(..., description="Concise, accurate answer based strictly on the lecture text")
    concept: str = Field(..., description="Short topic or concept tag")


class ConfusionItem(BaseModel):
    concept: str = Field(..., description="Concept, term, or step in the text that is vague or incomplete")
    why_unclear: str = Field(..., description="Why it is ambiguous, jumps ahead, or lacks prerequisites")
    check_question: str = Field(..., description="Specific question to verify in notes, textbook, or lecture")


class LectureStudyPack(BaseModel):
    flashcards: List[Flashcard]
    confusion_map: List[ConfusionItem]


def load_lecture_text(file_path: Path) -> str:
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    suffix = file_path.suffix.lower()
    if suffix in {".md", ".txt"}:
        return file_path.read_text(encoding="utf-8")
    if suffix == ".pdf":
        pages = []
        with pymupdf.open(file_path) as doc:
            for index, page in enumerate(doc, start=1):
                text = page.get_text().strip()
                if text:
                    pages.append(f"--- Page {index} ---\n{text}")
        return "\n\n".join(pages)

    raise ValueError(f"Unsupported file type '{suffix}'. Use .md, .txt, or .pdf.")


def chunk_text(text: str, max_chars: int = 3500) -> List[str]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: List[str] = []
    current = ""

    for para in paragraphs:
        candidate = f"{current}\n\n{para}".strip() if current else para
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                chunks.append(current)
            current = para

    if current:
        chunks.append(current)

    return chunks or [text]


def analyze_chunk(chunk: str, model: str) -> LectureStudyPack:
    system_prompt = (
        "You are a study assistant for a computer science / AI student. "
        "Create concise active-recall flashcards from the lecture excerpt, sticking strictly to what is stated. "
        "Every flashcard 'front' must be an explicit question (e.g., 'How does...', 'Why is...', 'What controls...'), "
        "never a bare term name. "
        "Also build a Confusion Map listing concepts, assumptions, or jumps in reasoning that are vague, "
        "underspecified, or leave open questions based on the excerpt. Do not invent facts."
    )

    response = ollama.chat(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Lecture excerpt:\n\n{chunk}"},
        ],
        format=LectureStudyPack.model_json_schema(),
        options={"temperature": 0.2},
    )

    raw_content = response["message"]["content"]
    return LectureStudyPack.model_validate_json(raw_content)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate flashcards and a confusion map from a lecture file using a local Ollama model."
    )
    parser.add_argument("input_file", type=Path, help="Path to a .md, .txt, or .pdf lecture file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("study_pack.json"),
        help="Output JSON file path (default: study_pack.json)",
    )
    parser.add_argument(
        "-m",
        "--model",
        type=str,
        default="mistral:latest",
        help="Local Ollama model name (default: mistral:latest)",
    )
    args = parser.parse_args()

    print(f"Reading {args.input_file}...")
    text = load_lecture_text(args.input_file)
    chunks = chunk_text(text)
    print(f"Split into {len(chunks)} chunk(s). Running '{args.model}' locally...")

    all_flashcards: List[dict] = []
    all_confusions: List[dict] = []

    for idx, chunk in enumerate(chunks, start=1):
        print(f"  -> Analyzing chunk {idx}/{len(chunks)}...")
        pack = analyze_chunk(chunk, args.model)
        all_flashcards.extend([card.model_dump() for card in pack.flashcards])
        all_confusions.extend([item.model_dump() for item in pack.confusion_map])

    result = {
        "source_file": str(args.input_file),
        "model": args.model,
        "flashcards": all_flashcards,
        "confusion_map": all_confusions,
    }

    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"Done! Saved {len(all_flashcards)} flashcards and {len(all_confusions)} confusion items to {args.output}."
    )


if __name__ == "__main__":
    main()
