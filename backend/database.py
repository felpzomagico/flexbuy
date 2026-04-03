import sqlite3, os, json
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), 'flexbuy.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE, slug TEXT NOT NULL UNIQUE,
        icon TEXT DEFAULT '📦', description TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP)""")

    c.execute("""CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, country TEXT DEFAULT 'BR',
        category_focus TEXT, supplier_url TEXT, contact TEXT,
        notes TEXT, is_active INTEGER DEFAULT 1, priority INTEGER DEFAULT 2,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP)""")

    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL, phone TEXT, cpf TEXT,
        birth_date TEXT, gender TEXT, avatar TEXT,
        address TEXT, city TEXT, state TEXT, zip_code TEXT,
        role TEXT DEFAULT 'customer', is_active INTEGER DEFAULT 1,
        last_login DATETIME, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)""")

    c.execute("""CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, slug TEXT NOT NULL UNIQUE,
        description TEXT, price REAL NOT NULL,
        original_price REAL, cost_price REAL,
        stock INTEGER DEFAULT 999,
        images TEXT DEFAULT '[]',
        category_id INTEGER, supplier_id INTEGER,
        supplier_url TEXT, tags TEXT DEFAULT '[]',
        is_active INTEGER DEFAULT 1,
        is_featured INTEGER DEFAULT 0, is_bestseller INTEGER DEFAULT 0,
        rating REAL DEFAULT 4.5, review_count INTEGER DEFAULT 0,
        sold_count INTEGER DEFAULT 0,
        shipping_days TEXT DEFAULT '3-7 dias',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(category_id) REFERENCES categories(id),
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id))""")

    c.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number TEXT NOT NULL UNIQUE,
        user_id INTEGER,
        customer_name TEXT NOT NULL, customer_email TEXT NOT NULL,
        customer_phone TEXT, customer_cpf TEXT,
        address TEXT NOT NULL, city TEXT NOT NULL,
        state TEXT NOT NULL, zip_code TEXT NOT NULL,
        items TEXT NOT NULL,
        subtotal REAL NOT NULL, shipping REAL DEFAULT 0, total REAL NOT NULL,
        payment_method TEXT DEFAULT 'pix',
        payment_status TEXT DEFAULT 'pending',
        order_status TEXT DEFAULT 'pending',
        tracking_code TEXT, gateway_id TEXT, notes TEXT,
        paid_at DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id))""")

    c.execute("""CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL, user_id INTEGER,
        rating INTEGER NOT NULL DEFAULT 5,
        comment TEXT NOT NULL, verified INTEGER DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(product_id) REFERENCES products(id),
        FOREIGN KEY(user_id) REFERENCES users(id))""")

    c.execute("""CREATE TABLE IF NOT EXISTS wishlist (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL, product_id INTEGER NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(user_id, product_id),
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(product_id) REFERENCES products(id))""")

    c.execute("""CREATE TABLE IF NOT EXISTS product_specs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL,
        spec_key TEXT NOT NULL, spec_value TEXT NOT NULL,
        sort_order INTEGER DEFAULT 0,
        FOREIGN KEY(product_id) REFERENCES products(id))""")

    c.execute("""CREATE TABLE IF NOT EXISTS user_addresses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL, label TEXT DEFAULT 'Casa',
        recipient TEXT, phone TEXT, address TEXT NOT NULL,
        city TEXT NOT NULL, state TEXT NOT NULL, zip_code TEXT NOT NULL,
        is_default INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id))""")

    c.execute("""CREATE TABLE IF NOT EXISTS user_cards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL, label TEXT,
        brand TEXT, last4 TEXT, holder_name TEXT, expiry TEXT,
        is_default INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id))""")

    # ── NOVA TABELA: configurações de gateways de pagamento ──
    c.execute("""CREATE TABLE IF NOT EXISTS payment_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        gateway TEXT NOT NULL UNIQUE,
        public_key TEXT, access_token TEXT,
        webhook_secret TEXT, is_active INTEGER DEFAULT 0,
        sandbox INTEGER DEFAULT 1,
        extra_config TEXT DEFAULT '{}',
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP)""")

    # ── NOVA TABELA: log de webhooks recebidos ──
    c.execute("""CREATE TABLE IF NOT EXISTS webhook_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        gateway TEXT, payload TEXT,
        order_number TEXT, status TEXT,
        processed INTEGER DEFAULT 0,
        received_at DATETIME DEFAULT CURRENT_TIMESTAMP)""")

    conn.commit()
    conn.close()
    print("✅ Banco inicializado com sucesso!")

def seed_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM categories")
    if c.fetchone()[0] > 0:
        conn.close()
        return

    categories = [
        ('Acessórios para Celular','acessorios-celular','📱','Capas, cabos e acessórios'),
        ('Smartwatch & Bem-estar','smartwatch-bem-estar','⌚','Smartwatches e fitness'),
        ('Eletrônicos','eletronicos','💻','Gadgets e eletrônicos'),
        ('Casa & Utilidades','casa-utilidades','🏠','Produtos para o lar'),
        ('Beleza & Cosméticos','beleza-cosmeticos','💄','Maquiagem e skincare'),
        ('Pets','pets','🐾','Tudo para pets'),
        ('Moda','moda','👗','Roupas e acessórios'),
        ('Importados','importados','🌍','Produtos importados'),
    ]
    c.executemany("INSERT OR IGNORE INTO categories(name,slug,icon,description) VALUES(?,?,?,?)", categories)

    suppliers = [
        ('Inova Atacadista','BR','Acessórios para Celular','https://inovaatacadista.com.br',None,'Alta margem',1,1),
        ('Alpha Star Imports','BR','Smartwatch & Bem-estar','https://alphastarimports.com.br',None,'⭐ Principal',1,1),
        ('Hayamax','BR','Eletrônicos','https://hayamax.com.br',None,'⭐ Principal',1,1),
        ('Gazin Atacado','BR','Casa & Utilidades','https://gazin.com.br',None,'Entrega rápida 2-5 dias',1,1),
        ('Atacadão dos Cosméticos','BR','Beleza & Cosméticos','https://atacadaodoscosmeticos.com.br',None,'Altíssima margem',1,1),
        ('Dropet Distribuidora','BR','Pets','https://dropet.com.br',None,'⭐',1,1),
        ('Kaisan','BR','Moda','https://kaisan.com.br',None,'⭐',1,1),
        ('AliExpress BR Express','CN','Importados','https://aliexpress.com',None,'Entrega rápida BR',1,1),
        ('CJ Dropshipping','CN','Importados','https://cjdropshipping.com',None,'Melhor para drop',1,1),
    ]
    c.executemany("INSERT OR IGNORE INTO suppliers(name,country,category_focus,supplier_url,contact,notes,is_active,priority) VALUES(?,?,?,?,?,?,?,?)", suppliers)

    # Admin: Pedro Felipe
    c.execute("INSERT OR IGNORE INTO users(name,email,password_hash,role) VALUES(?,?,?,?)",
              ('Pedro Felipe','admin@flexbuy.com.br',generate_password_hash('admin123'),'admin'))

    products = [
        ('Capa Premium iPhone 15','capa-premium-iphone-15','Capa protetora TPU premium com absorção de impacto.',49.90,89.90,12.00,999,'["https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=500"]',1,1,None,'["iphone","capa"]',1,1,1,4.8,342,1205,'2-5 dias'),
        ('Smartwatch Ultra Series 9 Pro','smartwatch-ultra-series-9','Tela AMOLED 1.9", GPS, IP68, bateria 7 dias.',289.90,599.00,65.00,999,'["https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500"]',2,2,None,'["smartwatch","gps"]',1,1,1,4.9,891,3420,'3-7 dias'),
        ('Mini Projetor 4K 5000 Lumens','mini-projetor-4k','Projetor compacto 4K, WiFi e Bluetooth.',449.90,899.00,110.00,999,'["https://images.unsplash.com/photo-1478720568477-152d9b164e26?w=500"]',3,3,None,'["projetor","4k"]',1,1,0,4.8,267,982,'5-10 dias'),
        ('Air Fryer 5L Digital','air-fryer-5l','Fritadeira sem óleo 5L, 8 funções, painel digital.',239.90,479.00,72.00,999,'["https://images.unsplash.com/photo-1585659722983-3a675dabf23d?w=500"]',4,4,None,'["air fryer","cozinha"]',1,1,1,4.9,1205,4532,'2-5 dias'),
        ('Kit Skincare Coreano Completo','kit-skincare-coreano','Limpador, tônico, sérum vitamina C e hidratante.',119.90,240.00,28.00,999,'["https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=500"]',5,5,None,'["skincare","beleza"]',1,1,1,4.8,567,2134,'3-7 dias'),
        ('Cama Pet Luxo Antiestresse L','cama-pet-luxo','Pelúcia premium, borda elevada, lavável. 70x60cm.',89.90,180.00,22.00,999,'["https://images.unsplash.com/photo-1601758124277-b9df0acf0d13?w=500"]',6,6,None,'["pet","cama"]',1,0,1,4.8,312,1120,'3-7 dias'),
        ('Tênis Chunky Streetwear Unissex','tenis-chunky-streetwear','Plataforma 5cm, diversas cores. Tamanhos 34-43.',149.90,299.00,42.00,999,'["https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500"]',7,7,None,'["tênis","moda"]',1,1,1,4.7,678,2560,'5-10 dias'),
        ('Drone FPV Mini Câmera 4K','drone-fpv-mini-4k','Câmera 4K, estabilização 3 eixos, alcance 1km.',599.90,1200.00,145.00,999,'["https://images.unsplash.com/photo-1473968512647-3e447244af8f?w=500"]',8,8,None,'["drone","4k"]',1,1,0,4.7,189,743,'7-15 dias'),
    ]
    c.executemany("""INSERT OR IGNORE INTO products
        (name,slug,description,price,original_price,cost_price,stock,images,
        category_id,supplier_id,supplier_url,tags,is_active,is_featured,is_bestseller,
        rating,review_count,sold_count,shipping_days) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", products)

    # Seed: gateways de pagamento (desativados por padrão)
    gateways = [
        ('mercadopago', '', '', '', 0, 1, '{"pix":true,"card":true,"boleto":true}'),
        ('stripe',      '', '', '', 0, 1, '{"card":true}'),
        ('pagseguro',   '', '', '', 0, 1, '{"pix":true,"card":true,"boleto":true}'),
    ]
    c.executemany("""INSERT OR IGNORE INTO payment_settings
        (gateway,public_key,access_token,webhook_secret,is_active,sandbox,extra_config)
        VALUES(?,?,?,?,?,?,?)""", gateways)

    # Seed: reviews demo
    reviews = [
        (2,None,5,'Smartwatch incrível! GPS preciso e bateria dura 7 dias. Recomendo muito!',1),
        (4,None,5,'Air fryer perfeita! Uso todo dia. Chegou em 3 dias.',1),
        (5,None,5,'Kit skincare maravilhoso! Minha pele melhorou muito.',1),
    ]
    c.executemany("INSERT OR IGNORE INTO reviews(product_id,user_id,rating,comment,verified) VALUES(?,?,?,?,?)", reviews)

    conn.commit()
    conn.close()
    print("✅ Dados iniciais inseridos!")

if __name__ == '__main__':
    init_db()
    seed_db()
