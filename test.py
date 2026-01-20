from inventario import agregar_producto, leer_producto, actualizar_stock, eliminar_producto

# Agregar producto
agregar_producto("001", "Zapatos rojos", 20, 35, 10)

# Leer producto
print("Producto leído:", leer_producto("001"))

# Actualizar stock
actualizar_stock("001", 5)
print("Stock actualizado:", leer_producto("001"))

# Eliminar producto
eliminar_producto("001")
print("Producto eliminado:", leer_producto("001"))
