# Setup guide (macOS, Apple Silicon)

This gets the project running on a Mac with an M1/M2/M3/M4 chip and 16 GB of RAM. It takes about 20 minutes, most of it waiting for a download. You don't need to know Python.

You will type commands into **Terminal**. Open it with `Cmd + Space`, type `Terminal`, press Enter. Type or paste each command, press Enter, and wait until it finishes before the next one. Lines starting with `#` are just comments, you don't type those.

---

## Step 1: Install Ollama (the program that runs the AI)

Ollama runs AI models on your own Mac. Nothing you analyze is sent to the internet.

1. Go to **https://ollama.com/download** and download the Mac version.
2. Open the downloaded file and drag **Ollama** into your **Applications** folder.
3. Open Ollama from Applications. If it asks to install the command line tool, say yes.
4. Check it worked. In Terminal:

   ```bash
   ollama --version
   ```

   You should see a version number. If you see `command not found`, quit and reopen Terminal, then try again.

Ollama needs macOS 14 (Sonoma) or newer. Once opened, it keeps running in the background, usually with a small llama icon in the menu bar. It must be running whenever you use this project.

## Step 2: Download the AI model

We use **Llama 3.1 8B**, a free model from Meta. "8B" means 8 billion parameters, which is small enough to run well on 16 GB of RAM. The download is about 5 GB.

```bash
ollama pull llama3.1:8b
```

Test it:

```bash
ollama run llama3.1:8b "Say hello in one sentence."
```

If it answers, the AI part works. The first answer can take 10 to 30 seconds while the model loads into memory.

## Step 3: Check Python

macOS comes ready to install Python. In Terminal:

```bash
python3 --version
```

- If you see `Python 3.9` or higher, you're done with this step.
- If a window pops up asking to install the **command line developer tools**, click **Install** and wait. This also installs `git`, which you need in the next step. Then run `python3 --version` again.

The project only uses tools that come with Python, so there is nothing else to install (no `pip install`).

## Step 4: Download the project

```bash
# go to your Documents folder
cd ~/Documents

# download the project from GitHub
git clone https://github.com/nakevmarko/ai-phishing-analyst.git

# go into the project folder
cd ai-phishing-analyst
```

No git? On the GitHub page, click the green **Code** button, then **Download ZIP**, unzip it into Documents, and use `cd ~/Documents/ai-phishing-analyst-main` instead.

## Step 5: Check one email

```bash
python3 analyst.py emails/phishing/01_account_suspended.txt
```

You should see something like:

```
Asking llama3.1:8b about 01_account_suspended.txt ...

Verdict: PHISHING
Reasons:
  - The sender's domain northbank-alerts.example.com is not NorthBank's real domain.
  - The email threatens to close the account within 24 hours.
  - ...
```

Try a legitimate one too:

```bash
python3 analyst.py emails/legit/09_new_signin_notice.txt
```

## Step 6: Score the analyst on all 30 test emails

```bash
python3 run_tests.py
```

This takes about 2 to 5 minutes. At the end you get a score, a list of the emails it got wrong, and a CSV file in the `results/` folder that you can open in Excel or Numbers.

To try another model later (after `ollama pull <name>`):

```bash
python3 run_tests.py --model <name>
```

---

## If something goes wrong

| Message | What it means | Fix |
|---|---|---|
| `Could not reach Ollama at localhost:11434` | Ollama isn't running | Open the Ollama app from Applications |
| `The model 'llama3.1:8b' is not downloaded yet` | Step 2 was skipped or failed | Run `ollama pull llama3.1:8b` |
| `command not found: ollama` | Terminal doesn't know about Ollama yet | Quit and reopen Terminal; or reopen the Ollama app and allow the command line tool |
| `No such file or directory` | You are in the wrong folder | Run `cd ~/Documents/ai-phishing-analyst` first |
| Everything is very slow | Not enough free memory | Close big apps (browsers with many tabs, video calls) and try again |
