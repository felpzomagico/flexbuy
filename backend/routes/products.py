from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from backend.database import get_db
import json, re

products_bp = Blueprint('products', __name__)

def slugify(t):
    for a,b in [('á','a'),('ã','a'),('â','a'),('à','a'),('é','e'),('ê','e'),
                ('í','i'),('ó','o'),('õ','o'),('ô','o'),('ú','u'),('ç','c')]:
        t = t.lower().replace(a,b)
    return re.sub(r'[\s]+','-', re.sub(r'[^a-z0-9\s-]','', t)).strip('-')

def is_admin():
    try:
        verify_jwt_in_request()
        uid = get_jwt_identity(); db = get_db()
        u = db.execute('SELECT role FROM users WHERE id=?',(uid,)).fetchone()
        db.close(); return u and u['role'] == 'admin'
    except: return False

def strip_private(p):
    for k in ('supplier_url','supplier_id','cost_price'): p.pop(k,None)
    return p

# ── PUBLIC ────────────────────────────────────────────────────
@products_bp.route('/', methods=['GET'])
def list_products():
    db = get_db()
    page      = int(request.args.get('page',1))
    per_page  = int(request.args.get('per_page',20))
    category  = request.args.get('category','')
    search    = request.args.get('search','')
    featured  = request.args.get('featured','')
    bestseller= request.args.get('bestseller','')
    sort      = request.args.get('sort','newest')
    offset    = (page-1)*per_page

    q = "SELECT p.*,c.name as category_name,c.slug as category_slug,c.icon as category_icon FROM products p LEFT JOIN categories c ON p.category_id=c.id WHERE p.is_active=1"
    params = []
    if category:
        q += " AND (c.slug=? OR CAST(c.id AS TEXT)=?)"
        params += [category, category]
    if search:
        q += " AND (p.name LIKE ? OR p.tags LIKE ?)"
        params += [f'%{search}%',f'%{search}%']
    if featured == '1': q += " AND p.is_featured=1"
    if bestseller == '1': q += " AND p.is_bestseller=1"

    sort_map = {'price_asc':'p.price ASC','price_desc':'p.price DESC',
                'rating':'p.rating DESC','sold':'p.sold_count DESC','newest':'p.created_at DESC'}
    q += f" ORDER BY {sort_map.get(sort,'p.created_at DESC')}"

    total = db.execute(q.replace("SELECT p.*,c.name as category_name,c.slug as category_slug,c.icon as category_icon","SELECT COUNT(*)").split('ORDER BY')[0], params).fetchone()[0]
    rows  = db.execute(q + " LIMIT ? OFFSET ?", params+[per_page,offset]).fetchall()
    db.close()

    prods = [strip_private({**dict(r), 'images':json.loads(r['images'] or '[]'), 'tags':json.loads(r['tags'] or '[]')}) for r in rows]
    return jsonify({'products':prods,'total':total,'page':page,'pages':(total+per_page-1)//per_page})

@products_bp.route('/<slug>', methods=['GET'])
def get_product(slug):
    db = get_db()
    row = db.execute("SELECT p.*,c.name as category_name,c.slug as category_slug,c.icon as category_icon FROM products p LEFT JOIN categories c ON p.category_id=c.id WHERE (p.slug=? OR CAST(p.id AS TEXT)=?) AND p.is_active=1",(slug,slug)).fetchone()
    db.close()
    if not row: return jsonify({'error':'Produto não encontrado'}), 404
    p = strip_private({**dict(row),'images':json.loads(row['images'] or '[]'),'tags':json.loads(row['tags'] or '[]')})
    return jsonify(p)

@products_bp.route('/<int:pid>/reviews', methods=['GET'])
def get_reviews(pid):
    db = get_db()
    rows = db.execute("SELECT r.*,u.name as user_name FROM reviews r LEFT JOIN users u ON r.user_id=u.id WHERE r.product_id=? ORDER BY r.created_at DESC",(pid,)).fetchall()
    db.close(); return jsonify([dict(r) for r in rows])

@products_bp.route('/<int:pid>/reviews', methods=['POST'])
@jwt_required()
def add_review(pid):
    uid = get_jwt_identity(); d = request.get_json()
    comment = d.get('comment','').strip()
    if not comment: return jsonify({'error':'Comentário obrigatório'}), 400
    db = get_db()
    db.execute('INSERT INTO reviews(product_id,user_id,rating,comment) VALUES(?,?,?,?)',(pid,uid,int(d.get('rating',5)),comment))
    avg = db.execute('SELECT AVG(rating),COUNT(*) FROM reviews WHERE product_id=?',(pid,)).fetchone()
    db.execute('UPDATE products SET rating=?,review_count=? WHERE id=?',(round(avg[0],1),avg[1],pid))
    db.commit(); db.close()
    return jsonify({'message':'Avaliação enviada!'}), 201

@products_bp.route('/<int:pid>/specs', methods=['GET'])
def get_specs(pid):
    db = get_db()
    rows = db.execute('SELECT spec_key,spec_value FROM product_specs WHERE product_id=? ORDER BY sort_order',(pid,)).fetchall()
    db.close(); return jsonify([dict(r) for r in rows])

@products_bp.route('/wishlist', methods=['GET'])
@jwt_required()
def get_wishlist():
    uid = get_jwt_identity(); db = get_db()
    rows = db.execute("SELECT p.id,p.name,p.slug,p.price,p.original_price,p.images,c.name as category_name,c.icon as category_icon FROM wishlist w JOIN products p ON w.product_id=p.id LEFT JOIN categories c ON p.category_id=c.id WHERE w.user_id=? AND p.is_active=1",(uid,)).fetchall()
    db.close()
    return jsonify([{**dict(r),'images':json.loads(r['images'] or '[]')} for r in rows])

@products_bp.route('/wishlist/<int:pid>', methods=['POST'])
@jwt_required()
def toggle_wishlist(pid):
    uid = get_jwt_identity(); db = get_db()
    ex = db.execute('SELECT id FROM wishlist WHERE user_id=? AND product_id=?',(uid,pid)).fetchone()
    if ex: db.execute('DELETE FROM wishlist WHERE user_id=? AND product_id=?',(uid,pid)); action='removed'
    else:  db.execute('INSERT INTO wishlist(user_id,product_id) VALUES(?,?)',(uid,pid)); action='added'
    db.commit(); db.close(); return jsonify({'action':action})

# ── ADMIN ─────────────────────────────────────────────────────
@products_bp.route('/admin/list', methods=['GET'])
def admin_list():
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db()
    rows = db.execute("SELECT p.*,c.name as category_name,s.name as supplier_name FROM products p LEFT JOIN categories c ON p.category_id=c.id LEFT JOIN suppliers s ON p.supplier_id=s.id ORDER BY p.created_at DESC").fetchall()
    db.close()
    return jsonify([{**dict(r),'images':json.loads(r['images'] or '[]'),'tags':json.loads(r['tags'] or '[]')} for r in rows])

@products_bp.route('/admin/create', methods=['POST'])
def admin_create():
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    d = request.get_json()
    if not d.get('name') or not d.get('price'): return jsonify({'error':'Nome e preço obrigatórios'}), 400
    slug = slugify(d['name']); db = get_db()
    if db.execute('SELECT id FROM products WHERE slug=?',(slug,)).fetchone():
        slug = f"{slug}-{db.execute('SELECT COUNT(*) FROM products').fetchone()[0]}"
    db.execute("""INSERT INTO products(name,slug,description,price,original_price,cost_price,stock,images,category_id,supplier_id,supplier_url,tags,is_active,is_featured,is_bestseller,shipping_days)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (d['name'],slug,d.get('description'),float(d['price']),
         float(d.get('original_price') or 0) or None, float(d.get('cost_price') or 0) or None,
         int(d.get('stock',999)), json.dumps(d.get('images',[])),
         d.get('category_id'), d.get('supplier_id'), d.get('supplier_url'),
         json.dumps(d.get('tags',[])),
         1 if d.get('is_active',True) else 0,
         1 if d.get('is_featured') else 0,
         1 if d.get('is_bestseller') else 0,
         d.get('shipping_days','3-7 dias')))
    db.commit(); nid = db.execute('SELECT last_insert_rowid()').fetchone()[0]; db.close()
    return jsonify({'message':'Produto criado!','id':nid}), 201

@products_bp.route('/admin/<int:pid>', methods=['PUT'])
def admin_update(pid):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    d = request.get_json(); db = get_db()
    db.execute("""UPDATE products SET name=?,description=?,price=?,original_price=?,cost_price=?,
        stock=?,images=?,category_id=?,supplier_id=?,supplier_url=?,tags=?,
        is_active=?,is_featured=?,is_bestseller=?,shipping_days=? WHERE id=?""",
        (d['name'],d.get('description'),float(d['price']),
         float(d.get('original_price') or 0) or None, float(d.get('cost_price') or 0) or None,
         int(d.get('stock',999)), json.dumps(d.get('images',[])),
         d.get('category_id'), d.get('supplier_id'), d.get('supplier_url'),
         json.dumps(d.get('tags',[])),
         1 if d.get('is_active',True) else 0,
         1 if d.get('is_featured') else 0,
         1 if d.get('is_bestseller') else 0,
         d.get('shipping_days','3-7 dias'), pid))
    db.commit(); db.close(); return jsonify({'message':'Produto atualizado!'})

@products_bp.route('/admin/<int:pid>', methods=['DELETE'])
def admin_delete(pid):
    if not is_admin(): return jsonify({'error':'Acesso negado'}), 403
    db = get_db()
    # Remove registros dependentes antes para evitar erro de FK
    db.execute('DELETE FROM product_specs WHERE product_id=?', (pid,))
    db.execute('DELETE FROM reviews WHERE product_id=?', (pid,))
    db.execute('DELETE FROM wishlist WHERE product_id=?', (pid,))
    db.execute('DELETE FROM products WHERE id=?', (pid,))
    db.commit(); db.close(); return jsonify({'message':'Produto excluído permanentemente!'})
