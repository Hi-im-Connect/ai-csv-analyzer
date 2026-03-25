#!/usr/bin/env python3
"""
ai-csv-analyzer: Ask questions about CSV files using Claude AI.
Usage: python analyzer.py <file.csv> "your question here"
       python analyzer.py <file.csv> --interactive
"""

import sys
import csv
import json
import os
import argparse
import io
from pathlib import Path

try:
    import anthropic
except ImportError:
    print("Installing anthropic SDK...")
    os.system(f"{sys.executable} -m pip install anthropic -q")
    import anthropic


def load_csv(filepath: str) -> tuple[list[str], list[dict]]:
    """Load CSV and return (headers, rows)."""
    rows = []
    with open(filepath, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        for row in reader:
            rows.append(dict(row))
    return list(headers), rows


def summarize_csv(headers: list[str], rows: list[dict]) -> str:
    """Create a compact summary of the CSV for the prompt."""
    n = len(rows)
    summary = f"CSV with {n} rows and {len(headers)} columns.\n"
    summary += f"Columns: {', '.join(headers)}\n\n"

    # Show sample rows (all rows if small dataset, else first 50)
    sample_size = min(50, n)
    label = "All rows" if sample_size == n else f"First {sample_size} rows"
    summary += f"{label}:\n"
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=headers)
    writer.writeheader()
    for row in rows[:sample_size]:
        writer.writerow(row)
    summary += buf.getvalue()

    # Basic stats for numeric columns
    numeric_stats = []
    for col in headers:
        values = []
        for row in rows:
            try:
                values.append(float(row[col]))
            except (ValueError, TypeError):
                pass
        if len(values) > n * 0.5:  # mostly numeric
            mn = min(values)
            mx = max(values)
            avg = sum(values) / len(values)
            numeric_stats.append(f"{col}: min={mn:.2f}, max={mx:.2f}, avg={avg:.2f}")

    if numeric_stats:
        summary += "\nNumeric column stats:\n" + "\n".join(numeric_stats)

    return summary


def ask(question: str, csv_summary: str, model: str = "claude-haiku-4-5-20251001") -> str:
    """Send question + CSV context to Claude."""
    client = anthropic.Anthropic()
    system = (
        "You are a data analyst. The user has provided a CSV dataset. "
        "Answer their question concisely and accurately. "
        "Use numbers from the data when relevant. "
        "If asked to calculate something, show the calculation."
    )
    user_msg = f"CSV Data:\n{csv_summary}\n\nQuestion: {question}"

    message = client.messages.create(
        model=model,
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": user_msg}]
    )
    return message.content[0].text


def main():
    parser = argparse.ArgumentParser(
        description="Ask questions about CSV files using AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python analyzer.py sales.csv "What is the total revenue?"
  python analyzer.py data.csv "Which product sold the most?"
  python analyzer.py leads.csv "Summarize this data" --model sonnet
  python analyzer.py data.csv --interactive
        """
    )
    parser.add_argument("file", help="Path to CSV file")
    parser.add_argument("question", nargs="?", help="Question to ask about the data")
    parser.add_argument("--interactive", "-i", action="store_true",
                        help="Interactive mode — ask multiple questions")
    parser.add_argument("--model", "-m", default="haiku",
                        choices=["haiku", "sonnet", "opus"],
                        help="Claude model to use (default: haiku)")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    model_map = {
        "haiku": "claude-haiku-4-5-20251001",
        "sonnet": "claude-sonnet-4-6",
        "opus": "claude-opus-4-6",
    }
    model = model_map[args.model]

    if not Path(args.file).exists():
        print(f"Error: File not found: {args.file}", file=sys.stderr)
        sys.exit(1)

    print(f"Loading {args.file}...", file=sys.stderr)
    headers, rows = load_csv(args.file)
    summary = summarize_csv(headers, rows)
    print(f"Loaded {len(rows)} rows, {len(headers)} columns.", file=sys.stderr)

    if args.interactive:
        print("\nInteractive mode. Type 'quit' to exit.\n")
        while True:
            try:
                question = input("Question> ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if question.lower() in ("quit", "exit", "q"):
                break
            if not question:
                continue
            answer = ask(question, summary, model)
            print(f"\n{answer}\n")
    elif args.question:
        answer = ask(args.question, summary, model)
        if args.json:
            print(json.dumps({"question": args.question, "answer": answer}))
        else:
            print(answer)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
