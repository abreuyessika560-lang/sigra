from conexion import db

# Inserta un producto de prueba con campo de precio por 100g
producto = {
    "nombre": "Producto Prueba",
    "descripcion": "Producto para pruebas",
    "precio_compra": 5.0,
    "precio_venta": 12.0,   # precio por 100g
    "monto_venta": 12.0,    # duplicado para compatibilidad
    "monto_por_100g": 12.0, # duplicado para compatibilidad
    "stock": 10000,
    "proveedor": "Proveedor Test",
    "ultima_actualizacion": "2026-01-20"
}
ref = db.reference('costo_productos')
new_ref = ref.push()
new_ref.set(producto)
print('Producto insertado con id:', new_ref.key)
print('Nombre:', producto['nombre'], 'precio_por_100g:', producto['precio_venta'])
