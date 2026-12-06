# Lecture Flashcards & Confusion Map CLI

A lightweight, **€0 local AI study CLI** that turns lecture notes (`.md`, `.txt`, and `.pdf`) into structured **active-recall flashcards** and a **Confusion Map** of ambiguous concepts, missing prerequisites, or jumps in reasoning.

Built with **Python**, **Ollama** (`mistral:latest`), **Pydantic** for schema-enforced JSON output, and **PyMuPDF** for PDF extraction—running 100% locally on your machine with no paid API keys or cloud lock-in.

---

## Features

* **Local & Free (€0):** Runs on your own hardware via Ollama (`mistral:latest` by default, or pass any local model with `-m`).
* **Strict Structured Output:** Uses a Pydantic `LectureStudyPack` schema (`Flashcard` and `ConfusionItem`) so results are predictable and easy to parse.
* **Multi-Format Lecture Input:** Reads Markdown (`.md`), plain text (`.txt`), and PDFs (`.pdf` via `pymupdf`) with automatic paragraph chunking.
* **Confusion Map:** Flags vague claims, skipped steps, or unstated assumptions alongside concrete check questions to verify in lectures or textbooks.

---

## Project Structure

```text
lecture-flashcards/
├── app.py
├── examples/
│   └── sample_lecture.md
├── requirements.txt
├── .gitignore
└── README.md
