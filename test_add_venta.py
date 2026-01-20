from conexion import db
from ventas import agregar_venta, leer_venta

# Buscar un producto con precio
productos = db.reference('costo_productos').get()
prod_id = None
precio = None
if isinstance(productos, dict):
    for pid, datos in productos.items():
        if not isinstance(datos, dict):
            continue
        # campos posibles
        for campo in ('monto_venta', 'precio_venta', 'monto_por_100g'):
            if datos.get(campo) is not None:
                try:
                    precio = float(datos.get(campo) or 0)
                except Exception:
                    precio = None
                if precio is not None:
                    prod_id = pid
                    nombre = datos.get('nombre') or ''
                    break
        if prod_id:
            break

if not prod_id:
    print('No se encontró producto con precio en costo_productos. Abortando prueba.')
    raise SystemExit(1)

cantidad = 250  # gramos
precio_por_100g = precio
total_calculado = (cantidad / 100.0) * precio_por_100g

# Generar id con push
id_venta = db.reference('ventas').push().key

agregar_venta(
    id_venta=id_venta,
    id_cliente='test_cliente',
    fecha='2026-01-20',
    total_venta=float(total_calculado),
    estado='Pagada',
    tipo_pago='Efectivo',
    nombre_producto=nombre,
    cantidad_vendida=int(cantidad),
    nombre_cliente='Cliente Test',
    cedula_cliente='00000000'
)

reg = leer_venta(id_venta)
print('ID:', id_venta)
print('Calculado:', total_calculado)
print('Guardado en Firebase:', reg)

if reg and isinstance(reg, dict):
    stored = reg.get('total_venta')
    print('total_venta en registro:', stored)
    try:
        stored_f = float(stored)
    except Exception:
        stored_f = None
    if stored_f is not None and abs(stored_f - total_calculado) < 0.01:
        print('OK: total_venta coincide con cálculo')
    else:
        print('ERROR: total_venta NO coincide con cálculo')
else:
    print('ERROR: no se pudo leer el registro de venta')
