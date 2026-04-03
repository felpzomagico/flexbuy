from flask import Blueprint, request, jsonify
from backend.database import get_db
from backend.routes.products import is_admin
import json, datetime

admin_bp = Blueprint('admin', __name__)

# ── CATEGORIES ────────────────────────────────────────────────
@admin_bp.route('/categories', methods=['GET'])
def get_categories():
    db = get_db()
    rows = db.execute('SELECT * FROM categories ORDER BY name').fetchall()
    db.close(); return jsonify([dict(r) for r in rows])

@admin_bp.route('/categories', methods=['POST'])
def create_category():
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    d = request.get_json(); db = get_db()
    slug = d['name'].lower().replace(' ','-').replace('&','e').replace('/','')
    db.execute('INSERT INTO categories(name,slug,icon,description) VALUES(?,?,?,?)',
               (d['name'],slug,d.get('icon','📦'),d.get('description','')))
    db.commit(); nid = db.execute('SELECT last_insert_rowid()').fetchone()[0]; db.close()
    return jsonify({'message':'Categoria criada!','id':nid}), 201

@admin_bp.route('/categories/<int:cid>', methods=['PUT'])
def update_category(cid):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    d = request.get_json(); db = get_db()
    db.execute('UPDATE categories SET name=?,icon=?,description=? WHERE id=?',
               (d['name'],d.get('icon','📦'),d.get('description',''),cid))
    db.commit(); db.close(); return jsonify({'message':'Atualizada!'})

@admin_bp.route('/categories/<int:cid>', methods=['DELETE'])
def delete_category(cid):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db(); db.execute('DELETE FROM categories WHERE id=?',(cid,))
    db.commit(); db.close(); return jsonify({'message':'Removida!'})

# ── SUPPLIERS ─────────────────────────────────────────────────
@admin_bp.route('/suppliers', methods=['GET'])
def get_suppliers():
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db()
    rows = db.execute('SELECT * FROM suppliers ORDER BY priority,name').fetchall()
    db.close(); return jsonify([dict(r) for r in rows])

@admin_bp.route('/suppliers', methods=['POST'])
def create_supplier():
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    d = request.get_json(); db = get_db()
    db.execute('INSERT INTO suppliers(name,country,category_focus,supplier_url,contact,notes,priority) VALUES(?,?,?,?,?,?,?)',
               (d['name'],d.get('country','BR'),d.get('category_focus'),d.get('supplier_url'),d.get('contact'),d.get('notes'),int(d.get('priority',2))))
    db.commit(); nid = db.execute('SELECT last_insert_rowid()').fetchone()[0]; db.close()
    return jsonify({'message':'Fornecedor criado!','id':nid}), 201

@admin_bp.route('/suppliers/<int:sid>', methods=['PUT'])
def update_supplier(sid):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    d = request.get_json(); db = get_db()
    db.execute('UPDATE suppliers SET name=?,country=?,category_focus=?,supplier_url=?,contact=?,notes=?,is_active=?,priority=? WHERE id=?',
               (d['name'],d.get('country','BR'),d.get('category_focus'),d.get('supplier_url'),d.get('contact'),d.get('notes'),1 if d.get('is_active',True) else 0,int(d.get('priority',2)),sid))
    db.commit(); db.close(); return jsonify({'message':'Fornecedor atualizado!'})

@admin_bp.route('/suppliers/<int:sid>', methods=['DELETE'])
def delete_supplier(sid):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db(); db.execute('UPDATE suppliers SET is_active=0 WHERE id=?',(sid,))
    db.commit(); db.close(); return jsonify({'message':'Fornecedor desativado!'})

# ── DASHBOARD ─────────────────────────────────────────────────
@admin_bp.route('/dashboard', methods=['GET'])
def dashboard():
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db()

    revenue_total   = db.execute("SELECT COALESCE(SUM(total),0) FROM orders WHERE payment_status='paid'").fetchone()[0]
    revenue_today   = db.execute("SELECT COALESCE(SUM(total),0) FROM orders WHERE payment_status='paid' AND DATE(paid_at)=DATE('now')").fetchone()[0]
    orders_total    = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    orders_today    = db.execute("SELECT COUNT(*) FROM orders WHERE DATE(created_at)=DATE('now')").fetchone()[0]
    orders_pending  = db.execute("SELECT COUNT(*) FROM orders WHERE order_status='pending'").fetchone()[0]
    orders_paid     = db.execute("SELECT COUNT(*) FROM orders WHERE payment_status='paid'").fetchone()[0]
    orders_shipped  = db.execute("SELECT COUNT(*) FROM orders WHERE order_status='shipped'").fetchone()[0]
    orders_delivered= db.execute("SELECT COUNT(*) FROM orders WHERE order_status='delivered'").fetchone()[0]
    total_customers = db.execute("SELECT COUNT(*) FROM users WHERE role='customer'").fetchone()[0]
    total_products  = db.execute("SELECT COUNT(*) FROM products WHERE is_active=1").fetchone()[0]
    total_suppliers = db.execute("SELECT COUNT(*) FROM suppliers WHERE is_active=1").fetchone()[0]

    # Faturamento últimos 7 dias
    revenue_chart = db.execute("""
        SELECT DATE(paid_at) as day, COALESCE(SUM(total),0) as revenue, COUNT(*) as orders
        FROM orders WHERE payment_status='paid' AND paid_at >= DATE('now','-6 days')
        GROUP BY DATE(paid_at) ORDER BY day ASC""").fetchall()

    # Pedidos recentes (últimas 24h)
    recent_orders = db.execute("""
        SELECT order_number,customer_name,total,order_status,payment_status,created_at
        FROM orders ORDER BY created_at DESC LIMIT 10""").fetchall()

    # Top produtos
    top_products = db.execute("""
        SELECT name, sold_count, price FROM products WHERE is_active=1
        ORDER BY sold_count DESC LIMIT 5""").fetchall()

    db.close()
    return jsonify({
        'revenue_total': revenue_total, 'revenue_today': revenue_today,
        'orders_total': orders_total, 'orders_today': orders_today,
        'orders_pending': orders_pending, 'orders_paid': orders_paid,
        'orders_shipped': orders_shipped, 'orders_delivered': orders_delivered,
        'total_customers': total_customers, 'total_products': total_products,
        'total_suppliers': total_suppliers,
        'revenue_chart': [dict(r) for r in revenue_chart],
        'recent_orders': [dict(r) for r in recent_orders],
        'top_products':  [dict(r) for r in top_products],
    })

# ── USERS / CLIENTS ───────────────────────────────────────────
@admin_bp.route('/users', methods=['GET'])
def get_users():
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db()
    rows = db.execute("SELECT id,name,email,phone,address,city,state,zip_code,role,is_active,last_login,created_at FROM users ORDER BY created_at DESC").fetchall()
    users = []
    for row in rows:
        u = dict(row)
        # Tempo desde último login
        if u['last_login']:
            try:
                ll = datetime.datetime.fromisoformat(u['last_login'])
                u['last_seen'] = ll.strftime('%d/%m/%Y %H:%M')
            except: u['last_seen'] = '—'
        else: u['last_seen'] = 'Nunca'
        # Contagem de pedidos
        oc = db.execute("SELECT COUNT(*),COALESCE(SUM(total),0) FROM orders WHERE user_id=?",(u['id'],)).fetchone()
        u['order_count'] = oc[0]; u['total_spent'] = oc[1]
        users.append(u)
    db.close(); return jsonify(users)

@admin_bp.route('/users/<int:uid>', methods=['GET'])
def get_user(uid):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db()
    u = db.execute("SELECT id,name,email,phone,cpf,address,city,state,zip_code,role,is_active,last_login,created_at FROM users WHERE id=?",(uid,)).fetchone()
    if not u: db.close(); return jsonify({'error':'Não encontrado'}), 404
    user = dict(u)
    orders = db.execute("SELECT order_number,total,order_status,payment_status,created_at FROM orders WHERE user_id=? ORDER BY created_at DESC LIMIT 10",(uid,)).fetchall()
    user['orders'] = [dict(o) for o in orders]
    db.close(); return jsonify(user)

# ── PAYMENT SETTINGS ──────────────────────────────────────────
@admin_bp.route('/payments', methods=['GET'])
def get_payments():
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db()
    rows = db.execute('SELECT * FROM payment_settings ORDER BY gateway').fetchall()
    db.close()
    result = []
    for r in rows:
        p = dict(r)
        # Mascarar tokens por segurança
        if p.get('access_token') and len(p['access_token']) > 8:
            p['access_token_masked'] = p['access_token'][:4] + '••••••••' + p['access_token'][-4:]
        else:
            p['access_token_masked'] = ''
        p.pop('access_token', None)  # Não enviar o token real ao frontend
        p['extra_config'] = json.loads(p.get('extra_config') or '{}')
        result.append(p)
    return jsonify(result)

@admin_bp.route('/payments/<gateway>', methods=['PUT'])
def update_payment(gateway):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    if gateway not in ('mercadopago','stripe','pagseguro'):
        return jsonify({'error':'Gateway inválido'}), 400
    d = request.get_json(); db = get_db()
    existing = db.execute('SELECT id,access_token FROM payment_settings WHERE gateway=?',(gateway,)).fetchone()

    # Se o token não mudou (masked), manter o original
    new_token = d.get('access_token','')
    if existing and ('••••' in new_token):
        new_token = existing['access_token']  # Manter token original

    if existing:
        db.execute("""UPDATE payment_settings SET public_key=?,access_token=?,
            is_active=?,sandbox=?,extra_config=?,updated_at=CURRENT_TIMESTAMP
            WHERE gateway=?""",
            (d.get('public_key',''), new_token,
             1 if d.get('is_active') else 0,
             1 if d.get('sandbox',True) else 0,
             json.dumps(d.get('extra_config',{})), gateway))
    else:
        db.execute("""INSERT INTO payment_settings(gateway,public_key,access_token,is_active,sandbox,extra_config)
            VALUES(?,?,?,?,?,?)""",
            (gateway, d.get('public_key',''), new_token,
             1 if d.get('is_active') else 0,
             1 if d.get('sandbox',True) else 0,
             json.dumps(d.get('extra_config',{}))))
    db.commit(); db.close()
    return jsonify({'message':f'Gateway {gateway} atualizado!'})

@admin_bp.route('/payments/<gateway>/toggle', methods=['POST'])
def toggle_payment(gateway):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db()
    current = db.execute('SELECT is_active FROM payment_settings WHERE gateway=?',(gateway,)).fetchone()
    if not current: db.close(); return jsonify({'error':'Gateway não encontrado'}), 404
    new_state = 0 if current['is_active'] else 1
    db.execute('UPDATE payment_settings SET is_active=?,updated_at=CURRENT_TIMESTAMP WHERE gateway=?',(new_state,gateway))
    db.commit(); db.close()
    return jsonify({'is_active': new_state, 'message': f'Gateway {"ativado" if new_state else "desativado"}!'})

@admin_bp.route('/webhook-logs', methods=['GET'])
def webhook_logs():
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db()
    rows = db.execute('SELECT * FROM webhook_logs ORDER BY received_at DESC LIMIT 50').fetchall()
    db.close(); return jsonify([dict(r) for r in rows])
