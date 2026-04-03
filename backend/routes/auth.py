from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from backend.database import get_db
import re, datetime

auth_bp = Blueprint('auth', __name__)

def valid_email(e): return re.match(r'^[^@]+@[^@]+\.[^@]+$', e)

@auth_bp.route('/register', methods=['POST'])
def register():
    d = request.get_json()
    name  = d.get('name','').strip()
    email = d.get('email','').strip().lower()
    pw    = d.get('password','')
    if not name or not email or not pw:
        return jsonify({'error':'Nome, email e senha obrigatórios'}), 400
    if len(pw) < 6:
        return jsonify({'error':'Senha mínimo 6 caracteres'}), 400
    if not valid_email(email):
        return jsonify({'error':'Email inválido'}), 400
    db = get_db()
    if db.execute('SELECT id FROM users WHERE email=?',(email,)).fetchone():
        db.close(); return jsonify({'error':'Email já cadastrado'}), 409
    db.execute('INSERT INTO users(name,email,password_hash,phone,cpf) VALUES(?,?,?,?,?)',
               (name, email, generate_password_hash(pw), d.get('phone',''), d.get('cpf','')))
    db.commit()
    uid = db.execute('SELECT last_insert_rowid()').fetchone()[0]
    db.close()
    return jsonify({'token': create_access_token(identity=str(uid)), 'name': name, 'role':'customer'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    d = request.get_json()
    email = d.get('email','').strip().lower()
    pw    = d.get('password','')
    if not email or not pw:
        return jsonify({'error':'Email e senha obrigatórios'}), 400
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE email=? AND is_active=1',(email,)).fetchone()
    if not user or not check_password_hash(user['password_hash'], pw):
        db.close(); return jsonify({'error':'Email ou senha incorretos'}), 401
    db.execute('UPDATE users SET last_login=CURRENT_TIMESTAMP WHERE id=?',(user['id'],))
    db.commit(); db.close()
    return jsonify({'token': create_access_token(identity=str(user['id'])),
                    'name': user['name'], 'email': user['email'],
                    'role': user['role'], 'message': f'Bem-vindo, {user["name"]}!'})

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    uid = get_jwt_identity()
    db  = get_db()
    u   = db.execute('SELECT id,name,email,phone,cpf,birth_date,gender,avatar,address,city,state,zip_code,role,last_login,created_at FROM users WHERE id=?',(uid,)).fetchone()
    db.close()
    if not u: return jsonify({'error':'Usuário não encontrado'}), 404
    return jsonify(dict(u))

@auth_bp.route('/update-profile', methods=['PUT'])
@jwt_required()
def update_profile():
    uid = get_jwt_identity(); d = request.get_json(); db = get_db()
    db.execute('UPDATE users SET name=?,phone=?,cpf=?,birth_date=?,gender=?,address=?,city=?,state=?,zip_code=?,avatar=? WHERE id=?',
               (d.get('name'),d.get('phone'),d.get('cpf'),d.get('birth_date'),d.get('gender'),
                d.get('address'),d.get('city'),d.get('state'),d.get('zip_code'),d.get('avatar'),uid))
    db.commit(); db.close()
    return jsonify({'message':'Perfil atualizado!'})

@auth_bp.route('/change-password', methods=['PUT'])
@jwt_required()
def change_password():
    uid = get_jwt_identity(); d = request.get_json(); db = get_db()
    u   = db.execute('SELECT password_hash FROM users WHERE id=?',(uid,)).fetchone()
    if not u or not check_password_hash(u['password_hash'], d.get('current_password','')):
        db.close(); return jsonify({'error':'Senha atual incorreta'}), 401
    nw = d.get('new_password','')
    if len(nw) < 6: return jsonify({'error':'Senha mínimo 6 caracteres'}), 400
    db.execute('UPDATE users SET password_hash=? WHERE id=?',(generate_password_hash(nw),uid))
    db.commit(); db.close()
    return jsonify({'message':'Senha alterada!'})

@auth_bp.route('/addresses', methods=['GET'])
@jwt_required()
def get_addresses():
    uid = get_jwt_identity(); db = get_db()
    rows = db.execute('SELECT * FROM user_addresses WHERE user_id=? ORDER BY is_default DESC',(uid,)).fetchall()
    db.close(); return jsonify([dict(r) for r in rows])

@auth_bp.route('/addresses', methods=['POST'])
@jwt_required()
def add_address():
    uid = get_jwt_identity(); d = request.get_json(); db = get_db()
    if d.get('is_default'): db.execute('UPDATE user_addresses SET is_default=0 WHERE user_id=?',(uid,))
    db.execute('INSERT INTO user_addresses(user_id,label,recipient,phone,address,city,state,zip_code,is_default) VALUES(?,?,?,?,?,?,?,?,?)',
               (uid,d.get('label','Casa'),d.get('recipient'),d.get('phone'),
                d.get('address'),d.get('city'),d.get('state'),d.get('zip_code'),1 if d.get('is_default') else 0))
    db.commit(); nid = db.execute('SELECT last_insert_rowid()').fetchone()[0]; db.close()
    return jsonify({'message':'Endereço salvo!','id':nid}), 201

@auth_bp.route('/addresses/<int:aid>', methods=['DELETE'])
@jwt_required()
def del_address(aid):
    uid = get_jwt_identity(); db = get_db()
    db.execute('DELETE FROM user_addresses WHERE id=? AND user_id=?',(aid,uid))
    db.commit(); db.close(); return jsonify({'message':'Removido!'})

@auth_bp.route('/cards', methods=['GET'])
@jwt_required()
def get_cards():
    uid = get_jwt_identity(); db = get_db()
    rows = db.execute('SELECT id,label,brand,last4,holder_name,expiry,is_default FROM user_cards WHERE user_id=? ORDER BY is_default DESC',(uid,)).fetchall()
    db.close(); return jsonify([dict(r) for r in rows])

@auth_bp.route('/cards', methods=['POST'])
@jwt_required()
def add_card():
    uid = get_jwt_identity(); d = request.get_json(); db = get_db()
    if d.get('is_default'): db.execute('UPDATE user_cards SET is_default=0 WHERE user_id=?',(uid,))
    db.execute('INSERT INTO user_cards(user_id,label,brand,last4,holder_name,expiry,is_default) VALUES(?,?,?,?,?,?,?)',
               (uid,d.get('label'),d.get('brand'),d.get('last4'),d.get('holder_name'),d.get('expiry'),1 if d.get('is_default') else 0))
    db.commit(); nid = db.execute('SELECT last_insert_rowid()').fetchone()[0]; db.close()
    return jsonify({'message':'Cartão salvo!','id':nid}), 201

@auth_bp.route('/cards/<int:cid>', methods=['DELETE'])
@jwt_required()
def del_card(cid):
    uid = get_jwt_identity(); db = get_db()
    db.execute('DELETE FROM user_cards WHERE id=? AND user_id=?',(cid,uid))
    db.commit(); db.close(); return jsonify({'message':'Removido!'})
