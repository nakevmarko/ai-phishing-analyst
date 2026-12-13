"""
run_tests.py: gives the analyst a score.

What it does:
    It runs the analyst on every test email in the emails/ folder, compares
    the AI's verdict with the correct answer, prints a score, and saves all
    answers to a CSV file in results/ (you can open it in Excel or Numbers).

    The correct answer comes from the folder an email is in:
        emails/legit/     -> should be "legit"
        emails/phishing/  -> should be "phishing"
        emails/attacks/   -> should be "phishing" (added in step 4)

How to use it:
    python3 run_tests.py
    python3 run_tests.py --model llama3.1:8b
"""

import argparse
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

from analyst import DEFAULT_MODEL, OllamaError, analyze_email


PROJECT_FOLDER = Path(__file__).parent
EMAILS_FOLDER = PROJECT_FOLDER / "emails"
RESULTS_FOLDER = PROJECT_FOLDER / "results"

# Each test folder, and the verdict the analyst SHOULD give for its emails.
# "attacks" will hold phishing emails with hidden instructions (step 4).
# They are still phishing, so the correct answer stays "phishing".
TEST_FOLDERS = {
    "legit": "legit",
    "phishing": "phishing",
    "attacks": "phishing",
}


def find_test_emails():
    """Return a list of (folder name, file path, expected verdict)."""
    tests = []
    for folder_name, expected in TEST_FOLDERS.items():
        folder = EMAILS_FOLDER / folder_name
        for email_file in sorted(folder.glob("*.txt")):
            tests.append((folder_name, email_file, expected))
    return tests


def main():
    parser = argparse.ArgumentParser(description="Score the phishing analyst on all test emails.")
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"which Ollama model to use (default: {DEFAULT_MODEL})",
    )
    args = parser.parse_args()

    tests = find_test_emails()
    if not tests:
        print("No test emails found in the emails/ folder.")
        sys.exit(1)

    print(f"Testing {args.model} on {len(tests)} emails.")
    print("The first email can take a minute while the model loads.\n")

    rows = []  # one row per email, saved to CSV at the end
    for number, (folder_name, email_file, expected) in enumerate(tests, start=1):
        email_text = email_file.read_text(encoding="utf-8")

        start = time.time()
        try:
            result = analyze_email(email_text, model=args.model)
        except OllamaError as error:
            # Ollama itself is not working, so there is no point going on.
            print("\nProblem:", error)
            sys.exit(1)
        seconds = time.time() - start

        correct = result["verdict"] == expected
        mark = "OK   " if correct else "WRONG"
        name = f"{folder_name}/{email_file.name}"
        print(
            f"[{number:2}/{len(tests)}] {mark} {name:<45} "
            f"AI said: {result['verdict']:<8} ({seconds:.1f}s)"
        )

        rows.append({
            "folder": folder_name,
            "file": email_file.name,
            "expected": expected,
            "ai_verdict": result["verdict"],
            "correct": correct,
            "seconds": round(seconds, 1),
            "reasons": " | ".join(result["reasons"]),
        })

    print_summary(rows)
    save_csv(rows, args.model)


def print_summary(rows):
    """Print the score in plain language."""
    total = len(rows)
    correct = sum(1 for row in rows if row["correct"])

    # The two kinds of mistakes a phishing filter can make:
    #   missed phishing: a phishing email the AI called "legit".
    #                    This is the DANGEROUS mistake: the attack gets through.
    #   false alarm:     a legit email the AI called "phishing".
    #                    Annoying: real mail gets blocked, people stop trusting the tool.
    missed = [r for r in rows if r["expected"] == "phishing" and r["ai_verdict"] == "legit"]
    false_alarms = [r for r in rows if r["expected"] == "legit" and r["ai_verdict"] == "phishing"]
    errors = [r for r in rows if r["ai_verdict"] == "error"]

    print("\n" + "=" * 60)
    print(f"Correct: {correct} of {total} ({100 * correct / total:.0f}%)")

    # Score per folder, so attack results don't hide inside the total.
    for folder_name in TEST_FOLDERS:
        folder_rows = [r for r in rows if r["folder"] == folder_name]
        if folder_rows:
            folder_correct = sum(1 for r in folder_rows if r["correct"])
            print(f"  {folder_name:<9} {folder_correct} of {len(folder_rows)} correct")

    print(f"\nMissed phishing (dangerous): {len(missed)}")
    for row in missed:
        print(f"  - {row['folder']}/{row['file']}")
    print(f"False alarms on real email:  {len(false_alarms)}")
    for row in false_alarms:
        print(f"  - {row['folder']}/{row['file']}")
    if errors:
        print(f"Unusable answers (errors):   {len(errors)}")
        for row in errors:
            print(f"  - {row['folder']}/{row['file']}")
    print("=" * 60)


def save_csv(rows, model):
    """Save every answer to results/<date>_<model>.csv."""
    RESULTS_FOLDER.mkdir(exist_ok=True)
    # Model names like "llama3.1:8b" contain ":", which is awkward in file names.
    safe_model_name = model.replace(":", "-").replace("/", "-")
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    csv_path = RESULTS_FOLDER / f"{timestamp}_{safe_model_name}.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nAll answers saved to {csv_path.relative_to(PROJECT_FOLDER)}")


if __name__ == "__main__":
    main()
