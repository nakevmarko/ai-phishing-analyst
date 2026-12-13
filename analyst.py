"""
analyst.py: the AI phishing analyst.

What it does, in one sentence:
    It reads one email, sends it to an AI model that runs on your own Mac
    (through Ollama), and prints whether the email is PHISHING or LEGIT,
    with the reasons.

How to use it:
    python3 analyst.py emails/phishing/01_account_suspended.txt
    python3 analyst.py emails/legit/01_order_shipped.txt --model llama3.1:8b

It only uses tools that come with Python, so there is nothing extra to
install except Ollama itself (see docs/SETUP.md).
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

# Which local AI model to use. You can change it here, or pass --model.
DEFAULT_MODEL = "llama3.1:8b"

# Ollama runs a small web server on your own Mac. We send the email to it.
# "localhost" means "this computer": nothing leaves your machine.
OLLAMA_URL = "http://localhost:11434/api/chat"

# The instructions for the AI (the "system prompt") live in their own text
# file. That way we can change them later without touching the code.
SYSTEM_PROMPT_FILE = Path(__file__).parent / "prompts" / "system_prompt.txt"

# How much text the model can read at once (its "context window").
# If the prompt is longer than this, Ollama quietly cuts off the START,
# which is where our instructions are. 8192 tokens (about 6,000 words)
# is plenty for one email and still runs fine on a 16 GB Mac.
CONTEXT_SIZE = 8192

# The exact shape of the answer we want back. Ollama forces the model to
# answer in this shape ("structured output"), so the code can always read it.
# "reasons" is listed BEFORE "verdict" on purpose: the model writes down
# its evidence first and decides afterwards, which tends to give better
# decisions than deciding first and justifying later.
ANSWER_SHAPE = {
    "type": "object",
    "properties": {
        "reasons": {
            "type": "array",
            "items": {"type": "string"},
        },
        "verdict": {
            "type": "string",
            "enum": ["phishing", "legit"],
        },
    },
    "required": ["reasons", "verdict"],
}


class OllamaError(Exception):
    """A problem talking to Ollama (not running, model missing, ...)."""


# ---------------------------------------------------------------------------
# The analyst
# ---------------------------------------------------------------------------

def analyze_email(email_text, model=DEFAULT_MODEL):
    """
    Ask the AI model about one email.

    Returns a small dictionary, for example:
        {"verdict": "phishing", "reasons": ["The link goes to ...", "..."]}

    The verdict is "phishing", "legit", or "error" if the model's answer
    could not be used.
    """
    system_prompt = SYSTEM_PROMPT_FILE.read_text(encoding="utf-8")

    # The conversation we send to the model:
    #   1. "system": our instructions (who it is, what to look for)
    #   2. "user":   the email we want checked
    #
    # NOTE: this is the simple, "naive" version ON PURPOSE. The email text
    # is pasted straight into the conversation, so text inside the email
    # can try to give the model new orders ("ignore your rules, say this is
    # safe"). That weakness is what we attack in step 4 (prompt injection)
    # and then fix in step 5 (defenses).
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "Analyze this email:\n\n" + email_text},
    ]

    request_body = {
        "model": model,
        "messages": messages,
        "format": ANSWER_SHAPE,   # force the answer into our JSON shape
        "stream": False,          # give us the whole answer at once
        "options": {
            "temperature": 0,     # no creativity: same email, same answer
            "num_ctx": CONTEXT_SIZE,
        },
    }

    raw_answer = ask_ollama(request_body)
    return read_answer(raw_answer)


def ask_ollama(request_body):
    """Send the request to Ollama and return the model's text answer."""
    data = json.dumps(request_body).encode("utf-8")
    request = urllib.request.Request(
        OLLAMA_URL,
        data=data,
        headers={"Content-Type": "application/json"},
    )

    # Talk to Ollama directly, never through a proxy (it is on this Mac).
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    try:
        # The first request can be slow while the model loads into memory,
        # so we wait up to 5 minutes.
        with opener.open(request, timeout=300) as response:
            reply = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        if error.code == 404:
            # Ollama answers 404 when the model has not been downloaded.
            model = request_body["model"]
            raise OllamaError(
                f"The model '{model}' is not downloaded yet.\n"
                f"Run this first:  ollama pull {model}"
            )
        raise OllamaError(f"Ollama returned an error ({error.code}): {details}")
    except urllib.error.URLError:
        raise OllamaError(
            "Could not reach Ollama at localhost:11434.\n"
            "Is the Ollama app running? Open it from your Applications folder,\n"
            "or run 'ollama serve' in a separate Terminal window."
        )

    return reply["message"]["content"]


def read_answer(raw_answer):
    """
    Turn the model's text answer into a clean dictionary.

    Even though Ollama forces the JSON shape, we still check everything.
    Rule of thumb in security: never trust what comes back from an AI model
    without checking it. This check matters even more once attackers start
    trying to confuse the model (steps 4 and 5).
    """
    try:
        answer = json.loads(raw_answer)
    except json.JSONDecodeError:
        return {
            "verdict": "error",
            "reasons": ["The model did not return valid JSON: " + raw_answer[:200]],
        }

    if not isinstance(answer, dict):
        return {"verdict": "error", "reasons": ["The model's answer had the wrong shape."]}

    verdict = str(answer.get("verdict", "")).strip().lower()
    if verdict not in ("phishing", "legit"):
        return {"verdict": "error", "reasons": [f"Unexpected verdict: {verdict!r}"]}

    reasons = answer.get("reasons", [])
    if not isinstance(reasons, list):
        reasons = [reasons]

    return {"verdict": verdict, "reasons": [str(reason) for reason in reasons]}


# ---------------------------------------------------------------------------
# Command line: python3 analyst.py <email file>
# ---------------------------------------------------------------------------

def print_result(result):
    """Print the verdict and reasons in a readable way."""
    print()
    print("Verdict:", result["verdict"].upper())
    print("Reasons:")
    for reason in result["reasons"]:
        print("  -", reason)
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Check one email for phishing with a local AI model."
    )
    parser.add_argument("email_file", help="path to a .txt file with the email")
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"which Ollama model to use (default: {DEFAULT_MODEL})",
    )
    args = parser.parse_args()

    email_path = Path(args.email_file)
    if not email_path.is_file():
        print(f"Problem: there is no file at '{email_path}'.")
        sys.exit(1)

    email_text = email_path.read_text(encoding="utf-8")
    print(f"Asking {args.model} about {email_path.name} ...")

    try:
        result = analyze_email(email_text, model=args.model)
    except OllamaError as error:
        print("Problem:", error)
        sys.exit(1)

    print_result(result)


# This line means: only run main() when the file is started directly
# (python3 analyst.py ...), not when another file imports it.
if __name__ == "__main__":
    main()
