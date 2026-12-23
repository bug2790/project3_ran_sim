# Live Demo Script — Evaluation Committee

A step-by-step run sheet. Left column = what you **do/type**, right column =
what you **say**. Total demo time: ~6–8 minutes.

> **Before the committee arrives:** open two things — a terminal in the
> project folder, and the slide deck (`docs/presentation.html`) in a browser
> (press **F** for fullscreen). Keep a second browser tab ready for the
> dashboard.

---

## 0. One-time prep (do this the night before, inside the VM)

```powershell
python -m pip install -r requirements.txt
python -m pytest            # confirm 8 passed
python -m src.cli all       # pre-generate so screenshots exist as a fallback
```

Take screenshots of: the test pass, the `all` output, and the dashboard.
Put them in a `screenshots/` folder. **This is your fallback if the live run
misbehaves** — just switch to the screenshots and keep talking.

---

## 1. Open with the deck (Slides 1–3) — ~1.5 min

| Do | Say |
|---|---|
| Show Slide 1 (title) | "This project demonstrates ransomware-class *file-security behaviour* — discovery, encryption, monitoring, recovery — in a fully controlled, academic way." |
| Slide 2 (objective) | "Everything runs on synthetic data we generate ourselves, inside a sandbox, inside an isolated VM. Nothing real is ever touched." |
| Slide 3 (safety) | "Four safety controls are built into the architecture, not bolted on: a sandbox jail, preserved originals, mock-only events, and no keys in logs." |

---

## 2. Show it's safe and tested first — ~1 min

| Do | Say |
|---|---|
| Terminal: `python -m pytest -q` | "Before any demo, the test suite. Eight tests — including one that proves originals are untouched, and one that proves raw keys never reach the logs." |
| Point at `8 passed` | "All passing." |

---

## 3. Environment + discovery — ~1 min

| Do | Say |
|---|---|
| `python -m src.cli setup` | "First we generate the synthetic lab — documents, images, archives, source files — and a manifest with a SHA-256 for each." |
| `python -m src.cli discover` | "A **read-only** discovery module: hostname, OS, user, drives, profiles, file types and sizes. It only *reports* — it never bypasses OS permissions." |

---

## 4. The core demonstration — ~1.5 min

| Do | Say |
|---|---|
| `python -m src.cli demo` | "Now the encryption demonstration. Each synthetic file is read and written to a **separate `.enc` copy** using AES-256-GCM — authenticated encryption." |
| Point at the red **ENCRYPTION NOTICE** box printed in the terminal | "After encryption, the tool displays an on-screen notice — exactly how real ransomware drops a note. Notice the yellow banner: this is clearly labelled a **simulation**, with **no payment demand and no threat**, and it points to our free recovery tool." |
| Open `lab_workspace\notice.html` in a browser | "Here's the same notice as a full-screen page — this is the visual a victim would see, recreated safely for the demo. The files named are all synthetic, and they're fully recoverable." (Close the tab when done.) |
| Point at "originals preserved" | "Critically: the originals are untouched. Every operation is logged with timestamp, host, user, algorithm, and a key *identifier* — never the key itself." |
| `python -m src.cli events` | "Then the monitoring layer logs mock security events — recovery availability, access-denied, modification alerts — all **simulated journal entries**." |

---

## 5. Recovery — the proof it's reversible — ~1 min

| Do | Say |
|---|---|
| `python -m recovery.recover` | "Recovery is a **separate executable**. It decrypts, rebuilds the files in a fresh directory, and verifies each one against the manifest's SHA-256." |
| Point at `20 verified, 0 failed` | "Twenty recovered, twenty verified, zero failures — byte-for-byte identical to the originals." |

---

## 6. The visual payoff — ~1 min

| Do | Say |
|---|---|
| `python -m src.cli dashboard` | "Finally, a dashboard is generated — fully offline, no internet needed." |
| Open `lab_workspace\dashboard.html` | "It visualises the whole run: file counts, severity of mock events, the full activity log, and the recovery result. Toggle dark mode for the projector." |
| Deck Slides 8–9 | "To summarise the results, and — just as important — everything this project deliberately does *not* do." |

---

## 7. Close

| Do | Say |
|---|---|
| Deck Slide 10 | "All deliverables are complete: source, standalone executables, config, logs, recovery tool, tests, dashboard, and documentation. Happy to take questions." |

---

## Shortcut: run everything in one command

If time is tight, the whole pipeline is one line:

```powershell
python -m src.cli all
```
This runs setup → demo → events → recover → dashboard in sequence, then open
`lab_workspace\dashboard.html`.

---

## If something goes wrong (recovery plan)

- **A command errors live:** "Let me show the captured run" → switch to your
  screenshots. Don't debug in front of the committee.
- **Workspace looks stale:** `Remove-Item -Recurse -Force lab_workspace` then
  `python -m src.cli all`.
- **Browser won't open the file:** drag `dashboard.html` onto any browser tab.
- **Asked to prove originals survive:** open `lab_workspace\synthetic\` and
  `lab_workspace\recovered\` side by side — same files, and `recovery_report.json`
  shows `VERIFIED` for each.
