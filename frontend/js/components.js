/* ═══════════════════════════════════════════════════════════
   FlexBuy — Header Component
   Injetado em todas as páginas via renderHeader()
   ═══════════════════════════════════════════════════════════ */

function renderHeader(activeCat = '') {
  return `
  <header class="header">
    <div class="header-top">
      <span>🚀 <strong>FRETE GRÁTIS</strong> em compras acima de R$ 299 · Entrega rápida em todo o Brasil</span>
    </div>
    <div class="header-main">
      <a href="/" class="logo">
        <div class="logo-mark">F</div>
        <div class="logo-text">
          <span class="logo-name">FlexBuy</span>
          <span class="logo-slogan">Compre fácil, receba sem espera.</span>
        </div>
      </a>
      <div class="search-bar">
        <input type="text" id="search-input" placeholder="Buscar produtos, marcas...">
        <button class="search-btn" id="search-btn">🔍</button>
      </div>
      <div class="header-actions">
        <div id="user-menu"></div>
        <a href="/carrinho" class="btn-icon" style="position:relative">
          🛒 <span style="font-size:13px;font-weight:600">Carrinho</span>
          <span class="cart-badge" style="display:none">0</span>
        </a>
      </div>
    </div>
    <nav class="header-nav">
      <ul class="nav-list">
        <li><a href="/" class="${!activeCat ? 'active' : ''}">🏠 Início</a></li>
        <li><a href="/?category=acessorios-celular" class="${activeCat==='acessorios-celular'?'active':''}">📱 Celular</a></li>
        <li><a href="/?category=smartwatch-bem-estar" class="${activeCat==='smartwatch-bem-estar'?'active':''}">⌚ Smartwatch</a></li>
        <li><a href="/?category=eletronicos" class="${activeCat==='eletronicos'?'active':''}">💻 Eletrônicos</a></li>
        <li><a href="/?category=casa-utilidades" class="${activeCat==='casa-utilidades'?'active':''}">🏠 Casa</a></li>
        <li><a href="/?category=beleza-cosmeticos" class="${activeCat==='beleza-cosmeticos'?'active':''}">💄 Beleza</a></li>
        <li><a href="/?category=pets" class="${activeCat==='pets'?'active':''}">🐾 Pets</a></li>
        <li><a href="/?category=moda" class="${activeCat==='moda'?'active':''}">👗 Moda</a></li>
        <li><a href="/?category=importados" class="${activeCat==='importados'?'active':''}">🌍 Importados</a></li>
      </ul>
    </nav>
  </header>`;
}

function renderFooter() {
  return `
  <!-- ── FEATURES BAR ─────────────────────────────────────── -->
  <div class="features-bar">
    <div class="features-inner">
      <div class="feature-item">
        <div class="feature-icon">🚚</div>
        <div><strong>Frete Grátis</strong><span>Pedidos acima de R$ 299</span></div>
      </div>
      <div class="feature-item">
        <div class="feature-icon">⚡</div>
        <div><strong>Entrega Rápida</strong><span>Veja o prazo na página do produto</span></div>
      </div>
      <div class="feature-item">
        <div class="feature-icon">🔒</div>
        <div><strong>Compra Segura</strong><span>Pagamento 100% protegido</span></div>
      </div>
      <div class="feature-item">
        <div class="feature-icon">🔄</div>
        <div><strong>Troca Fácil</strong><span>30 dias para trocar</span></div>
      </div>
      <div class="feature-item">
        <div class="feature-icon">💬</div>
        <div><strong>Suporte</strong><span>Fale Conosco</span></div>
      </div>
    </div>
  </div>

  <!-- ── MEIOS DE PAGAMENTO ────────────────────────────────── -->
  <div style="background:#F8FAFF;border-top:1px solid #E8EFFE;border-bottom:1px solid #E8EFFE;padding:28px 20px;">
    <div style="max-width:1280px;margin:0 auto;text-align:center;">
      <p style="font-size:12px;font-weight:700;color:#6B7280;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:16px;">Formas de Pagamento</p>
      <div style="display:flex;align-items:center;justify-content:center;gap:10px;flex-wrap:wrap;">
        <!-- Visa -->
        <div style="background:#1A1F71;color:white;padding:7px 14px;border-radius:6px;font-size:13px;font-weight:800;font-style:italic;letter-spacing:-0.5px;min-width:58px;text-align:center;">VISA</div>
        <!-- Mastercard -->
        <div style="background:white;border:1.5px solid #e5e7eb;padding:6px 10px;border-radius:6px;display:flex;align-items:center;gap:0;">
          <div style="width:22px;height:22px;border-radius:50%;background:#EB001B;"></div>
          <div style="width:22px;height:22px;border-radius:50%;background:#F79E1B;margin-left:-8px;"></div>
        </div>
        <!-- Elo -->
        <div style="background:#FFD500;color:#1c1c1c;padding:7px 14px;border-radius:6px;font-size:12px;font-weight:800;letter-spacing:0.5px;min-width:48px;text-align:center;">elo</div>
        <!-- Amex -->
        <div style="background:#007BC1;color:white;padding:7px 12px;border-radius:6px;font-size:11px;font-weight:800;letter-spacing:0.3px;text-align:center;">AMEX</div>
        <!-- Boleto -->
        <div style="background:white;border:1.5px solid #e5e7eb;color:#374151;padding:7px 14px;border-radius:6px;font-size:12px;font-weight:700;display:flex;align-items:center;gap:6px;">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none"><rect x="2" y="5" width="3" height="14" rx="1" fill="#374151"/><rect x="7" y="5" width="1.5" height="14" rx="0.5" fill="#374151"/><rect x="10.5" y="5" width="3" height="14" rx="1" fill="#374151"/><rect x="15.5" y="5" width="1.5" height="14" rx="0.5" fill="#374151"/><rect x="19" y="5" width="3" height="14" rx="1" fill="#374151"/></svg>
          Boleto
        </div>
        <!-- Pix -->
        <div style="background:#32BCAD;color:white;padding:7px 14px;border-radius:6px;font-size:12px;font-weight:800;display:flex;align-items:center;gap:6px;">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="white"><path d="M12 2L7 7H9.5V10H4V12H9.5V15H7L12 20L17 15H14.5V12H20V10H14.5V7H17L12 2Z"/></svg>
          PIX
        </div>
      </div>
      <p style="font-size:11px;color:#9CA3AF;margin-top:10px;">Parcelamos em até 12x no cartão · PIX com 10% de desconto</p>
    </div>
  </div>

  <!-- ── FOOTER PRINCIPAL ──────────────────────────────────── -->
  <footer class="footer">
    <div class="footer-inner">
      <div class="footer-brand">
        <div class="logo">
          <div class="logo-mark">F</div>
          <div class="logo-text">
            <span class="logo-name">FlexBuy</span>
            <span class="logo-slogan">Compre fácil, receba sem espera.</span>
          </div>
        </div>
        <p>O marketplace de confiança para os melhores produtos com entrega rápida em todo o Brasil. Qualidade garantida e preços imbatíveis.</p>

        <!-- Redes Sociais -->
        <div style="margin-top:18px;">
          <p style="font-size:12px;font-weight:700;color:#9CA3AF;letter-spacing:0.06em;text-transform:uppercase;margin-bottom:10px;">Siga-nos</p>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <a href="https://instagram.com/flexbuy" target="_blank" rel="noopener"
               style="display:flex;align-items:center;gap:6px;padding:7px 12px;border-radius:8px;background:linear-gradient(135deg,#833ab4,#fd1d1d,#fcb045);color:white;font-size:12px;font-weight:600;transition:opacity 0.2s;"
               onmouseover="this.style.opacity='0.85'" onmouseout="this.style.opacity='1'">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="white"><path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 100 12.324 6.162 6.162 0 000-12.324zM12 16a4 4 0 110-8 4 4 0 010 8zm6.406-11.845a1.44 1.44 0 100 2.881 1.44 1.44 0 000-2.881z"/></svg>
              Instagram
            </a>
            <a href="https://facebook.com/flexbuy" target="_blank" rel="noopener"
               style="display:flex;align-items:center;gap:6px;padding:7px 12px;border-radius:8px;background:#1877F2;color:white;font-size:12px;font-weight:600;transition:opacity 0.2s;"
               onmouseover="this.style.opacity='0.85'" onmouseout="this.style.opacity='1'">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="white"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>
              Facebook
            </a>
          </div>
        </div>
      </div>

      <div class="footer-col">
        <h4>FlexBuy</h4>
        <ul>
          <li><a href="/sobre">Sobre Nós</a></li>
          <li><a href="/sobre#missao">Missão e Valores</a></li>
          <li><a href="/sobre#como-funciona">Como Funciona</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h4>Ajuda</h4>
        <ul>
          <li><a href="/rastreamento">Rastrear Pedido</a></li>
          <li><a href="/fale-conosco">Fale Conosco</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h4>Legal</h4>
        <ul>
          <li><a href="/termos">Termos de Uso</a></li>
          <li><a href="/privacidade">Política de Privacidade</a></li>
          <li><a href="/cookies">Preferências de Cookies</a></li>
          <li><a href="/privacidade#lgpd">LGPD</a></li>
        </ul>
      </div>
    </div>

    <div class="footer-bottom">
      <span>© ${new Date().getFullYear()} FlexBuy. Todos os direitos reservados. CNPJ 00.000.000/0001-00</span>
    </div>
  </footer>
`;
}
