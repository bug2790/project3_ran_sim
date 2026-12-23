"""Convert a Markdown document to a styled, print-ready PDF.

Renders the Markdown to a self-contained, light-themed HTML page (good for
printing), then uses a headless Chrome/Edge to produce the PDF. No internet
required beyond the browser already installed on the machine.

Usage:
    python tools/md_to_pdf.py docs/VM_TESTING_GUIDE.md
    python tools/md_to_pdf.py docs/VM_TESTING_GUIDE.md -o docs/guide.pdf
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from markdown_it import MarkdownIt

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

CSS = """
  :root{ --ink:#191919; --ink2:#555; --accent:#1757ac; --line:#e2e2e2;
         --surface:#f6f8fa; --warnbg:#fff4e5; --warnbd:#f0a500; }
  *{box-sizing:border-box}
  body{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);
    max-width:800px;margin:0 auto;padding:36px 44px;line-height:1.55;font-size:13.5px;}
  h1{font-size:26px;border-bottom:3px solid var(--accent);padding-bottom:8px;margin-top:0;}
  h2{font-size:19px;margin-top:28px;color:var(--accent);border-bottom:1px solid var(--line);padding-bottom:5px;}
  h3{font-size:15px;margin-top:18px;}
  code{background:var(--surface);border:1px solid var(--line);border-radius:4px;
    padding:1px 5px;font-family:"Cascadia Code",Consolas,monospace;font-size:.88em;}
  pre{background:var(--surface);border:1px solid var(--line);border-radius:8px;
    padding:14px 16px;overflow:auto;font-size:12px;line-height:1.5;}
  pre code{background:none;border:none;padding:0;}
  table{border-collapse:collapse;width:100%;margin:14px 0;font-size:12.5px;}
  th,td{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top;}
  th{background:var(--surface);}
  blockquote{background:var(--warnbg);border-left:5px solid var(--warnbd);
    margin:16px 0;padding:10px 18px;border-radius:0 6px 6px 0;}
  blockquote h2,blockquote h3{color:#8a5a00;border:none;margin-top:4px;}
  hr{border:none;border-top:1px solid var(--line);margin:24px 0;}
  a{color:var(--accent);}
  ul,ol{padding-left:1.4em;}
  @page{ size:A4; margin:14mm; }
  @media print{ body{max-width:none;padding:0;} pre,blockquote,table{page-break-inside:avoid;} }
"""


def find_browser() -> str | None:
    for c in CHROME_CANDIDATES:
        if os.path.exists(c):
            return c
    return shutil.which("chrome") or shutil.which("msedge")


def md_to_html(md_path: Path) -> str:
    text = md_path.read_text(encoding="utf-8")
    md = MarkdownIt("commonmark").enable("table").enable("strikethrough")
    body = md.render(text)
    return (
        f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        f"<title>{md_path.stem}</title><style>{CSS}</style></head>"
        f"<body>{body}</body></html>"
    )


def html_to_pdf(html_path: Path, pdf_path: Path, browser: str) -> None:
    profile = Path(tempfile.gettempdir()) / "md2pdf_profile"
    args = [
        browser, "--headless=new", "--disable-gpu", "--no-sandbox",
        f"--user-data-dir={profile}", "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}", html_path.as_uri(),
    ]
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> int:
    ap = argparse.ArgumentParser(description="Markdown -> styled PDF")
    ap.add_argument("markdown", help="Path to the .md file")
    ap.add_argument("-o", "--output", help="Output PDF path (default: same name .pdf)")
    args = ap.parse_args()

    md_path = Path(args.markdown).resolve()
    if not md_path.exists():
        print(f"Not found: {md_path}")
        return 1

    pdf_path = Path(args.output).resolve() if args.output else md_path.with_suffix(".pdf")

    browser = find_browser()
    if not browser:
        print("No Chrome/Edge found. Install one, or print the HTML manually.")
        return 2

    html = md_to_html(md_path)
    html_path = md_path.with_suffix(".print.html")
    html_path.write_text(html, encoding="utf-8")
    try:
        html_to_pdf(html_path, pdf_path, browser)
    finally:
        html_path.unlink(missing_ok=True)

    if pdf_path.exists():
        print(f"PDF created: {pdf_path} ({pdf_path.stat().st_size:,} bytes)")
        return 0
    print("PDF was not created.")
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
