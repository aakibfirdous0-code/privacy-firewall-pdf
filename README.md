# 🛡️ AI Privacy Firewall
**Theme:** On-device AI · **Problem #19:** On-Device PII & Credential Redactor

Use cloud AI without sharing your private data. Aadhaar, PAN, cards, passwords, API keys, phones, emails, UPI IDs and more are
found and hidden **on your device** before anything leaves it. An outbound audit proves nothing raw is left, and real values are
restored only on your own screen.

## Run it online (best if Smart App Control blocks Python on your laptop)
1. Create a free account at github.com → **New repository** → name `privacy-firewall` → Public.
2. Click **uploading an existing file**, unzip this project, select everything INSIDE the folder (so `app.py` is at the top) and drop it in. Commit.
3. Go to share.streamlit.io → sign in with GitHub → **Create app** → pick the repo, branch `main`, main file `app.py`.
4. Optional (AI step): **Advanced settings → Secrets** → `GEMINI_API_KEY = "your-key"`. Deploy.

## Run it on your laptop
```
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt      (Mac/Linux: venv/bin/python)
venv\Scripts\python.exe -m streamlit run app.py
```
Windows shortcut: double-click `run.bat`.  Optional screenshot-text reading: `pip install -r requirements-ocr.txt`.

## The free AI key (optional)
aistudio.google.com → Get API key → copy `.env.example` to `.env` and paste it after `GEMINI_API_KEY=`.
Without a key everything local still works (detection, redaction, audit, restore). Free-tier limits change; check yours in AI Studio.
If the default model name is unavailable, set `GEMINI_MODEL` in `.env`.

## What it detects
Aadhaar (Verhoeff checksum) · credit/debit cards (Luhn) · PAN · GSTIN (checksum) · IFSC · UPI IDs · Indian mobile numbers · emails ·
passport · voter ID · bank account (labelled) · date of birth (labelled) · names & addresses (labelled / titles / "my name is") ·
PIN codes · IP addresses · passwords, OTP/CVV, API keys, tokens, JWTs, private keys, passwords in URLs · `<input type="password">` values in HTML.

## Tests
`python tests/test_firewall.py`  ·  in the app: **Self-test** tab.

## What was tested
`python tests/test_stress.py` runs 57 tricky cases (odd spacing, line breaks, Devanagari digits, hidden zero-width characters, JSON/env/HTML
credentials, and normal text that must NOT be touched) in both sensitivity modes, plus speed checks on huge or hostile input.

## Honest limitations
* The outbound audit uses the same detectors plus an exact-value search. It reliably catches anything we detected earlier but
  re-appears (the tamper tests), but it cannot catch a secret in a format no detector knows (e.g. a number spelled out in words).
  "Zero leakage" is therefore verified on our test data, not guaranteed for all possible text.
* Names/addresses without a label or title (e.g. a bare "Ramesh lives near the temple") are caught only by the optional AI second opinion.
* Detection of faces needs OpenCV's face model; screenshot text needs the optional `rapidocr-onnxruntime`. Both were NOT testable in the build environment, so test them on your machine. Haar face detection only finds front-facing faces.
* The bundled test files were written by us; scores on organiser data will differ. Use the **paranoid** setting when "zero misses" matters more than false alarms.
* Not production-grade security. Do not use for real regulated data without review.

## Files
```
app.py                     Streamlit interface
piifirewall/validators.py  Verhoeff / Luhn / GSTIN checksums
piifirewall/detectors.py   Agent 1: finds sensitive data
piifirewall/redactor.py    Agent 3: placeholders + local vault + restore
piifirewall/auditor.py     Agent 4: outbound audit (blocks leaks)
piifirewall/llm.py         Agents 5-6: Gemini leak-hunter + task agent
piifirewall/pipeline.py    orchestrator + risk score
piifirewall/images.py      face blur + screenshot text blackout
piifirewall/evaluate.py    self-test (recall / clean-text kept)
data/                      demo HTML, chat, screenshot, ground truth
```
