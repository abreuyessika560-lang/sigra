from conexion import db

# Crear o agregar un registro de costo de producto
def agregar_costo_producto(
    id_compra,
    id_producto,
    nombre_producto,
    fecha_compra,
    cantidad_comprada,    # en gramos
    monto_por_100g,       # monto de compra por cada 100 g
    monto_total,          # monto total calculado automáticamente
    monto_venta,          # monto de venta por cada 100 g
    id_proveedor,
    nombre_proveedor,
    numero_factura
):
    ref = db.reference(f"costo_productos/{id_compra}")
    ref.set({
        "id_compra": id_compra,
        "id_producto": id_producto,
        "nombre_producto": nombre_producto,
        "fecha_compra": fecha_compra,
        "cantidad_comprada": cantidad_comprada,   # 👈 nombre consistente
        "monto_por_100g": monto_por_100g,
        # Guardar también con nombre común `precio_venta` para compatibilidad
        "precio_venta": monto_venta if monto_venta is not None else (monto_por_100g or 0.0),
        "monto_total": monto_total,
        "monto_venta": monto_venta,
        "id_proveedor": id_proveedor,
        "nombre_proveedor": nombre_proveedor,
        "numero_factura": numero_factura
    })

# Leer un costo de producto por ID de compra
def leer_costo_producto(id_compra):
    ref = db.reference(f"costo_productos/{id_compra}")
    costo = ref.get()
    return costo if isinstance(costo, dict) else {}

# Leer todos los costos de productos (siempre lista de dicts)
def leer_todos_costos():
    ref = db.reference("costo_productos")
    costos = ref.get()
    if isinstance(costos, dict):
        return list(costos.values())   # 👈 dict → lista de dicts
    elif isinstance(costos, list):
        return costos                  # 👈 lista → lista
    else:
        return []                      # 👈 int/None → lista vacía
