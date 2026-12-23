# VM Testing & Live Demonstration Guide

**Project:** Controlled File Security, Access Control & Recovery Simulator
**Purpose:** Set up an isolated virtual machine, run the full project inside it,
verify every module, and present the whole thing live to the evaluation
committee.

> **Why a VM?** The project is a *controlled demonstration* of file-security
> behaviour. Running it in a disposable, network-isolated VM proves to the
> committee that the experiment is contained and that nothing on a real host
> is ever at risk — even though, by design, the tool only touches its own
> synthetic sandbox folder.

---

## At a glance — the whole workflow

```
[1] Create VM  →  [2] Install OS  →  [3] Isolate network  →  [4] Install Python
      →  [5] Copy project in  →  [6] Install deps  →  [7] SNAPSHOT (clean)
      →  [8] Run + verify  →  [9] Present live  →  [10] Restore snapshot
```

Allow ~45–60 min the first time (mostly OS install). The demo itself is ~8 min.

---

> ## ⚠️ IMPORTANT — read before you start
>
> **Install the dependencies BEFORE you isolate the network.**
> If you isolate the VM's network (step 3) *before* installing dependencies
> (step 6), `pip install` will fail because it can't reach the internet.
> The guide orders the steps so this works — but if you deviate, keep this
> rule: **install deps first, then isolate.** Follow that order and you
> won't hit it live in front of the committee.

---

## 1. Create the virtual machine

Pick **one** hypervisor. Both are free for this use.

### Option A — VirtualBox (recommended, simplest)
1. Install VirtualBox from virtualbox.org on your host PC.
2. **Machine → New**
   - Name: `SecurityLab-VM`
   - Type/Version: Windows 11 (or Linux → Ubuntu 64-bit)
   - RAM: **4096 MB** or more
   - CPUs: **2**
   - Disk: **40 GB**, dynamically allocated

### Option B — VMware Workstation Player
1. Install VMware Workstation Player (free for non-commercial use).
2. **Create a New Virtual Machine** → point it at your OS ISO → same specs as above.

### Which OS to test on?
- **Windows 10/11** — best if you want to show Windows drive letters (`C:\`, `D:\`)
  and user profiles in the discovery module. Use a free **Evaluation ISO**.
- **Ubuntu Desktop LTS** — lighter, faster to install; discovery shows `/` and
  `/home` profiles. Good to demonstrate the project is **cross-platform**.

> **Tip for the committee:** if you have time, show it on *both* and point out
> the discovery module adapts automatically — that demonstrates portability.

---

## 2. Install the operating system

Boot the VM from the ISO and complete a normal OS install inside the VM.
Create a standard user account (e.g. `student`). Nothing special is needed.

**Checkpoint ✅** — you can log in to the desktop inside the VM.

---

## 3. Isolate the network (important for the narrative)

The project performs **no networking at all**, but isolating the VM is good lab
practice and a strong point to make on the day.

- **VirtualBox:** VM → **Settings → Network → Adapter 1** →
  set *Attached to:* **Host-only Adapter**, or untick **Enable Network Adapter**.
- **VMware:** VM → **Settings → Network Adapter** → choose **Host-only**, or
  untick **Connect at power on**.

Also, for the duration of the experiment, **do not** enable shared clipboard or
drag-and-drop *while files are being processed* (you may use a shared folder only
to copy the project in — step 5 — then disable it).

**Checkpoint ✅** — inside the VM, a browser cannot reach the internet.

> **Say to the committee:** "The VM is network-isolated. Even though the tool
> has no network code, this guarantees nothing can propagate off the machine."

---

## 4. Install Python inside the VM

- **Windows:** download Python **3.11+** from python.org. During install,
  tick **"Add Python to PATH"**. Verify:
  ```powershell
  python --version
  ```
- **Ubuntu:**
  ```bash
  sudo apt update && sudo apt install -y python3 python3-pip python3-venv
  python3 --version
  ```

**Checkpoint ✅** — `python --version` prints 3.11 or newer.

---

## 5. Copy the project into the VM

Use any **one** of these (no internet required):

1. **Shared folder** (easiest):
   - *VirtualBox:* Devices → Shared Folders → add your host project folder →
     mark **Auto-mount**. It appears inside the VM; copy it to the Desktop.
   - *VMware:* VM → Settings → Options → Shared Folders → Enable → add folder.
2. **Make an ISO** of the project folder on the host and mount it in the VM
   (fully offline, nothing to clean up).
3. **Drag-and-drop** (if guest additions/tools are installed): drag the
   `project_3` folder onto the VM desktop.

After copying, **turn the shared folder off again** so the experiment runs in a
truly closed environment.

Open a terminal **in the project folder** inside the VM:
```powershell
cd C:\Users\student\Desktop\project_3     # Windows
# or
cd ~/Desktop/project_3                      # Linux
```

**Checkpoint ✅** — `dir` / `ls` shows `src`, `recovery`, `config`, `tests`, `docs`.

---

## 6. Install the project dependencies

```powershell
python -m pip install -r requirements.txt
```
This installs `cryptography`, `PyYAML`, `rich`, `pytest`.

> **If the VM has no internet** (because you isolated it in step 3): either
> install the packages *before* isolating, or copy a wheels folder in and run
> `python -m pip install --no-index --find-links=.\wheels -r requirements.txt`.
> Simplest path: install deps first, **then** isolate the network.

**Checkpoint ✅** — no errors; `python -m pip list` shows the four packages.

---

## 7. Take the CLEAN snapshot (before running anything)

This is your recovery point and a key talking point.

- **VirtualBox:** Machine → **Take Snapshot…** → name it `clean-pre-experiment`.
- **VMware:** VM → Snapshot → **Take Snapshot…** → name it `clean-pre-experiment`.

**Checkpoint ✅** — the snapshot appears in the snapshots list.

> **Say to the committee:** "This is the pre-experiment snapshot. After the demo
> I can roll the entire VM back to this exact clean state in seconds."

---

## 8. Run the project and verify each module

Run these **in order**. Expected results are listed so you can confirm success.

| # | Command | What to confirm |
|---|---|---|
| 1 | `python -m pytest -q` | `8 passed` |
| 2 | `python -m src.cli setup` | "Generated 20 synthetic files"; a `lab_workspace\synthetic` folder appears |
| 3 | `python -m src.cli discover` | Table shows **this VM's** hostname, OS, user, drives |
| 4 | `python -m src.cli demo` | "20 encrypted, 0 skipped"; `demo_output\*.enc` files appear |
| 5 | `python -m src.cli events` | "Logged 8 mock security events" |
| 6 | `python -m recovery.recover` | **"20 recovered, 20 verified, 0 failed"** |
| 7 | `python -m src.cli dashboard` | `lab_workspace\dashboard.html` created |

**Prove the safety claims live (powerful for the committee):**

```powershell
# Originals still exist and are untouched:
dir lab_workspace\synthetic
# Encrypted copies are SEPARATE files:
dir lab_workspace\demo_output
# Recovered files match originals — see VERIFIED on every row:
type lab_workspace\recovered\recovery_report.json
# Keys are NEVER in the activity log (search returns nothing):
findstr "key_material" lab_workspace\logs\activity.jsonl
```

**Shortcut:** the entire pipeline in one command —
```powershell
python -m src.cli all
```

**Checkpoint ✅** — recovery reports `0 failed`; originals present; no key material
in logs.

---

## 9. Present it live (order that tells the best story)

1. **Open the slide deck** `docs\presentation.html` in a browser, press **F**
   for fullscreen. Walk slides 1–3 (problem + safety design).
2. **Switch to the terminal.** Run steps 1–6 from the table above, narrating with
   `docs\DEMO_SCRIPT.md` (it has the exact lines to say).
3. **Open the dashboard** `lab_workspace\dashboard.html` — show counts, the
   activity log, mock events, and the recovery result. Toggle dark mode.
4. **Prove safety** with the four commands in step 8.
5. **Finish on the deck** (results + "what it does NOT do" slides).
6. **Backup:** have `docs\presentation.pdf` and your screenshots ready in case
   anything misbehaves — see the fallback section in `DEMO_SCRIPT.md`.

> **One-line safety net:** if the live run breaks, say "let me show the captured
> run" and switch to screenshots/PDF. Never debug in front of the committee.

---

## 10. Reset the VM when finished

- **Restore the snapshot:** VirtualBox Snapshots → `clean-pre-experiment` →
  **Restore**; or VMware → Snapshot → Revert. The VM returns to its clean state.
- **Or just delete the workspace:** `Remove-Item -Recurse -Force lab_workspace`
  (everything the project creates lives only inside that one folder).

**Checkpoint ✅** — VM is back to the clean snapshot; no trace of the run remains.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `python` not found | Reinstall Python with "Add to PATH"; reopen the terminal |
| `pip install` fails offline | Install deps *before* isolating the network (step 6 note) |
| `ModuleNotFoundError: src` | Run commands from the **project root**, not from inside `src\` |
| Dashboard won't open | Drag `dashboard.html` onto any browser tab |
| Stale/odd results | `Remove-Item -Recurse -Force lab_workspace` then `python -m src.cli all` |
| Recovery shows failures | Re-run `setup` → `demo` → `recover` in order (the demo writes the session key the recovery tool needs) |

---

## Quick reference card (print this and keep it next to you)

```
SETUP (once):   python -m pip install -r requirements.txt
                <take snapshot "clean-pre-experiment">

TEST:           python -m pytest -q                 # 8 passed
DEMO:           python -m src.cli setup
                python -m src.cli discover
                python -m src.cli demo
                python -m src.cli events
                python -m recovery.recover          # 20 verified, 0 failed
                python -m src.cli dashboard
                <open lab_workspace\dashboard.html>

ALL-IN-ONE:     python -m src.cli all

RESET:          <restore snapshot>  OR  Remove-Item -Recurse -Force lab_workspace
```
