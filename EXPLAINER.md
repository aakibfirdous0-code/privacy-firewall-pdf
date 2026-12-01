# Explain it simply (for sir and the team)

## The problem
People paste documents, chats and screenshots into ChatGPT/Gemini-style tools. Those often contain Aadhaar, PAN, card numbers,
passwords and phone numbers. Once sent, that data sits on someone else's server. Companies and banks fear exactly this.

## Our idea in one line
**A security guard that stands between you and the cloud AI.** It hides your private details first, lets the AI work on the safe
version, then puts your real details back — only on your screen.

## Analogy
Like sending a letter with names blacked out and replaced by codes (Person A, Person B). The reader understands the story but can't
identify anyone. When the answer comes back, only you have the code book (the "vault"), so only you can read the real names.

## The steps (what happens when you press the button)
1. **Detector** – finds sensitive items. Not guesswork: Aadhaar and card numbers are checked with built-in maths (checksums), so random numbers are not mistaken for IDs.
2. **Risk scorer** – labels each finding critical / high / medium / low.
3. **Redactor** – replaces each with a code like `[AADHAAR_1]`. Real values stay in memory on your device.
4. **Outbound auditor** – the last gate. Re-scans the text about to leave, and searches for every real value we ever hid. If anything is found, sending is **blocked**.
5. **Leak-Hunter (AI)** – Gemini reads only the already-hidden text and says "this still looks like a person's name". We verify its claims and hide those too.
6. **Task agent (AI)** – Gemini does the useful job (summary, reply) on the safe text.
7. **Restorer** – swaps codes back to real values in the answer, locally.

## Where is the AI, and where is normal code?
* **Normal code (on-device):** detection, checksums, hiding, audit, restoring. Fast, predictable, nothing leaves your device.
* **Generative AI (Gemini):** reviews the redacted text for things rules can't know, and performs the actual task. It never sees real private data.
* **Why "agentic":** several agents with different jobs hand work to each other, and the auditor can stop the whole flow.

## Why it is different from a normal "mask the email" tool
Reversible placeholders + AI still doing useful work + a proof step ("0 raw data in outbound payload") + India-specific IDs.

## 90-second demo script
1. Open the app → choose **Demo: loan application** → press **Protect my data**.
2. Point to the left (original, local) and right (sanitised) boxes and the cards: "N items hidden, 0 raw data in outbound payload ✅".
3. Open **Exactly what would be sent** → show it has only placeholders.
4. Press **Send to Gemini** → show the summary with placeholders, then the restored version.
5. Open **Self-test** → show recall and "clean text kept".

## Likely questions from judges
* *Is it really on-device?* Detection, redaction, audit and restore run locally; only the audited, redacted text is sent, and only if the user chooses.
* *What if it misses something?* The auditor double-checks, the paranoid mode catches more, the AI second opinion reviews what remains; we are honest it is not perfect.
* *How do you avoid false alarms?* Checksums and context words; the self-test also verifies normal text stays untouched.
* *Business model?* Privacy layer for banks, fintechs, HR and BPO teams adopting AI tools; pay per seat or per API call.
