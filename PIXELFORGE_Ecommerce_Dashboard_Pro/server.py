from datetime import datetime
from functools import wraps
from pathlib import Path
import csv
import io
import json
import os
import tempfile

from flask import Flask, jsonify, request, send_from_directory, Response, session
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "store.json"

app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")
app.secret_key = os.environ.get("PIXELFORGE_SECRET_KEY", "dev-only-change-in-production")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

DEFAULT_ADMIN_USER = os.environ.get("PIXELFORGE_ADMIN_USER", "admin@pixelforge.az")
DEFAULT_ADMIN_PASS = os.environ.get("PIXELFORGE_ADMIN_PASSWORD", "PixelForge#2026")

PROTECTED_PAGES = {
    "index.html",
    "analytics.html",
    "products.html",
    "orders.html",
    "customers.html",
    "finance.html",
    "settings.html",
}

DEFAULT_STATE = {
    "users": [
        {
            "name": "PIXELFORGE Admin",
            "username": DEFAULT_ADMIN_USER,
            "password_hash": generate_password_hash(DEFAULT_ADMIN_PASS),
            "role": "admin",
        }
    ],
    "storefront_paused": False,
    "settings": {
        "store_name": "PIXELFORGE Flagship Store",
        "support_email": "support@pixelforge.az",
        "currency": "USD ($) - US Dollar",
        "timezone": "Asia/Baku (UTC+04:00)",
    },
    "products": [
        {"name": "Studio ANC Wireless Headphones", "sku": "SKU-AUD-104", "category": "Audio", "price": "$189.00", "stock": "84 units", "sales": "312 sold", "status": "In Stock"},
        {"name": "Aluminum Dual-Monitor Riser", "sku": "SKU-DSK-209", "category": "Desk Gear", "price": "$124.00", "stock": "9 units", "sales": "198 sold", "status": "Low Stock"},
        {"name": "11-in-1 Thunderbolt 4 Dock", "sku": "SKU-HUB-318", "category": "Accessories", "price": "$149.00", "stock": "52 units", "sales": "164 sold", "status": "In Stock"},
        {"name": "Mechanical Keycap Set - Slate", "sku": "SKU-DSK-412", "category": "Desk Gear", "price": "$59.00", "stock": "0 units", "sales": "141 sold", "status": "Out of Stock"},
    ],
    "customers": [
        {"initials": "AH", "name": "Aysel Huseynova", "email": "aysel.h@baku-mail.az", "segment": "VIP", "orders": "14 orders", "spend": "$2,480.00", "last_order": "Dec 04, 2026", "status": "Active"},
        {"initials": "MA", "name": "Murad Aliyev", "email": "murad.aliyev@techhub.az", "segment": "Repeat", "orders": "6 orders", "spend": "$894.50", "last_order": "Dec 04, 2026", "status": "Active"},
        {"initials": "NK", "name": "Nigar Karimova", "email": "nigar.k@studio.az", "segment": "VIP", "orders": "11 orders", "spend": "$1,920.00", "last_order": "Dec 04, 2026", "status": "Active"},
        {"initials": "RG", "name": "Rashad Guliyev", "email": "r.guliyev@mail.az", "segment": "At Risk", "orders": "2 orders", "spend": "$268.00", "last_order": "Oct 12, 2026", "status": "Inactive"},
    ],
    "orders": [
        {"id": "#PF-94821", "customer": "Aysel Huseynova", "channel": "Web Store", "total": "$248.00", "payment": "Visa ** 4821", "status": "Completed", "date": "Dec 04, 22:41"},
        {"id": "#PF-94820", "customer": "Murad Aliyev", "channel": "Mobile App", "total": "$89.50", "payment": "Apple Pay", "status": "In Transit", "date": "Dec 04, 21:18"},
        {"id": "#PF-94819", "customer": "Nigar Karimova", "channel": "Web Store", "total": "$412.00", "payment": "Mastercard ** 1094", "status": "Pending", "date": "Dec 04, 19:52"},
        {"id": "#PF-94818", "customer": "Rashad Guliyev", "channel": "Marketplace", "total": "$134.00", "payment": "Visa ** 7732", "status": "Refunded", "date": "Dec 04, 18:05"},
        {"id": "#PF-94817", "customer": "Kamran Hasanov", "channel": "Web Store", "total": "$189.00", "payment": "Visa ** 3319", "status": "Completed", "date": "Dec 04, 16:40"},
    ],
    "payouts": [
        {"ref": "PAY-2026-118", "type": "Weekly Bank Payout", "gross": "$29,400.00", "fee": "$0.00", "net": "$29,400.00", "status": "Settled", "date": "Dec 01, 2026"},
        {"ref": "STL-94821", "type": "Daily Card Batch", "gross": "$4,820.00", "fee": "-$135.92", "net": "$4,684.08", "status": "Pending", "date": "Dec 04, 2026"},
        {"ref": "RFD-94818", "type": "Customer Refund", "gross": "-$134.00", "fee": "$0.00", "net": "-$134.00", "status": "Debited", "date": "Dec 04, 2026"},
    ],
    "notifications": [
        "New high-value order #PF-94819 ($412.00) awaiting dispatch",
        "Weekly payout PAY-2026-118 settled to PASHA Bank OJSC",
        "3 SKUs dropped below 15 units threshold",
    ],
}


def is_authenticated() -> bool:
    return bool(session.get("user"))


def require_api_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not is_authenticated():
            return jsonify({"ok": False, "error": "Authentication required"}), 401
        return fn(*args, **kwargs)
    return wrapper


def save_state_atomic(state: dict) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=str(DATA_FILE.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, DATA_FILE)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def load_state() -> dict:
    if not DATA_FILE.exists():
        save_state_atomic(DEFAULT_STATE)
    state = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    changed = False
    for k, v in DEFAULT_STATE.items():
        if k not in state:
            state[k] = v
            changed = True
    if not state.get("users"):
        state["users"] = DEFAULT_STATE["users"]
        changed = True
    if changed:
        save_state_atomic(state)
    return state


@app.route("/login.html")
def login_page():
    if is_authenticated():
        return send_from_directory(BASE_DIR, "index.html")
    return send_from_directory(BASE_DIR, "login.html")


@app.route("/")
def root_index():
    if not is_authenticated():
        return send_from_directory(BASE_DIR, "login.html")
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/<path:filename>")
def protected_static_files(filename: str):
    if filename in PROTECTED_PAGES and not is_authenticated():
        return send_from_directory(BASE_DIR, "login.html")
    return send_from_directory(BASE_DIR, filename)


@app.route("/api/register", methods=["POST"])
def api_register():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "")).strip() or "Store Staff"
    username = str(payload.get("username", "")).strip().lower()
    password = str(payload.get("password", ""))

    if not username or not password:
        return jsonify({"ok": False, "error": "Email/Username və şifrə mütləqdir."}), 400
    if len(password) < 4:
        return jsonify({"ok": False, "error": "Şifrə ən azı 4 simvol olmalıdır."}), 400

    state = load_state()
    if any(u.get("username", "").lower() == username for u in state["users"]):
        return jsonify({"ok": False, "error": "Bu istifadəçi adı artıq qeydiyyatdan keçib."}), 409

    new_user = {
        "name": name,
        "username": username,
        "password_hash": generate_password_hash(password),
        "role": "admin",
    }
    state["users"].append(new_user)
    save_state_atomic(state)

    session.clear()
    session["user"] = username
    session["name"] = name
    session["role"] = "admin"
    session["login_at"] = datetime.now().isoformat()
    return jsonify({"ok": True, "user": username, "name": name, "role": "admin"})


@app.route("/api/login", methods=["POST"])
def api_login():
    payload = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip().lower()
    password = str(payload.get("password", ""))

    if not username or not password:
        return jsonify({"ok": False, "error": "Email/Username və şifrə daxil edin."}), 400

    state = load_state()
    matched = next((u for u in state["users"] if u.get("username", "").lower() == username), None)
    if not matched or not check_password_hash(matched.get("password_hash", ""), password):
        return jsonify({"ok": False, "error": "İstifadəçi adı və ya şifrə yanlışdır. Yeni hesab üçün Register bölməsindən qeydiyyatdan keçin."}), 401

    session.clear()
    session["user"] = matched["username"]
    session["name"] = matched.get("name", matched["username"])
    session["role"] = matched.get("role", "admin")
    session["login_at"] = datetime.now().isoformat()
    return jsonify({"ok": True, "user": session["user"], "name": session["name"], "role": session["role"]})


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"ok": True})


@app.route("/api/session", methods=["GET"])
def api_session():
    if not is_authenticated():
        return jsonify({"authenticated": False}), 401
    return jsonify({
        "authenticated": True,
        "user": session.get("user"),
        "name": session.get("name", session.get("user")),
        "role": session.get("role"),
    })


@app.route("/api/state", methods=["GET"])
@require_api_auth
def api_state():
    return jsonify(load_state())


@app.route("/api/products", methods=["POST"])
@require_api_auth
def api_create_product():
    state = load_state()
    payload = request.get_json(silent=True) or {}
    idx = 500 + len(state["products"])
    name = str(payload.get("name", "Studio USB-C Hub")).strip() or "Studio USB-C Hub"
    new_product = {
        "name": name,
        "sku": str(payload.get("sku", f"SKU-PRD-{idx}")).strip(),
        "category": str(payload.get("category", "Accessories")).strip(),
        "price": str(payload.get("price", "$79.00")).strip(),
        "stock": str(payload.get("stock", "25 units")).strip(),
        "sales": "0 sold",
        "status": "In Stock",
    }
    state["products"].insert(0, new_product)
    save_state_atomic(state)
    return jsonify({"ok": True, "product": new_product, "products": state["products"]})


@app.route("/api/customers", methods=["POST"])
@require_api_auth
def api_create_customer():
    state = load_state()
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "Ayan Mammadova")).strip() or "Ayan Mammadova"
    parts = [p[0].upper() for p in name.split() if p]
    initials = "".join(parts[:2]) or "PF"
    new_customer = {
        "initials": initials,
        "name": name,
        "email": str(payload.get("email", "ayan.m@pixelforge.az")).strip(),
        "segment": str(payload.get("segment", "VIP")).strip(),
        "orders": "1 order",
        "spend": str(payload.get("spend", "$145.00")).strip(),
        "last_order": datetime.now().strftime("%b %d, %Y"),
        "status": "Active",
    }
    state["customers"].insert(0, new_customer)
    save_state_atomic(state)
    return jsonify({"ok": True, "customer": new_customer, "customers": state["customers"]})


@app.route("/api/orders", methods=["POST"])
@require_api_auth
def api_create_order():
    state = load_state()
    payload = request.get_json(silent=True) or {}
    next_num = 94822 + len(state["orders"])
    new_order = {
        "id": f"#PF-{next_num}",
        "customer": str(payload.get("customer", "Fidan Huseynova")).strip() or "Fidan Huseynova",
        "channel": str(payload.get("channel", "Web Store")).strip(),
        "total": str(payload.get("total", "$195.00")).strip(),
        "payment": str(payload.get("payment", "Visa ** 8840")).strip(),
        "status": "Pending",
        "date": datetime.now().strftime("%b %d, %H:%M"),
    }
    state["orders"].insert(0, new_order)
    save_state_atomic(state)
    return jsonify({"ok": True, "order": new_order, "orders": state["orders"]})


@app.route("/api/payout", methods=["POST"])
@require_api_auth
def api_payout():
    state = load_state()
    ref_num = 119 + len(state["payouts"])
    entry = {
        "ref": f"PAY-2026-{ref_num}",
        "type": "Instant Bank Transfer",
        "gross": "$12,500.00",
        "fee": "-$62.50",
        "net": "$12,437.50",
        "status": "Settled",
        "date": datetime.now().strftime("%b %d, %Y"),
    }
    state["payouts"].insert(0, entry)
    save_state_atomic(state)
    return jsonify({"ok": True, "payout": entry, "payouts": state["payouts"]})


@app.route("/api/settings", methods=["POST"])
@require_api_auth
def api_settings():
    state = load_state()
    payload = request.get_json(silent=True) or {}
    state["settings"].update({k: v for k, v in payload.items() if v})
    save_state_atomic(state)
    return jsonify({"ok": True, "settings": state["settings"]})


@app.route("/api/storefront/toggle", methods=["POST"])
@require_api_auth
def api_toggle_storefront():
    state = load_state()
    state["storefront_paused"] = not state.get("storefront_paused", False)
    save_state_atomic(state)
    return jsonify({"ok": True, "storefront_paused": state["storefront_paused"]})


@app.route("/api/export", methods=["GET"])
@require_api_auth
def api_export():
    state = load_state()
    scope = request.args.get("scope", "orders").lower()
    output = io.StringIO()
    writer = csv.writer(output)
    if "finance" in scope:
        writer.writerow(["Reference", "Type", "Gross", "Fee", "Net Amount", "Status", "Date"])
        for p in state["payouts"]:
            writer.writerow([p["ref"], p["type"], p["gross"], p["fee"], p["net"], p["status"], p["date"]])
        filename = "pixelforge_finance_report.csv"
    elif "product" in scope:
        writer.writerow(["Product", "SKU", "Category", "Price", "Stock", "30D Sales", "Status"])
        for pr in state["products"]:
            writer.writerow([pr["name"], pr["sku"], pr["category"], pr["price"], pr["stock"], pr["sales"], pr["status"]])
        filename = "pixelforge_products_report.csv"
    elif "customer" in scope:
        writer.writerow(["Customer", "Email", "Segment", "Orders", "Lifetime Spend", "Last Order", "Status"])
        for c in state["customers"]:
            writer.writerow([c["name"], c["email"], c["segment"], c["orders"], c["spend"], c["last_order"], c["status"]])
        filename = "pixelforge_customers_report.csv"
    else:
        writer.writerow(["Order ID", "Customer", "Channel", "Total", "Payment", "Fulfillment", "Date"])
        for o in state["orders"]:
            writer.writerow([o["id"], o["customer"], o["channel"], o["total"], o["payment"], o["status"], o["date"]])
        filename = "pixelforge_orders_report.csv"

    csv_with_bom = "\ufeff" + output.getvalue()
    return Response(
        csv_with_bom,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


if __name__ == "__main__":
    load_state()
    debug_mode = os.environ.get("PIXELFORGE_DEBUG", "false").lower() == "true"
    port = int(os.environ.get("PORT", 5000))
    print(f"PIXELFORGE Backend started: http://0.0.0.0:{port} (debug={debug_mode})")
    app.run(host="0.0.0.0", port=port, debug=debug_mode)