/* FlexBuy Admin V3 — JS compartilhado */
const API = 'http://localhost:5000/api';

const Auth = {
    getToken(){ return localStorage.getItem('flexbuy_token'); },
    getUser(){  try{ return JSON.parse(localStorage.getItem('flexbuy_user')||'null'); }catch{ return null; } },
    isAdmin(){  const u=this.getUser(); return u&&u.role==='admin'; },
    headers(){  const t=this.getToken(); return {'Authorization':`Bearer ${t}`,'Content-Type':'application/json'}; },
    logout(){   localStorage.removeItem('flexbuy_token'); localStorage.removeItem('flexbuy_user'); window.location.href='/login'; },
    guard(){    if(!this.isAdmin()){ window.location.href='/login?next=/admin'; } }
};

const Api = {
    async get(p){ const r=await fetch(API+p,{headers:Auth.headers()}); const d=await r.json(); if(!r.ok) throw new Error(d.error||'Erro'); return d; },
    async post(p,b){ const r=await fetch(API+p,{method:'POST',headers:Auth.headers(),body:JSON.stringify(b)}); const d=await r.json(); if(!r.ok) throw new Error(d.error||'Erro'); return d; },
    async put(p,b){ const r=await fetch(API+p,{method:'PUT',headers:Auth.headers(),body:JSON.stringify(b)}); const d=await r.json(); if(!r.ok) throw new Error(d.error||'Erro'); return d; },
    async del(p){ const r=await fetch(API+p,{method:'DELETE',headers:Auth.headers()}); const d=await r.json(); if(!r.ok) throw new Error(d.error||'Erro'); return d; }
};

const Toast = {
    c:null, icons:{success:'✅',error:'❌',warning:'⚠️',info:'ℹ️'},
    show(msg,type='info',ms=3200){
        if(!this.c){ this.c=document.createElement('div'); this.c.id='toast-container'; document.body.appendChild(this.c); }
        const t=document.createElement('div'); t.className=`toast ${type}`;
        t.innerHTML=`<span>${this.icons[type]}</span><span>${msg}</span>`;
        this.c.appendChild(t); setTimeout(()=>t.remove(), ms+300);
    }
};

const Modal = {
    open(id){ document.getElementById(id).classList.add('open'); document.body.style.overflow='hidden'; },
    close(id){ document.getElementById(id).classList.remove('open'); document.body.style.overflow=''; }
};

function fmt(v){ return new Intl.NumberFormat('pt-BR',{style:'currency',currency:'BRL'}).format(v||0); }
function fmtDate(d){ return new Date(d).toLocaleDateString('pt-BR',{day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit'}); }

const STATUS_BADGE = { pending:'badge-orange', processing:'badge-blue', shipped:'badge-purple', delivered:'badge-green', cancelled:'badge-red' };
const STATUS_LABEL = { pending:'Aguardando', processing:'Processando', shipped:'Enviado', delivered:'Entregue', cancelled:'Cancelado' };
const PAY_BADGE    = { pending:'badge-orange', paid:'badge-green', failed:'badge-red' };
const PAY_LABEL    = { pending:'Pendente', paid:'Pago', failed:'Falhou' };

function renderSidebar(active){
    const user = Auth.getUser();
    const name = user ? user.name : 'Admin';
    const initial = name.charAt(0).toUpperCase();
    return `
    <aside class="sidebar" id="sidebar">
      <div class="sidebar-brand">
        <div class="sidebar-logo">
          <div class="logo-mark">F</div>
          <div><div class="logo-name">FlexBuy</div><div class="logo-admin">Admin V3</div></div>
        </div>
      </div>
      <div class="sidebar-owner">
        <div class="owner-avatar" id="owner-avatar">${initial}</div>
        <div><div class="owner-name" id="owner-name">${name}</div><div class="owner-role">Administrador</div></div>
      </div>
      <nav class="sidebar-nav">
        <div class="nav-section-label">Principal</div>
        <div class="nav-item ${active==='dashboard'?'active':''}" onclick="location.href='/admin/'">
          <span class="nav-icon">📊</span> Dashboard
        </div>
        <div class="nav-section-label">Catálogo</div>
        <div class="nav-item ${active==='products'?'active':''}" onclick="location.href='/admin/products.html'">
          <span class="nav-icon">📦</span> Produtos
        </div>
        <div class="nav-item ${active==='categories'?'active':''}" onclick="location.href='/admin/categories.html'">
          <span class="nav-icon">🗂️</span> Categorias
        </div>
        <div class="nav-section-label">Vendas</div>
        <div class="nav-item ${active==='orders'?'active':''}" onclick="location.href='/admin/orders.html'">
          <span class="nav-icon">🛒</span> Pedidos
          <span class="nav-badge" id="pending-badge" style="display:none">0</span>
        </div>
        <div class="nav-item ${active==='clients'?'active':''}" onclick="location.href='/admin/clients.html'">
          <span class="nav-icon">👥</span> Clientes
        </div>
        <div class="nav-section-label">Configurações</div>
        <div class="nav-item ${active==='payments'?'active':''}" onclick="location.href='/admin/payments.html'">
          <span class="nav-icon">💳</span> Pagamentos
          <span style="margin-left:auto;font-size:9px;background:var(--orange);color:white;padding:1px 5px;border-radius:4px">NOVO</span>
        </div>
        <div class="nav-item ${active==='suppliers'?'active':''}" onclick="location.href='/admin/suppliers.html'">
          <span class="nav-icon">🏭</span> Fornecedores
          <span style="margin-left:auto;font-size:9px;background:var(--danger);color:white;padding:1px 5px;border-radius:4px">PRIV</span>
        </div>
      </nav>
      <div class="sidebar-footer">
        <a href="/" target="_blank">🛍️ Ver loja</a>
        <a href="#" onclick="Auth.logout()">🚪 Sair</a>
      </div>
    </aside>`;
}
