document.addEventListener("DOMContentLoaded", async () => {
  const isHttp = window.location.protocol.startsWith("http");

  function showToast(message, type = "info") {
    let container = document.getElementById("pf-toast-box");
    if (!container) {
      container = document.createElement("div");
      container.id = "pf-toast-box";
      document.body.appendChild(container);
    }
    container.setAttribute(
      "style",
      "position:fixed !important;top:76px !important;right:24px !important;bottom:auto !important;left:auto !important;z-index:2147483647 !important;display:flex !important;flex-direction:column !important;align-items:flex-end !important;gap:8px !important;width:320px !important;max-width:90vw !important;height:auto !important;max-height:240px !important;margin:0 !important;padding:0 !important;background:transparent !important;border:none !important;box-shadow:none !important;box-sizing:border-box !important;pointer-events:none !important;"
    );

    const colors = { success: "#16A34A", danger: "#DC2626", warning: "#D97706", info: "#2563EB" };
    const toast = document.createElement("div");
    toast.setAttribute(
      "style",
      "position:relative !important;top:auto !important;bottom:auto !important;left:auto !important;right:auto !important;background:#0F172A !important;color:#FFFFFF !important;padding:12px 14px !important;border-radius:10px !important;border-left:4px solid " +
        (colors[type] || colors.info) +
        " !important;box-shadow:0 10px 24px rgba(15,23,42,0.22) !important;font-size:13px !important;line-height:1.4 !important;width:320px !important;max-width:100% !important;height:auto !important;min-height:0 !important;max-height:76px !important;box-sizing:border-box !important;white-space:normal !important;word-break:break-word !important;overflow:hidden !important;pointer-events:auto !important;"
    );
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 3500);
  }

  const statusMap = {
    "settled": "status-settled",
    "completed": "status-completed",
    "in stock": "status-in-stock",
    "active": "status-in-stock",
    "pending": "status-pending",
    "low stock": "status-low-stock",
    "in transit": "status-in-transit",
    "debited": "status-debited",
    "refunded": "status-refunded",
    "out of stock": "status-out-of-stock",
    "inactive": "status-out-of-stock"
  };

  function paintStatuses() {
    document.querySelectorAll("table tbody td").forEach((td) => {
      const txt = (td.textContent || "").trim().toLowerCase();
      if (statusMap[txt] && !td.querySelector("span[class*=\"status-\"]")) {
        td.innerHTML = "<span class=\"" + statusMap[txt] + "\">" + td.textContent.trim() + "</span>";
      }
    });
  }
  paintStatuses();

  document.querySelectorAll("svg rect").forEach((rect, idx) => {
    const h = parseFloat(rect.getAttribute("height") || "0");
    const w = parseFloat(rect.getAttribute("width") || "0");
    if (h > 12 && w >= 6 && w <= 80) {
      rect.setAttribute("fill", idx % 2 === 0 ? "#0284C7" : "#1D4ED8");
    }
  });

  let appState = null;
  if (isHttp) {
    try {
      const res = await fetch("/api/state");
      if (res.ok) appState = await res.json();
    } catch (_) {}
  }

  document.querySelectorAll("button").forEach((btn) => {
    const label = (btn.textContent || "").trim().toLowerCase();
    const aria = (btn.getAttribute("aria-label") || "").toLowerCase();

    if (label.includes("export report")) {
      btn.addEventListener("click", () => {
        const path = window.location.pathname.toLowerCase();
        let scope = "orders";
        if (path.includes("finance")) scope = "finance";
        else if (path.includes("product")) scope = "products";
        else if (path.includes("customer")) scope = "customers";
        if (isHttp) {
          window.location.href = "/api/export?scope=" + scope;
          showToast("CSV hesabat yuklenir...", "success");
        }
      });
    }

    if (label.includes("add product")) {
      btn.addEventListener("click", async () => {
        const name = prompt("Mehsulun adi:", "Wireless Mechanical Keyboard");
        if (!name) return;
        const category = prompt("Kateqoriya:", "Desk Gear") || "Desk Gear";
        const price = prompt("Qiymet:", "$119.00") || "$119.00";
        const stock = prompt("Stok:", "30 units") || "30 units";
        const sku = "SKU-PRD-" + Math.floor(500 + Math.random() * 499);
        let item = { name, sku, category, price, stock, sales: "0 sold", status: "In Stock" };
        if (isHttp) {
          const res = await fetch("/api/products", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(item) });
          const data = await res.json();
          if (data.product) item = data.product;
        }
        const tbody = document.querySelector("table tbody");
        if (tbody) {
          const tr = document.createElement("tr");
          tr.innerHTML = "<td><div>" + item.name + "</div><div style=\"font-size:12px;color:#64748B;\">" + item.sku + "</div></td><td>" + item.category + "</td><td>" + item.price + "</td><td>" + item.stock + "</td><td>" + item.sales + "</td><td>" + item.status + "</td><td style=\"text-align:right\">...</td>";
          tbody.prepend(tr);
          paintStatuses();
        }
        showToast("Mehsul elave edildi: " + item.name, "success");
      });
    }

    if (label.includes("add customer")) {
      btn.addEventListener("click", async () => {
        const name = prompt("Musterinin adi:", "Ayan Mammadova");
        if (!name) return;
        const email = prompt("E-poct:", "ayan.m@pixelforge.az") || "ayan.m@pixelforge.az";
        const segment = prompt("Seqment:", "VIP") || "VIP";
        const spend = prompt("Meblegh:", "$145.00") || "$145.00";
        const initials = name.trim().split(/\s+/).map((w) => w[0] ? w[0].toUpperCase() : "").slice(0, 2).join("") || "PF";
        let cust = { initials, name, email, segment, orders: "1 order", spend, last_order: "Dec 06, 2026", status: "Active" };
        if (isHttp) {
          const res = await fetch("/api/customers", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cust) });
          const data = await res.json();
          if (data.customer) cust = data.customer;
        }
        const tbody = document.querySelector("table tbody");
        if (tbody) {
          const tr = document.createElement("tr");
          tr.innerHTML = "<td><span style=\"display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:9999px;background:#EFF6FF;color:#1D4ED8;font-weight:600;margin-right:8px;\">" + cust.initials + "</span><strong>" + cust.name + "</strong> <span style=\"color:#64748B;font-size:12px;\">" + cust.email + "</span></td><td>" + cust.segment + "</td><td>" + cust.orders + "</td><td>" + cust.spend + "</td><td>" + cust.last_order + "</td><td>" + cust.status + "</td>";
          tbody.prepend(tr);
          paintStatuses();
        }
        showToast("Musteri elave edildi: " + cust.name, "success");
      });
    }

    if (label.includes("pause storefront") || label.includes("resume storefront")) {
      btn.classList.add("pf-danger-btn");
      const box = btn.closest("div");
      if (box) box.classList.add("pf-danger-zone");
      if (appState && appState.storefront_paused) {
        btn.textContent = "Resume Storefront Checkout";
      }
      btn.addEventListener("click", async () => {
        let paused = !btn.textContent.toLowerCase().includes("resume");
        if (isHttp) {
          const res = await fetch("/api/storefront/toggle", { method: "POST" });
          const data = await res.json();
          paused = data.storefront_paused;
        }
        btn.textContent = paused ? "Resume Storefront Checkout" : "Pause Storefront Checkout";
        showToast(paused ? "Magaza odenisleri dayandirildi!" : "Magaza odenisleri aktivdir.", paused ? "danger" : "success");
      });
    }

    if (label.includes("create order")) {
      btn.addEventListener("click", async () => {
        const customer = prompt("Musteri adi:", "Fidan Huseynova");
        if (!customer) return;
        const total = prompt("Meblegh:", "$195.00") || "$195.00";
        if (isHttp) {
          const res = await fetch("/api/orders", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ customer, total }) });
          const data = await res.json();
          const tbody = document.querySelector("table tbody");
          if (tbody && data.order) {
            const tr = document.createElement("tr");
            tr.innerHTML = "<td>" + data.order.id + "</td><td>" + data.order.customer + "</td><td>" + data.order.channel + "</td><td>" + data.order.total + "</td><td>" + data.order.payment + "</td><td>" + data.order.status + "</td><td style=\"text-align:right\">" + data.order.date + "</td>";
            tbody.prepend(tr);
            paintStatuses();
          }
        }
        showToast("Yeni sifaris: " + customer + " (" + total + ")", "success");
      });
    }

    if (label.includes("instant payout")) {
      btn.addEventListener("click", async () => {
        if (isHttp) {
          const res = await fetch("/api/payout", { method: "POST" });
          const data = await res.json();
          const tbody = document.querySelector("table tbody");
          if (tbody && data.payout) {
            const tr = document.createElement("tr");
            tr.innerHTML = "<td>" + data.payout.ref + "</td><td>" + data.payout.type + "</td><td>" + data.payout.gross + "</td><td>" + data.payout.fee + "</td><td>" + data.payout.net + "</td><td>" + data.payout.status + "</td><td style=\"text-align:right\">" + data.payout.date + "</td>";
            tbody.prepend(tr);
            paintStatuses();
          }
        }
        showToast("Ani bank kocurmesi icra olundu!", "success");
      });
    }

    if (label.includes("save store settings")) {
      btn.addEventListener("click", async () => {
        const inputs = document.querySelectorAll("main input[type=\"text\"], main input[type=\"email\"]");
        const store_name = inputs[0] ? inputs[0].value : "";
        const support_email = inputs[1] ? inputs[1].value : "";
        if (isHttp) {
          await fetch("/api/settings", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ store_name, support_email }) });
        }
        showToast("Parametrler yadda saxlanildi!", "success");
      });
    }

    if (aria.includes("notification")) {
      btn.addEventListener("click", () => {
        showToast("3 yeni bildiris aktivdir.", "info");
      });
    }
  });

  const searchInput = document.querySelector("input[type=\"search\"]");
  if (searchInput) {
    searchInput.addEventListener("input", (e) => {
      const q = e.target.value.trim().toLowerCase();
      document.querySelectorAll("table tbody tr").forEach((row) => {
        row.style.display = (row.textContent || "").toLowerCase().includes(q) ? "" : "none";
      });
    });
  }

  document.querySelectorAll("section button").forEach((tabBtn) => {
    const t = (tabBtn.textContent || "").trim().toLowerCase();
    if (["all orders", "pending", "in transit", "completed", "refunded"].some((k) => t.startsWith(k))) {
      tabBtn.addEventListener("click", () => {
        const key = t.split("(")[0].trim();
        document.querySelectorAll("table tbody tr").forEach((row) => {
          row.style.display = (key === "all orders" || (row.textContent || "").toLowerCase().includes(key)) ? "" : "none";
        });
      });
    }
  });
});