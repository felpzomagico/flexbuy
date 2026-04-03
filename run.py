#!/usr/bin/env python3
"""
FlexBuy V3 — E-commerce Dropshipping
Autor: Sistema para Pedro Felipe
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from backend.app import app

if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════╗
║       FlexBuy V3 — E-commerce Drop           ║
║   Compre fácil, receba sem espera.           ║
╠══════════════════════════════════════════════╣
║  Loja:  http://localhost:5000                ║
║  Admin: http://localhost:5000/admin          ║
║  Email: admin@flexbuy.com.br                 ║
║  Senha: admin123                             ║
╠══════════════════════════════════════════════╣
║  Webhook PIX/Boleto:                         ║
║  POST /api/orders/webhook/payment            ║
╚══════════════════════════════════════════════╝
    """)
    app.run(debug=True, port=5000, host='0.0.0.0')
