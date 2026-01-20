from conexion import db

# Crear o agregar cliente
def agregar_cliente(id_cliente, nombre, apellido, cedula, telefono, email, direccion_corta, fecha_registro):
    ref = db.reference(f'clientes/{id_cliente}')
    ref.set({
        "nombre": nombre,
        "apellido": apellido,
        "cedula": cedula,
        "telefono": telefono,
        "email": email,
        "direccion_corta": direccion_corta,
        "fecha_registro": fecha_registro
    })

# Leer cliente por ID
def leer_cliente(id_cliente):
    ref = db.reference(f'clientes/{id_cliente}')
    return ref.get()

# Leer todos los clientes
def leer_todos_clientes():
    ref = db.reference('clientes')
    return ref.get()

# Actualizar información de un cliente
def actualizar_cliente(id_cliente, datos_actualizados: dict):
    ref = db.reference(f'clientes/{id_cliente}')
    ref.update(datos_actualizados)

# Eliminar cliente
def eliminar_cliente(id_cliente):
    ref = db.reference(f'clientes/{id_cliente}')
    ref.delete()
