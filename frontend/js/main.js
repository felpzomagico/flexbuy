/* ═══════════════════════════════════════════════════════════
   FlexBuy — JavaScript Global
   ═══════════════════════════════════════════════════════════ */

const API = 'http://localhost:5000/api';

// ─── CART ────────────────────────────────────────────────────
const Cart = {
  get() {
    return JSON.parse(localStorage.getItem('flexbuy_cart') || '[]');
  },
  save(items) {
    localStorage.setItem('flexbuy_cart', JSON.stringify(items));
    this.updateBadge();
  },
  add(product, qty = 1) {
    const items = this.get();
    const idx = items.findIndex(i => i.id === product.id);
    if (idx >= 0) {
      items[idx].quantity = Math.min(items[idx].quantity + qty, 99);
    } else {
      items.push({
        id: product.id,
        name: product.name,
        price: product.price,
        image: (product.images && product.images[0]) || '',
        quantity: qty,
        slug: product.slug
      });
    }
    this.save(items);
    Toast.show('Produto adicionado ao carrinho! 🛒', 'success');
  },
  remove(id) {
    const items = this.get().filter(i => i.id !== id);
    this.save(items);
  },
  update(id, qty) {
    const items = this.get();
    const idx = items.findIndex(i => i.id === id);
    if (idx >= 0) {
      if (qty <= 0) { items.splice(idx, 1); }
      else { items[idx].quantity = qty; }
    }
    this.save(items);
  },
  clear() {
    localStorage.removeItem('flexbuy_cart');
    this.updateBadge();
  },
  total() {
    return this.get().reduce((s, i) => s + i.price * i.quantity, 0);
  },
  count() {
    return this.get().reduce((s, i) => s + i.quantity, 0);
  },
  updateBadge() {
    const badge = document.querySelector('.cart-badge');
    if (badge) {
      const count = this.count();
      badge.textContent = count;
      badge.style.display = count > 0 ? 'flex' : 'none';
    }
  }
};

// ─── AUTH ────────────────────────────────────────────────────
const Auth = {
  getToken() { return localStorage.getItem('flexbuy_token'); },
  getUser() {
    try { return JSON.parse(localStorage.getItem('flexbuy_user') || 'null'); }
    catch { return null; }
  },
  isLoggedIn() { return !!this.getToken(); },
  isAdmin() { const u = this.getUser(); return u && u.role === 'admin'; },
  setSession(token, user) {
    localStorage.setItem('flexbuy_token', token);
    localStorage.setItem('flexbuy_user', JSON.stringify(user));
  },
  logout() {
    localStorage.removeItem('flexbuy_token');
    localStorage.removeItem('flexbuy_user');
    window.location.href = '/login';
  },
  headers() {
    const t = this.getToken();
    return t ? { 'Authorization': `Bearer ${t}`, 'Content-Type': 'application/json' }
             : { 'Content-Type': 'application/json' };
  }
};

// ─── TOAST ───────────────────────────────────────────────────
const Toast = {
  container: null,
  icons: { success: '✅', error: '❌', warning: '⚠️', info: 'ℹ️' },
  show(msg, type = 'info', duration = 3000) {
    if (!this.container) {
      this.container = document.createElement('div');
      this.container.id = 'toast-container';
      document.body.appendChild(this.container);
    }
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `<span>${this.icons[type] || 'ℹ️'}</span><span>${msg}</span>`;
    this.container.appendChild(toast);
    setTimeout(() => toast.remove(), duration + 300);
  }
};

// ─── API HELPER ──────────────────────────────────────────────
const Api = {
  async get(path) {
    const r = await fetch(API + path, { headers: Auth.headers() });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || 'Erro na requisição');
    return data;
  },
  async post(path, body) {
    const r = await fetch(API + path, {
      method: 'POST',
      headers: Auth.headers(),
      body: JSON.stringify(body)
    });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || 'Erro na requisição');
    return data;
  },
  async put(path, body) {
    const r = await fetch(API + path, {
      method: 'PUT',
      headers: Auth.headers(),
      body: JSON.stringify(body)
    });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || 'Erro na requisição');
    return data;
  },
  async del(path) {
    const r = await fetch(API + path, { method: 'DELETE', headers: Auth.headers() });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || 'Erro na requisição');
    return data;
  }
};

// ─── FORMAT HELPERS ──────────────────────────────────────────
function formatCurrency(val) {
  return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(val || 0);
}

function calcDiscount(price, original) {
  if (!original || original <= price) return 0;
  return Math.round(((original - price) / original) * 100);
}

function renderStars(rating) {
  const full = Math.floor(rating);
  const half = rating % 1 >= 0.5;
  let s = '';
  for (let i = 0; i < full; i++) s += '★';
  if (half) s += '☆';
  return s;
}

function renderProductCard(p) {
  const discount = calcDiscount(p.price, p.original_price);
  const img = (p.images && p.images[0]) || 'https://via.placeholder.com/300x300?text=FlexBuy';
  const badge = p.is_bestseller ? '<span class="product-badge badge-hot">🔥 Hot</span>'
               : p.is_featured ? '<span class="product-badge badge-top">⭐ Destaque</span>' : '';
  return `
    <div class="product-card" onclick="location.href='/produto/${p.slug}'">
      <div class="product-img-wrap">
        <img src="${img}" alt="${p.name}" loading="lazy">
        ${badge}
        <button class="product-fav" onclick="event.stopPropagation(); toggleFav(${p.id})">🤍</button>
      </div>
      <div class="product-body">
        <div class="product-category">${p.category_name || ''} ${p.category_icon || ''}</div>
        <div class="product-name">${p.name}</div>
        <div class="product-rating">
          <span style="color:var(--warning)">${renderStars(p.rating || 4.5)}</span>
          <span>${p.rating || 4.5} (${p.review_count || 0})</span>
        </div>
        <div class="product-prices">
          <span class="price-current">${formatCurrency(p.price)}</span>
          ${p.original_price ? `<span class="price-original">${formatCurrency(p.original_price)}</span>` : ''}
          ${discount > 0 ? `<span class="price-discount">-${discount}%</span>` : ''}
        </div>
        <div class="product-shipping">🚚 Frete Grátis acima de R$ 299</div>
        <div class="product-sold">+${p.sold_count || 0} vendidos</div>
        <button class="product-add-btn" onclick="event.stopPropagation(); quickAddToCart(${p.id}, '${p.name}', ${p.price}, '${img}', '${p.slug}')">
          🛒 Adicionar
        </button>
      </div>
    </div>
  `;
}

function quickAddToCart(id, name, price, image, slug) {
  Cart.add({ id, name, price, images: [image], slug });
}

function toggleFav(id) {
  Toast.show('Salvo nos favoritos! ❤️', 'success');
}

// ─── HEADER DINÂMICO ─────────────────────────────────────────
function updateHeaderAuth() {
  const userMenu = document.getElementById('user-menu');
  if (!userMenu) return;
  const user = Auth.getUser();
  if (user) {
    userMenu.innerHTML = `
      <a href="/perfil" class="btn-icon" style="font-size:13px;font-weight:600;color:var(--blue)">
        👤 ${user.name.split(' ')[0]}
      </a>
      <a href="/pedidos" class="btn-icon" style="font-size:13px">🛒 Pedidos</a>
      ${user.role === 'admin' ? '<a href="/admin" class="btn-icon">⚙️ Admin</a>' : ''}
      <button class="btn-icon" onclick="Auth.logout()" style="font-size:13px">Sair</button>
    `;
  } else {
    userMenu.innerHTML = `<a href="/login" class="btn-icon">👤 Entrar / Cadastrar</a>`;
  }
}

// Search
function initSearch() {
  const input = document.getElementById('search-input');
  const btn = document.getElementById('search-btn');
  if (!input || !btn) return;
  const go = () => {
    const q = input.value.trim();
    if (q) window.location.href = `/?search=${encodeURIComponent(q)}`;
  };
  btn.addEventListener('click', go);
  input.addEventListener('keydown', e => e.key === 'Enter' && go());
}

// Init on load
document.addEventListener('DOMContentLoaded', () => {
  Cart.updateBadge();
  updateHeaderAuth();
  initSearch();
});
