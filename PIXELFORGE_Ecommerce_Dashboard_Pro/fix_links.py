import re
from pathlib import Path

root = Path(".")

root_pages = [
    root / "index.html",
    root / "analytics.html",
    root / "products.html",
    root / "orders.html",
    root / "customers.html",
    root / "finance.html",
    root / "settings.html",
]

guide_pages = sorted((root / "styleguide").glob("*.html"))
all_pages = [p for p in (root_pages + guide_pages) if p.exists()]

route_map = {
    "dashboard": "index.html",
    "index": "index.html",
    "home": "index.html",
    "analytics": "analytics.html",
    "products": "products.html",
    "orders": "orders.html",
    "customers": "customers.html",
    "finance": "finance.html",
    "settings": "settings.html",
}

for page in all_pages:
    is_guide = page.parent.name == "styleguide"
    prefix = "../" if is_guide else ""
    html = page.read_text(encoding="utf-8", errors="replace")

    def repl_link(match):
        anchor = match.group(1).strip().lower()
        if anchor in route_map:
            return f'href="{prefix}{route_map[anchor]}"'
        return match.group(0)

    updated = re.sub(r'href=["\']#([a-zA-Z0-9_-]+)["\']', repl_link, html)
    # Əgər styleguide içində kök səhifələrə birbaşa linklər varsa, ../ əlavə edirik
    if is_guide:
        for target_name in route_map.values():
            updated = re.sub(
                rf'href=["\'](?!\.\./|https?://|#)({re.escape(target_name)})["\']',
                rf'href="../\1"',
                updated,
            )

    page.write_text(updated, encoding="utf-8")
    print(f"Yeniləndi -> {page}")

print(f"Cəmi {len(all_pages)} səhifənin linkləri yoxlanıldı və yeniləndi.")
