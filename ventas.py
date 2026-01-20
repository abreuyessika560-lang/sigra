from conexion import db

# Crear o agregar una venta
def agregar_venta(
    id_venta,
    id_cliente,
    fecha,
    total_venta,
    estado,
    tipo_pago,
    nombre_producto,
    cantidad_vendida,
    nombre_cliente,
    cedula_cliente
):
    ref = db.reference(f"ventas/{id_venta}")
    ref.set({
        "id_venta": id_venta,
        "id_cliente": id_cliente,
        "nombre_cliente": nombre_cliente,
        "cedula_cliente": cedula_cliente,
        "fecha": fecha,
        "total_venta": total_venta,
        "estado": estado,
        "tipo_pago": tipo_pago,
        "nombre_producto": nombre_producto,
        "cantidad_vendida": cantidad_vendida
    })

# Leer una venta por ID
def leer_venta(id_venta):
    ref = db.reference(f"ventas/{id_venta}")
    return ref.get()

# Leer todas las ventas
def leer_todas_ventas():
    ref = db.reference("ventas")
    return ref.get()

# Actualizar estado de una venta
def actualizar_estado(id_venta, nuevo_estado):
    ref = db.reference(f"ventas/{id_venta}/estado")
    ref.set(nuevo_estado)

# Actualizar tipo de pago
def actualizar_tipo_pago(id_venta, nuevo_tipo_pago):
    ref = db.reference(f"ventas/{id_venta}/tipo_pago")
    ref.set(nuevo_tipo_pago)

# Actualizar nombre del cliente
def actualizar_nombre_cliente(id_venta, nuevo_nombre):
    ref = db.reference(f"ventas/{id_venta}/nombre_cliente")
    ref.set(nuevo_nombre)

# Actualizar cédula del cliente
def actualizar_cedula_cliente(id_venta, nueva_cedula):
    ref = db.reference(f"ventas/{id_venta}/cedula_cliente")
    ref.set(nueva_cedula)

# Actualizar nombre del producto
def actualizar_nombre_producto(id_venta, nuevo_producto):
    ref = db.reference(f"ventas/{id_venta}/nombre_producto")
    ref.set(nuevo_producto)

# Eliminar una venta
def eliminar_venta(id_venta):
    ref = db.reference(f"ventas/{id_venta}")
    ref.delete()
