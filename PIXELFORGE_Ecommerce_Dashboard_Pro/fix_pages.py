import re
from pathlib import Path

root = Path(".")
source_path = root / "archive" / "original-concatenated-source.html"
html = source_path.read_text(encoding="utf-8", errors="replace")

blocks = re.findall(r"(?is)(?:<!doctype\s+html[^>]*>\s*)?<html\b.*?</html>", html)
if not blocks:
    parts = re.split(r"(?i)(?=<!doctype\s+html\b)", html)
    blocks = [p.strip() for p in parts if p.strip()]

# Başlıqdakı nömrə və ya açar sözə görə doğru hədəf fayl
keyword_map = [
    ("05", "dashboard", root / "index.html"),
    ("06", "analytics", root / "analytics.html"),
    ("07", "products", root / "products.html"),
    ("08", "orders", root / "orders.html"),
    ("09", "customers", root / "customers.html"),
    ("10", "finance", root / "finance.html"),
    ("11", "settings", root / "settings.html"),
    ("00", "cover", root / "styleguide" / "cover.html"),
    ("01", "foundations", root / "styleguide" / "foundations.html"),
    ("02", "design tokens", root / "styleguide" / "design-tokens.html"),
    ("03", "components", root / "styleguide" / "components.html"),
    ("04", "navigation", root / "styleguide" / "navigation-layout.html"),
    ("13", "prototypes", root / "styleguide" / "prototypes.html"),
    ("14", "documentation", root / "styleguide" / "documentation.html"),
]

def detect_target(block_text: str):
    t = re.search(r"<title>(.*?)</title>", block_text, re.I | re.S)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", block_text, re.I | re.S)
    sample = " ".join([
        t.group(1) if t else "",
        re.sub(r"<[^>]+>", " ", h1.group(1)) if h1 else "",
        block_text[:1500]
    ]).lower()
    sample = re.sub(r"\s+", " ", sample)

    for code, word, target_path in keyword_map:
        if re.search(rf"\b{re.escape(code)}\b", sample) or word in sample:
            return target_path
    return None

used_targets = set()
for idx, block in enumerate(blocks, start=1):
    target = detect_target(block)
    if target is None or target in used_targets:
        continue
    used_targets.add(target)

    prefix = "../" if target.parent.name == "styleguide" else ""
    cleaned = re.sub(r'(href|src)=["\'](?:\./|\.\./)?assets/', rf'\1="{prefix}assets/', block)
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
    print(f"[{idx:02d}] -> {target}")

print(f"Yerləşdirilən fayl sayı: {len(used_targets)} / {len(blocks)}")
