from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from backend.database import get_db
from backend.routes.products import is_admin
import json, random, string
from datetime import datetime

orders_bp = Blueprint('orders', __name__)

def gen_order_num():
    return f"FB{datetime.now().strftime('%y%m%d')}{''.join(random.choices(string.digits,k=6))}"

def gen_tracking():
    return f"{''.join(random.choices(string.ascii_uppercase,k=2))}{''.join(random.choices(string.digits,k=9))}BR"

@orders_bp.route('/create', methods=['POST'])
def create_order():
    d = request.get_json()
    uid = None
    try:
        verify_jwt_in_request(optional=True); uid = get_jwt_identity()
    except: pass

    required = ['customer_name','customer_email','address','city','state','zip_code','items']
    for f in required:
        if not d.get(f): return jsonify({'error':f'Campo obrigatório: {f}'}), 400

    items = d['items']
    if not items: return jsonify({'error':'Carrinho vazio'}), 400

    subtotal = sum(i['price']*i['quantity'] for i in items)
    shipping = 0 if subtotal >= 299 else 19.90
    total    = subtotal + shipping
    onum     = gen_order_num()
    method   = d.get('payment_method','pix')

    # Pagamento: PIX e Boleto ficam pending (aguardam webhook)
    # Cartão aprovado na hora (simulação)
    pay_status   = 'paid'   if method == 'card' else 'pending'
    order_status = 'processing' if method == 'card' else 'pending'

    db = get_db()
    db.execute("""INSERT INTO orders(order_number,user_id,customer_name,customer_email,
        customer_phone,customer_cpf,address,city,state,zip_code,items,subtotal,shipping,total,
        payment_method,payment_status,order_status,paid_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (onum,uid,d['customer_name'],d['customer_email'],
         d.get('customer_phone'),d.get('customer_cpf'),
         d['address'],d['city'],d['state'],d['zip_code'],
         json.dumps(items),subtotal,shipping,total,method,pay_status,order_status,
         datetime.now().isoformat() if pay_status == 'paid' else None))
    db.commit(); db.close()

    return jsonify({'message':'Pedido criado!','order_number':onum,'total':total,
                    'shipping':shipping,'payment_status':pay_status}), 201

@orders_bp.route('/track/<onum>', methods=['GET'])
def track(onum):
    db = get_db()
    o = db.execute("SELECT order_number,customer_name,order_status,payment_status,tracking_code,created_at,updated_at,city,state,total,items FROM orders WHERE order_number=?",(onum,)).fetchone()
    db.close()
    if not o: return jsonify({'error':'Pedido não encontrado'}), 404
    data = dict(o); data['items'] = json.loads(data['items'])
    steps = {'pending':1,'processing':2,'shipped':3,'delivered':4,'cancelled':0}
    labels = {'pending':'Aguardando Pagamento','processing':'Processando','shipped':'Em Trânsito','delivered':'Entregue','cancelled':'Cancelado'}
    data['step']  = steps.get(data['order_status'],0)
    data['label'] = labels.get(data['order_status'],'Desconhecido')
    return jsonify(data)

@orders_bp.route('/my-orders', methods=['GET'])
@jwt_required()
def my_orders():
    uid = get_jwt_identity(); db = get_db()
    rows = db.execute("SELECT id,order_number,total,order_status,payment_status,created_at,tracking_code,items FROM orders WHERE user_id=? ORDER BY created_at DESC",(uid,)).fetchall()
    db.close()
    return jsonify([{**dict(r),'items':json.loads(r['items'])} for r in rows])

# ── ADMIN ─────────────────────────────────────────────────────
@orders_bp.route('/admin/list', methods=['GET'])
def admin_list():
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db()
    rows = db.execute("SELECT o.*,u.name as user_name,u.email as user_email FROM orders o LEFT JOIN users u ON o.user_id=u.id ORDER BY o.created_at DESC").fetchall()
    db.close()
    orders = []
    for row in rows:
        o = dict(row); raw_items = json.loads(o['items']); enriched = []
        db2 = get_db()
        for item in raw_items:
            p = db2.execute("SELECT p.supplier_url,p.cost_price,s.name as supplier_name,s.supplier_url as sup_url FROM products p LEFT JOIN suppliers s ON p.supplier_id=s.id WHERE p.id=?",(item.get('id',0),)).fetchone()
            if p:
                item['supplier_name'] = p['supplier_name']
                item['supplier_url']  = p['supplier_url'] or p['sup_url']
                item['cost_price']    = p['cost_price']
            enriched.append(item)
        db2.close(); o['items'] = enriched; orders.append(o)
    return jsonify(orders)

@orders_bp.route('/admin/<int:oid>/status', methods=['PUT'])
def admin_status(oid):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    d = request.get_json(); s = d.get('status')
    if s not in ['pending','processing','shipped','delivered','cancelled']:
        return jsonify({'error':'Status inválido'}), 400
    db = get_db()
    # Marcar como pago ao aprovar manualmente
    extra = ''
    if d.get('payment_approved'): extra = ",payment_status='paid',paid_at=CURRENT_TIMESTAMP"
    db.execute(f"UPDATE orders SET order_status=?,tracking_code=COALESCE(?,tracking_code),updated_at=CURRENT_TIMESTAMP{extra} WHERE id=?",
               (s, d.get('tracking_code'), oid))
    db.commit(); db.close()
    return jsonify({'message':'Status atualizado!'})

@orders_bp.route('/admin/<int:oid>/generate-tracking', methods=['POST'])
def admin_tracking(oid):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    code = gen_tracking(); db = get_db()
    db.execute("UPDATE orders SET tracking_code=?,order_status='shipped',updated_at=CURRENT_TIMESTAMP WHERE id=?",(code,oid))
    db.commit(); db.close()
    return jsonify({'tracking_code':code,'message':'Código gerado!'})

# ── WEBHOOK (recebe confirmação do gateway) ────────────────────
@orders_bp.route('/webhook/payment', methods=['POST'])
def webhook_payment():
    """
    Endpoint para receber confirmações de pagamento dos gateways.
    Payload esperado:
    { "gateway": "mercadopago", "order_number": "FB...", "status": "paid", "gateway_id": "..." }
    """
    payload = request.get_json(silent=True) or {}
    raw     = request.data.decode('utf-8')

    gateway = payload.get('gateway','unknown')
    onum    = payload.get('order_number') or payload.get('external_reference')
    status  = payload.get('status','')
    gid     = payload.get('gateway_id') or payload.get('id','')

    db = get_db()
    # Logar o webhook recebido
    db.execute("INSERT INTO webhook_logs(gateway,payload,order_number,status) VALUES(?,?,?,?)",
               (gateway, raw, onum, status))

    processed = False
    if onum and status in ('paid','approved','authorized'):
        db.execute("""UPDATE orders SET payment_status='paid', order_status='processing',
            gateway_id=?, paid_at=CURRENT_TIMESTAMP, updated_at=CURRENT_TIMESTAMP
            WHERE order_number=? AND payment_status='pending'""", (str(gid), onum))
        processed = db.execute('SELECT changes()').fetchone()[0] > 0
        db.execute('UPDATE webhook_logs SET processed=1 WHERE order_number=? AND rowid=(SELECT MAX(rowid) FROM webhook_logs WHERE order_number=?)',(onum,onum))

    db.commit(); db.close()
    return jsonify({'received':True,'processed':processed}), 200

# Pagamento só é aprovado via webhook — endpoint manual removido intencionalmente
