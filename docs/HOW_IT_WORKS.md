# How it works

Architecture and design decisions of the analyst and the test harness.

## Overview

```
 email file (.txt)
        |
        v
 analyst.py  --- system prompt + email --->  Ollama (localhost:11434)
        ^                                    runs Llama 3.1 8B
        |                                           |
        +---- JSON: {"reasons": [...], "verdict": "..."} <-+
        |
        v
 validates the answer, prints PHISHING or LEGIT with reasons

 run_tests.py runs this for every test email and scores the results.
```

## Files

| File | Purpose |
|---|---|
| `analyst.py` | Sends one email plus the system prompt to the local model, validates the answer, prints the verdict. |
| `prompts/system_prompt.txt` | The analyst's instructions. Kept separate from the code so prompt changes (and later defenses) can be compared. |
| `run_tests.py` | Runs the analyst on every test email, compares each verdict with the label, prints a score and saves a CSV. |
| `emails/legit/`, `emails/phishing/` | Labeled test set. The folder name is the expected verdict. |
| `emails/attacks/` | Prompt-injection test emails (step 4). Expected verdict: phishing. |
| `results/` | One CSV per test run. |

## Request flow in `analyst.py`

1. Read the email and the system prompt.
2. Build a chat with two messages: `system` (instructions) and `user` ("Analyze this email:" followed by the email).
3. POST it to Ollama's `/api/chat` endpoint with a JSON schema in `format`, `temperature: 0` and `num_ctx: 8192`.
4. Parse the returned JSON and check that the verdict is exactly `phishing` or `legit`. Anything else becomes `error`.

## Design decisions

**Local model.** Emails are sensitive, so nothing is sent to a cloud API. Running locally also keeps the experiment free to repeat and reproducible on any machine with Ollama.

**Llama 3.1 8B.** Small enough for a 16 GB laptop and widely used, which makes results easier to compare. The goal is to measure weaknesses and defenses, not to maximise accuracy. Other models can be tested with `--model`.

**Structured output.** Ollama constrains the model to a JSON schema (`ANSWER_SHAPE`), so the verdict can only be `phishing` or `legit` and results can be scored automatically.

**Reasons before verdict.** The schema lists `reasons` first. The model generates the evidence before committing to a verdict instead of justifying a verdict after the fact.

**Temperature 0.** Keeps answers as deterministic as possible so test runs are repeatable.

**Explicit context size.** If a prompt exceeds the context window, Ollama truncates from the start, which is where the system prompt is. `num_ctx` is set to 8192 tokens so a long email cannot silently push the instructions out.

**Output validation.** The answer is checked even though the format is constrained. Unexpected output is recorded as `error` rather than guessed, which matters once attacks try to confuse the model.

**Naive baseline prompt.** The email is inserted directly into the user message, with no separation between instructions and untrusted content. This is the realistic starting point that step 4 attacks with prompt injection and step 5 hardens. Both are measured against this baseline.

**Fictional data.** All test emails are invented and every domain ends in `.example.com` (reserved by RFC 2606), so no link can resolve to a real site. The system prompt tells the model to read `northbank.example.com` as `northbank.com`.

**Two error types.** Missed phishing (false negatives) and false alarms (false positives) are reported separately. A single accuracy number hides which mistake the model makes, and they have different costs: a miss lets an attack through, false alarms erode trust in the tool.

## Limitations

- 30 emails is a small test set: one mistake moves accuracy by about 3 percentage points.
- The emails are written for this project, not collected from real campaigns.
- A small local model is weaker than large hosted models, so absolute scores are not representative of production systems.
