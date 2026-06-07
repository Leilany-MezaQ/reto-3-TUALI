"""Datos sembrados basados en el dossier (portafolio Coca-Cola/Arca, Gana con Tuali,
protopersonas Fernanda/Raúl/Rosario). Permite demo sin servicios externos."""
import time

NOW = int(time.time())
DAY = 86400


def seed_data() -> dict[str, list[dict]]:
    products = [
        # id, nombre, categoria, precio, paquetes_disp, rotacion(0-1), imagen(emoji-less icon key)
        {"_id": "p_coca2l",  "nombre": "Coca-Cola Sin Azúcar 2L (4 pzas)", "categoria": "Refrescos", "precio": 108.49, "stock": 120, "rotacion": 0.95, "icon": "bottle", "color": "#E31837"},
        {"_id": "p_coca600", "nombre": "Coca-Cola 600ml (12 pzas)",        "categoria": "Refrescos", "precio": 124.00, "stock": 90,  "rotacion": 0.92, "icon": "bottle", "color": "#E31837"},
        {"_id": "p_fanta",   "nombre": "Fanta Naranja 600ml (12 pzas)",    "categoria": "Refrescos", "precio": 118.00, "stock": 60,  "rotacion": 0.70, "icon": "bottle", "color": "#FF7A00"},
        {"_id": "p_sprite",  "nombre": "Sprite 500ml (12 pzas)",           "categoria": "Refrescos", "precio": 112.00, "stock": 55,  "rotacion": 0.68, "icon": "bottle", "color": "#1F8A4C"},
        {"_id": "p_ciel",    "nombre": "Ciel Agua Purificada 600ml (24 pzas)", "categoria": "Agua", "precio": 196.00, "stock": 200, "rotacion": 0.88, "icon": "water", "color": "#2D9CDB"},
        {"_id": "p_pwrade",  "nombre": "Powerade Azul 500ml (12 pzas)",    "categoria": "Deportivas", "precio": 168.00, "stock": 40, "rotacion": 0.62, "icon": "drink", "color": "#2F80ED"},
        {"_id": "p_valle",   "nombre": "Del Valle Durazno 413ml (12 pzas)", "categoria": "Jugos", "precio": 132.00, "stock": 48, "rotacion": 0.55, "icon": "juice", "color": "#EB5757"},
        {"_id": "p_fuze",    "nombre": "Fuze Tea Negro 600ml (12 pzas)",   "categoria": "Té", "precio": 138.00, "stock": 35, "rotacion": 0.48, "icon": "tea", "color": "#B58A3C"},
        {"_id": "p_monster", "nombre": "Monster Energy 473ml (12 pzas)",   "categoria": "Energéticos", "precio": 380.00, "stock": 25, "rotacion": 0.58, "icon": "energy", "color": "#3DDC84"},
        {"_id": "p_topo",    "nombre": "Topo Chico 355ml (24 pzas)",       "categoria": "Agua", "precio": 210.00, "stock": 30, "rotacion": 0.45, "icon": "water", "color": "#2D9CDB"},
    ]

    promotions = [
        {"_id": "promo_3x2coca", "titulo": "3x2 en Coca-Cola 2L", "mecanica": "Lleva 3 paquetes y paga 2",
         "productos": ["p_coca2l"], "descuento_pct": 33, "vigencia_fin": NOW + 7 * DAY, "etiqueta": "verde"},
        {"_id": "promo_fanta",   "titulo": "Fanta + Sprite -15%", "mecanica": "Compra mixta de cítricos y ahorra 15%",
         "productos": ["p_fanta", "p_sprite"], "descuento_pct": 15, "vigencia_fin": NOW + 5 * DAY, "etiqueta": "verde"},
        {"_id": "promo_ciel",    "titulo": "Ciel 24 pzas precio especial", "mecanica": "Precio rebajado por volumen",
         "productos": ["p_ciel"], "descuento_pct": 10, "vigencia_fin": NOW + 10 * DAY, "etiqueta": "verde"},
    ]

    coupons = [
        {"_id": "cup_bienvenida", "codigo": "CRECE50", "desc": "$50 MXN en tu próximo pedido +$800",
         "min_pedido": 800, "monto": 50, "vigencia_fin": NOW + 14 * DAY, "user": "all"},
        {"_id": "cup_energ", "codigo": "ENERGIA20", "desc": "20% en Energéticos (impulsa ticket)",
         "min_pedido": 0, "monto_pct": 20, "categoria": "Energéticos", "vigencia_fin": NOW + 6 * DAY, "user": "all"},
    ]

    # Usuarios = protopersonas
    users = [
        {"_id": "u_fernanda", "telefono": "5211111111", "password": "demo1234", "nombre": "Fernanda Cavazos",
         "negocio": "Abarrotes El Baby", "rol": "Madre emprendedora", "credito": 5000.0, "credito_usado": 1200.0,
         "wake_word": "hola tuali", "accesibilidad": {"fontSize": "normal", "lineHeight": "normal", "daltonismo": "off", "altoContraste": False},
         "meta": None},
        {"_id": "u_raul", "telefono": "5212222222", "password": "demo1234", "nombre": "Raúl Osorio",
         "negocio": "Tienda Don Raúl", "rol": "Dueño apoyado", "credito": 4000.0, "credito_usado": 900.0,
         "wake_word": "hola tuali", "accesibilidad": {"fontSize": "grande", "lineHeight": "amplio", "daltonismo": "off", "altoContraste": True},
         "meta": None},
        {"_id": "u_rosario", "telefono": "5213333333", "password": "demo1234", "nombre": "Rosario Domínguez",
         "negocio": "Miscelánea Rosario", "rol": "Familiar comprometida", "credito": 3500.0, "credito_usado": 700.0,
         "wake_word": "hola tuali", "accesibilidad": {"fontSize": "normal", "lineHeight": "normal", "daltonismo": "off", "altoContraste": False},
         "meta": None},
    ]

    orders = [
        {"_id": "o_3005", "user": "u_fernanda", "folio": "3005682006", "fecha": NOW - 6 * DAY,
         "items": [{"pid": "p_coca2l", "qty": 4}, {"pid": "p_ciel", "qty": 2}],
         "total": 7065.45, "estado": "entregado", "eta": NOW - 4 * DAY},
        {"_id": "o_3006", "user": "u_fernanda", "folio": "3006065275", "fecha": NOW - 2 * DAY,
         "items": [{"pid": "p_coca600", "qty": 3}, {"pid": "p_fanta", "qty": 1}],
         "total": 4493.00, "estado": "en_camino", "eta": NOW + 1 * DAY},
        {"_id": "o_2999", "user": "u_raul", "folio": "2999114000", "fecha": NOW - 9 * DAY,
         "items": [{"pid": "p_coca600", "qty": 2}, {"pid": "p_sprite", "qty": 1}],
         "total": 3120.00, "estado": "entregado", "eta": NOW - 7 * DAY},
    ]

    loyalty = [
        {"_id": "l_fernanda", "user": "u_fernanda", "puntos": 575, "retos": [
            {"id": "r_coca", "titulo": "Compra 5 paquetes de Coca-Cola", "progreso": 4, "objetivo": 5, "puntos": 100, "activo": True}],
         "canjes": []},
        {"_id": "l_raul", "user": "u_raul", "puntos": 156, "retos": [], "canjes": []},
        {"_id": "l_rosario", "user": "u_rosario", "puntos": 240, "retos": [], "canjes": []},
    ]

    return {
        "products": products,
        "promotions": promotions,
        "coupons": coupons,
        "users": users,
        "orders": orders,
        "loyalty_points": loyalty,
    }
