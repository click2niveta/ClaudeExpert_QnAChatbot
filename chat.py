"""Command-line RAG chatbot. Usage: python chat.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from rag import RagIndex, answer_question, get_client  # noqa: E402


def main() -> None:
    print("Loading index and embedding model...")
    index = RagIndex()
    client = get_client()
    print("Ready. Ask about Claude (models, tool use, rate limits, context windows). Ctrl+C to quit.\n")

    while True:
        try:
            question = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nBye.")
            break
        if not question:
            continue

        answer, chunks = answer_question(index, client, question)
        print(f"\nClaude: {answer}\n")
        print("  Retrieved from:", ", ".join(sorted({c.source for c in chunks})))
        print()


if __name__ == "__main__":
    main()
