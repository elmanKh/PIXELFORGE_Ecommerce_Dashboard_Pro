import re
from pathlib import Path

root = Path(".")
source_path = root / "archive" / "original-concatenated-source.html"

if not source_path.exists():
    raise FileNotFoundError(f"Tapılmadı: {source_path}")

html = source_path.read_text(encoding="utf-8", errors="replace")

blocks = re.findall(r"(?is)(?:<!doctype\s+html[^>]*>\s*)?<html\b.*?</html>", html)
if not blocks:
    parts = re.split(r"(?i)(?=<!doctype\s+html\b)", html)
    blocks = [p.strip() for p in parts if p.strip()]

targets = [
    root / "index.html",
    root / "analytics.html",
    root / "products.html",
    root / "orders.html",
    root / "customers.html",
    root / "finance.html",
    root / "settings.html",
    root / "styleguide" / "cover.html",
    root / "styleguide" / "foundations.html",
    root / "styleguide" / "design-tokens.html",
    root / "styleguide" / "components.html",
    root / "styleguide" / "navigation-layout.html",
    root / "styleguide" / "prototypes.html",
    root / "styleguide" / "documentation.html",
]

print(f"Tapılan HTML bloklarının sayı: {len(blocks)}")

for idx, (target, block) in enumerate(zip(targets, blocks), start=1):
    is_sub = target.parent.name == "styleguide"
    prefix = "../" if is_sub else ""

    cleaned = block
    cleaned = re.sub(r'(href|src)=["\'](?:\./|\.\./)?assets/', rf'\1="{prefix}assets/', cleaned)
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
    print(f"[{idx:02d}] Yazıldı -> {target} ({len(cleaned)} simvol)")
