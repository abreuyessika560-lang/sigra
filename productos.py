from conexion import db


def _safe_num(v, default=0.0):
    try:
        if v is None:
            return float(default)
        if isinstance(v, (int, float)):
            return float(v)
        s = str(v).strip()
        if s == "":
            return float(default)
        return float(s)
    except Exception:
        return float(default)


# Crear o agregar producto
def agregar_producto(id, nombre, descripcion, precio_compra, precio_venta, stock, proveedor, ultima_actualizacion):
    ref = db.reference(f'costo_productos/{id}')
    # Normalizar valores numéricos
    precio_compra_val = _safe_num(precio_compra, 0.0)
    precio_venta_val = _safe_num(precio_venta, 0.0)
    stock_val = _safe_num(stock, 0.0)

    monto_por_100g = precio_compra_val
    monto_total = round((stock_val / 100.0) * monto_por_100g, 6) if stock_val > 0 and monto_por_100g > 0 else 0.0

    ref.set({
        "nombre": nombre,
        "descripcion": descripcion,
        "precio_compra": precio_compra_val,
        "precio_venta": precio_venta_val,
        "stock": stock_val,
        "proveedor": proveedor,
        "ultima_actualizacion": ultima_actualizacion,
        "monto_por_100g": monto_por_100g,
        "monto_total": monto_total
    })

# Leer producto por ID
def leer_producto(id):
    ref = db.reference(f'costo_productos/{id}')
    return ref.get()

# Leer todos los productos
def leer_todos_productos():
    ref = db.reference('costo_productos')
    return ref.get()

# Actualizar stock
def actualizar_stock(id, nuevo_stock, ultima_actualizacion):
    ref = db.reference(f'costo_productos/{id}')
    # Actualizar stock y recalcular monto_total si existe monto_por_100g
    producto = ref.get() or {}
    monto_por_100g = _safe_num(producto.get("monto_por_100g", 0.0), 0.0)
    nuevo_stock_val = _safe_num(nuevo_stock, 0.0)
    datos = {
        "stock": nuevo_stock_val,
        "ultima_actualizacion": ultima_actualizacion
    }
    if monto_por_100g > 0 and nuevo_stock_val > 0:
        datos["monto_total"] = round((nuevo_stock_val / 100.0) * monto_por_100g, 6)
    ref.update(datos)

# Actualizar información completa de un producto
def actualizar_producto(id, datos_actualizados: dict):
    ref = db.reference(f'costo_productos/{id}')  # ← corregido
    # Si se actualiza precio_compra/precio_venta/stock, mantener monto_por_100g y monto_total en sync
    producto = ref.get() or {}
    updates = dict(datos_actualizados)

    # Normalizar si vienen valores numéricos como strings
    if "precio_compra" in updates:
        updates["precio_compra"] = _safe_num(updates.get("precio_compra"), producto.get("precio_compra", 0.0))
        updates["monto_por_100g"] = updates["precio_compra"]

    if "precio_venta" in updates:
        updates["precio_venta"] = _safe_num(updates.get("precio_venta"), producto.get("precio_venta", 0.0))

    if "stock" in updates:
        updates["stock"] = _safe_num(updates.get("stock"), producto.get("stock", 0.0))

    # Recalcular monto_total si tenemos monto_por_100g o precio_compra
    mp100 = _safe_num(updates.get("monto_por_100g", producto.get("monto_por_100g", 0.0)), 0.0)
    st_val = _safe_num(updates.get("stock", producto.get("stock", 0.0)), 0.0)
    if mp100 > 0 and st_val > 0:
        updates["monto_total"] = round((st_val / 100.0) * mp100, 6)

    ref.update(updates)

# Eliminar producto
def eliminar_producto(id):
    ref = db.reference(f'costo_productos/{id}')
    ref.delete()
