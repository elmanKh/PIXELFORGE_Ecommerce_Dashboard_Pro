import re
from pathlib import Path

root = Path(".")
source_path = root / "archive" / "original-concatenated-source.html"
html = source_path.read_text(encoding="utf-8", errors="replace")

blocks = re.findall(r"(?is)(?:<!doctype\s+html[^>]*>\s*)?<html\b.*?</html>", html)
if not blocks:
    parts = re.split(r"(?i)(?=<!doctype\s+html\b)", html)
    blocks = [p.strip() for p in parts if p.strip()]

if len(blocks) != 14:
    raise RuntimeError(f"Gözlənilən 14 blok əvəzinə {len(blocks)} blok tapıldı!")

# Dəqiq indeks -> hədəf fayl xəritəsi
index_map = {
    0: root / "orders.html",
    1: root / "styleguide" / "cover.html",
    2: root / "styleguide" / "foundations.html",
    3: root / "styleguide" / "navigation-layout.html",
    4: root / "index.html",
    5: root / "analytics.html",
    6: root / "products.html",
    7: root / "customers.html",
    8: root / "finance.html",
    9: root / "settings.html",
    10: root / "styleguide" / "design-tokens.html",
    11: root / "styleguide" / "components.html",
    12: root / "styleguide" / "prototypes.html",
    13: root / "styleguide" / "documentation.html",
}

for idx, target in sorted(index_map.items()):
    block = blocks[idx]
    is_sub = target.parent.name == "styleguide"
    prefix = "../" if is_sub else ""

    cleaned = block
    # assets/ yollarını qovluq səviyyəsinə görə düzəldirik
    cleaned = re.sub(r'(href|src)=["\'](?:\./|\.\./)?assets/', rf'\1="{prefix}assets/', cleaned)

    # Ortak CSS / Tailwind config / App JS qoşulmasını təmin edirik
    if f"{prefix}assets/css/styles.css" not in cleaned:
        cleaned = re.sub(
            r"(</head\s*>)",
            f'  <link rel="stylesheet" href="{prefix}assets/css/styles.css" />\n'
            f'  <script src="{prefix}assets/js/tailwind-config.js"></script>\n'
            f'  <script src="{prefix}assets/js/app.js" defer></script>\n\\1',
            cleaned,
            count=1,
            flags=re.IGNORECASE,
        )

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(cleaned, encoding="utf-8")
    t = re.search(r"<title>(.*?)</title>", cleaned, re.I | re.S)
    title_clean = re.sub(r"\s+", " ", t.group(1)).strip() if t else "-"
    print(f"[Blok {idx:02d}] -> {str(target):34} | {title_clean}")
