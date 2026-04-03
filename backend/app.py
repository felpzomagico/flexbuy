import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from backend.database import init_db, seed_db

BASE  = os.path.dirname(os.path.dirname(__file__))
FRONT = os.path.join(BASE, 'frontend')
ADMIN = os.path.join(FRONT, 'admin')

def create_app():
    app = Flask(__name__, static_folder=FRONT, static_url_path='')
    app.config['SECRET_KEY']                 = 'flexbuy-secret-pedro-2024-v3-xk9'
    app.config['JWT_SECRET_KEY']             = 'flexbuy-jwt-pedro-2024-v3-xk9mz'
    app.config['JWT_ACCESS_TOKEN_EXPIRES']   = False

    CORS(app, origins='*')
    JWTManager(app)

    init_db(); seed_db()

    from backend.routes.auth     import auth_bp
    from backend.routes.products import products_bp
    from backend.routes.orders   import orders_bp
    from backend.routes.admin    import admin_bp

    app.register_blueprint(auth_bp,     url_prefix='/api/auth')
    app.register_blueprint(products_bp, url_prefix='/api/products')
    app.register_blueprint(orders_bp,   url_prefix='/api/orders')
    app.register_blueprint(admin_bp,    url_prefix='/api/admin')

    # Páginas do site
    @app.route('/')
    def index(): return send_from_directory(FRONT, 'index.html')
    @app.route('/carrinho')
    def cart(): return send_from_directory(FRONT, 'cart.html')
    @app.route('/checkout')
    def checkout(): return send_from_directory(FRONT, 'checkout.html')
    @app.route('/login')
    def login(): return send_from_directory(FRONT, 'login.html')
    @app.route('/rastreamento')
    def tracking(): return send_from_directory(FRONT, 'tracking.html')
    @app.route('/perfil')
    def perfil(): return send_from_directory(FRONT, 'perfil.html')
    @app.route('/pedidos')
    def pedidos(): return send_from_directory(FRONT, 'pedidos.html')
    @app.route('/sobre')
    def sobre(): return send_from_directory(FRONT, 'sobre.html')
    @app.route('/termos')
    def termos(): return send_from_directory(FRONT, 'termos.html')
    @app.route('/privacidade')
    def privacidade(): return send_from_directory(FRONT, 'privacidade.html')
    @app.route('/cookies')
    def cookies_page(): return send_from_directory(FRONT, 'cookies.html')
    @app.route('/fale-conosco')
    def fale_conosco(): return send_from_directory(FRONT, 'fale-conosco.html')

    @app.route('/produto/<slug>')
    def product_page(slug): return send_from_directory(FRONT, 'product.html')

    @app.route('/admin')
    @app.route('/admin/')
    def admin_index(): return send_from_directory(ADMIN, 'index.html')

    @app.route('/admin/<path:p>')
    def admin_pages(p): return send_from_directory(ADMIN, p)

    @app.errorhandler(404)
    def not_found(e): return send_from_directory(FRONT, 'index.html')

    return app

app = create_app()
if __name__ == '__main__': app.run(debug=True, port=5000, host='0.0.0.0')
