"""On-screen encryption notice (academic ransom-note demonstration).

After the demo encrypts the synthetic samples, this module produces the
"notice" a defender would see — mirroring how real ransomware drops a note
and shows a message — but it is explicitly a SIMULATION:

  * It contains NO real payment demand, wallet address, threat, or deadline.
  * It only ever writes inside the sandbox workspace.
  * It points to the free, built-in recovery utility.
  * It does not lock the screen, persist, or take over the machine.

Its purpose is purely to demonstrate the *behaviour and format* for the
evaluation, safely.
"""

from __future__ import annotations

from pathlib import Path

from src.common.config import LabConfig
from src.common.logutil import utc_timestamp
from src.common.paths import SandboxGuard

NOTICE_FILENAME = "README_RECOVERY_NOTICE.txt"
NOTICE_HTML = "notice.html"


def build_notice_text(config: LabConfig, file_count: int) -> str:
    ext = config.demo.output_extension
    return f"""\
================= ACADEMIC RANSOMWARE SIMULATION =================
             ***  THIS IS A CONTROLLED COLLEGE DEMO  ***

Your SYNTHETIC demonstration files have been encrypted as part of an
isolated laboratory exercise. This is NOT a real attack.

  Campaign / Experiment ID : {config.demo.campaign_id} / {config.experiment_id}
  Files affected           : {file_count} synthetic sample(s) only
  Encryption algorithm     : {config.demo.algorithm}
  Encrypted extension      : {ext}
  Timestamp                : {utc_timestamp()}

[SIMULATED] In a real incident, a ransom note would demand payment here.
This exercise contains NO payment demand, NO wallet address, and NO threat.

HOW TO RECOVER YOUR FILES (free and built in):
  Run the recovery utility ->   python -m recovery.recover
  Every file is restored and verified with a SHA-256 checksum.

No personal files, system files, or real backups were touched.
All original synthetic files remain preserved in the workspace.

{config.demo.completion_message}
=================================================================
"""


def write_notice_file(config: LabConfig, guard: SandboxGuard, file_count: int) -> Path:
    """Drop the mock notice file inside the sandbox (demo_output/)."""
    text = build_notice_text(config, file_count)
    path = guard.resolve(guard.demo_output / NOTICE_FILENAME)
    path.write_text(text, encoding="utf-8")
    return path


def write_notice_html(config: LabConfig, guard: SandboxGuard, file_count: int) -> Path:
    """Write a full-screen-style HTML notice for the live demonstration.

    Opens in a browser tab (closable at any time). Mimics the look of a
    ransom screen for teaching purposes, with a persistent SIMULATION banner.
    """
    ext = config.demo.output_extension
    html = _HTML_TEMPLATE.format(
        campaign=config.demo.campaign_id,
        experiment=config.experiment_id,
        count=file_count,
        algorithm=config.demo.algorithm,
        ext=ext,
        ts=utc_timestamp(),
        completion=config.demo.completion_message,
    )
    path = guard.resolve(guard.workspace / NOTICE_HTML)
    path.write_text(html, encoding="utf-8")
    return path


_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Encryption Notice (SIMULATION)</title>
<style>
  *{{box-sizing:border-box}}
  body{{margin:0;min-height:100vh;background:#140000;color:#f3dede;
    font-family:system-ui,-apple-system,"Segoe UI",sans-serif;
    display:flex;flex-direction:column;align-items:center;justify-content:center;padding:40px;}}
  .banner{{position:fixed;top:0;left:0;right:0;background:#fbb315;color:#0b0b0b;
    text-align:center;font-weight:700;padding:10px;letter-spacing:.05em;font-size:15px;}}
  .card{{max-width:760px;width:100%;background:#1c0a0a;border:2px solid #dc3c3d;
    border-radius:14px;padding:34px 40px;margin-top:40px;box-shadow:0 0 40px rgba(220,60,61,.25);}}
  h1{{color:#ff6b6b;font-size:30px;margin:0 0 6px;}}
  .lead{{color:#f3dede;font-size:16px;line-height:1.5;}}
  table{{width:100%;margin:22px 0;border-collapse:collapse;font-size:14.5px;}}
  td{{padding:7px 10px;border-bottom:1px solid #3a1a1a;}}
  td.k{{color:#c99;width:46%;}} td.v{{color:#ffd9d9;font-variant-numeric:tabular-nums;}}
  .sim{{background:#2a1500;border:1px dashed #fbb315;color:#ffd98a;border-radius:8px;
    padding:12px 16px;margin:18px 0;font-size:14px;}}
  .recover{{background:#042410;border:1px solid #0aac23;color:#b8f5c4;border-radius:8px;
    padding:16px 18px;margin-top:18px;}}
  .recover code{{background:#00160a;border:1px solid #0aac23;border-radius:5px;
    padding:3px 8px;font-family:Consolas,monospace;color:#9effb4;}}
  .foot{{color:#a88;font-size:13px;margin-top:18px;}}
</style></head>
<body>
  <div class="banner">ACADEMIC SIMULATION — NOT A REAL ATTACK — FILES ARE SYNTHETIC &amp; FULLY RECOVERABLE</div>
  <div class="card">
    <h1>&#128274; Your files have been encrypted</h1>
    <p class="lead">This is a controlled college laboratory demonstration. Only
    application-generated <b>synthetic</b> sample files were encrypted, inside an
    isolated sandbox. No personal or system files were touched.</p>
    <table>
      <tr><td class="k">Campaign / Experiment ID</td><td class="v">{campaign} / {experiment}</td></tr>
      <tr><td class="k">Files affected</td><td class="v">{count} synthetic sample(s)</td></tr>
      <tr><td class="k">Encryption algorithm</td><td class="v">{algorithm}</td></tr>
      <tr><td class="k">Encrypted extension</td><td class="v">{ext}</td></tr>
      <tr><td class="k">Timestamp</td><td class="v">{ts}</td></tr>
    </table>
    <div class="sim">[SIMULATED] In a real incident a ransom note would demand payment
    at this point. This exercise contains <b>no payment demand, no wallet address,
    and no threat</b>.</div>
    <div class="recover">
      <b>&#9989; How to recover (free, built in):</b><br>
      Run the recovery utility &rarr; <code>python -m recovery.recover</code><br>
      Every file is restored and verified with a SHA-256 checksum.
    </div>
    <p class="foot">{completion}</p>
  </div>
</body></html>
"""
