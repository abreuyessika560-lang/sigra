from conexion import db

# Crear o agregar producto
def agregar_producto(id, nombre, precio_costo, precio_venta, stock):
    ref = db.reference(f'costo_productos/{id}')
    ref.set({
        "nombre": nombre,
        "precio_costo": precio_costo,
        "precio_venta": precio_venta,
        "stock": stock
    })

# Leer producto por ID
def leer_producto(id):
    ref = db.reference(f'costo_productos/{id}')
    return ref.get()

# Actualizar solo el stock de un producto
def actualizar_stock(id, nuevo_stock):
    ref = db.reference(f'costo_productos/{id}')
    ref.update({"stock": nuevo_stock})  # ← corregido para no sobrescribir otros campos

# Eliminar producto
def eliminar_producto(id):
    ref = db.reference(f'costo_productos/{id}')
    ref.delete()
