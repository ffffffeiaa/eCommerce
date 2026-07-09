const tokenKey = "ecom_access_token";

const loginView = document.querySelector("#loginView");
const homeView = document.querySelector("#homeView");
const loginForm = document.querySelector("#loginForm");
const loginMessage = document.querySelector("#loginMessage");
const homeMessage = document.querySelector("#homeMessage");
const productGrid = document.querySelector("#productGrid");
const welcomeTitle = document.querySelector("#welcomeTitle");
const userMeta = document.querySelector("#userMeta");
const sourceMeta = document.querySelector("#sourceMeta");
const inventoryMeta = document.querySelector("#inventoryMeta");


document.querySelectorAll("[data-demo]").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelector("#username").value = button.dataset.demo;
    document.querySelector("#password").value = "123456";
  });
});

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  setLoginMessage("正在登录...", false);
  const formData = new FormData(loginForm);
  try {
    const payload = {
      username: String(formData.get("username") || "").trim(),
      password: String(formData.get("password") || ""),
    };
    const data = await apiFetch("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    localStorage.setItem(tokenKey, data.access_token);
    showHome(data.user);
    await loadRecommendations();
  } catch (error) {
    setLoginMessage(error.message || "登录失败", true);
  }
});

document.querySelector("#logoutButton").addEventListener("click", () => {
  localStorage.removeItem(tokenKey);
  showLogin();
});

document.querySelector("#refreshButton").addEventListener("click", loadRecommendations);

bootstrap();

async function bootstrap() {
  const token = localStorage.getItem(tokenKey);
  if (!token) {
    showLogin();
    return;
  }
  try {
    const user = await apiFetch("/api/v1/auth/me");
    showHome(user);
    await loadRecommendations();
  } catch {
    localStorage.removeItem(tokenKey);
    showLogin();
  }
}

async function loadRecommendations() {
  setHomeMessage("正在生成首页推荐...", false);
  productGrid.innerHTML = "";
  try {
    const data = await apiFetch("/api/v1/me/recommendations?num_items=6");
    renderRecommendations(data);
  } catch (error) {
    setHomeMessage(error.message || "推荐加载失败", true);
  }
}

function renderRecommendations(data) {
  const recData = data.agent_results?.product_rec?.data || {};
  const inv = data.agent_results?.inventory || {};
  sourceMeta.textContent = recData.recall_source || "mysql";
  inventoryMeta.textContent = `${inv.data?.available_count ?? "-"} / ${inv.data?.total_checked ?? "-"} 可售`;

  const copies = new Map((data.marketing_copies || []).map((item) => [item.product_id, item.copy]));
  productGrid.innerHTML = "";
  for (const product of data.products || []) {
    productGrid.appendChild(productCard(product, copies.get(product.product_id)));
  }
  setHomeMessage(`已生成 ${data.products.length} 个推荐商品，用时 ${Math.round(data.total_latency_ms)}ms`, false);
}

function productCard(product, copy) {
  const card = document.createElement("article");
  card.className = "product-card";
  const tags = (product.tags || []).slice(0, 3).map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`).join("");
  card.innerHTML = `
    <div class="product-media">${escapeHtml(product.category.slice(0, 2) || "品")}</div>
    <div>
      <div class="product-title">${escapeHtml(product.name)}</div>
      <div class="product-meta">${escapeHtml(product.brand || "精选品牌")} · ${escapeHtml(product.category)}</div>
    </div>
    <div class="price-line">
      <span class="price">¥${Number(product.price).toLocaleString("zh-CN")}</span>
      <span class="stock">库存 ${product.stock}</span>
    </div>
    <div class="tag-row">${tags}</div>
    <div class="copy">${escapeHtml(copy || product.description || "根据你的近期偏好推荐。")}</div>
  `;
  return card;
}

async function apiFetch(url, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  const token = localStorage.getItem(tokenKey);
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  const response = await fetch(url, { ...options, headers });
  const text = await response.text();
  const data = text ? JSON.parse(text) : {};
  if (!response.ok) {
    throw new Error(data.detail || `请求失败：${response.status}`);
  }
  return data;
}

function showHome(user) {
  loginView.classList.add("hidden");
  homeView.classList.remove("hidden");
  welcomeTitle.textContent = `${user.display_name}，为你推荐`;
  userMeta.textContent = `${user.username} · ${(user.preferred_categories || []).join(" / ") || "通用偏好"}`;
}

function showLogin() {
  homeView.classList.add("hidden");
  loginView.classList.remove("hidden");
  productGrid.innerHTML = "";
  setLoginMessage("", false);
}

function setLoginMessage(message, isError) {
  loginMessage.textContent = message;
  loginMessage.classList.toggle("error", isError);
}

function setHomeMessage(message, isError) {
  homeMessage.textContent = message;
  homeMessage.classList.toggle("error", isError);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}
