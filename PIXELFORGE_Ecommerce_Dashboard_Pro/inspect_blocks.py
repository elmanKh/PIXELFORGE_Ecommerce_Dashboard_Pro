import re
from pathlib import Path

root = Path(".")
source_path = root / "archive" / "original-concatenated-source.html"
html = source_path.read_text(encoding="utf-8", errors="replace")

blocks = re.findall(r"(?is)(?:<!doctype\s+html[^>]*>\s*)?<html\b.*?</html>", html)
if not blocks:
    parts = re.split(r"(?i)(?=<!doctype\s+html\b)", html)
    blocks = [p.strip() for p in parts if p.strip()]

print(f"Ümumi blok sayı: {len(blocks)}")
for i, b in enumerate(blocks):
    t = re.search(r"<title>(.*?)</title>", b, re.I | re.S)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", b, re.I | re.S)
    title_s = re.sub(r"\s+", " ", t.group(1)).strip() if t else "-"
    h1_s = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h1.group(1))).strip() if h1 else "-"
    print(f"Blok [{i:02d}] | TITLE: {title_s[:45]:45} | H1: {h1_s[:35]}")
