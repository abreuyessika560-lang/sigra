import streamlit as st
import pandas as pd
import plotly.express as px
import firebase_admin
import json
from productos import agregar_producto, leer_producto, leer_todos_productos, eliminar_producto
from ventas import agregar_venta, leer_venta, leer_todas_ventas
from clientes import agregar_cliente, leer_cliente, leer_todos_clientes
from costos import agregar_costo_producto, leer_todos_costos
from firebase_admin import credentials, db

# --- Inicializar Firebase ---
if not firebase_admin._apps:
    cred = credentials.Certificate("ruta/a/tu/archivo-de-credenciales.json")  # ← reemplaza con tu ruta real
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://proyecto-sigra-default-rtdb.firebaseio.com/'
    })

# --- Configuración de página ---
st.set_page_config(page_title="SIGRA Dashboard", layout="wide")

# --- Estilos CSS para sidebar y botones ---
st.markdown("""
    <style>
    /* Fondo del sidebar */
    [data-testid="stSidebar"] {
        background-color: #2C2F48;
        padding: 20px;
    }
    /* Título SIGRA grande */
    [data-testid="stSidebar"] h1 {
        font-size: 32px;
        color: #F5C8C8;
        font-family: 'Poppins', sans-serif;
        text-align: center;
        margin-bottom: 10px;
    }
    /* Subtítulo grande */
    [data-testid="stSidebar"] h2 {
        font-size: 18px;
        color: white;
        font-family: 'Poppins', sans-serif;
        text-align: center;
        margin-bottom: 20px;
    }
    /* Botones personalizados */
    .sidebar-button {
        display: block;
        width: 100%;
        padding: 12px;
        margin: 8px 0;
        background-color: #F5C8C8;
        color: #000000;
        font-weight: bold;
        text-align: center;
        border-radius: 10px;
        border: none;
        cursor: pointer;
        font-family: 'Poppins', sans-serif;
    }
    .sidebar-button:hover {
        background-color: #553CDC;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# --- Sidebar jerárquico con navegación persistente ---
st.sidebar.markdown("<h1>SIGRA</h1>", unsafe_allow_html=True)
st.sidebar.markdown("<h2>Sistema integral de gestión retail y atención automatizada</h2>", unsafe_allow_html=True)

# Opciones del menú
menu_opciones = ["Dashboard", "Gestion de ventas", "Costos", "Inventario"]

# Renderizar botones en el sidebar
seleccion = None
for opcion in menu_opciones:
    if st.sidebar.button(opcion, key=opcion):
        seleccion = opcion

# Valor por defecto si no se ha seleccionado nada
if not seleccion:
    seleccion = "Dashboard"

# --- Contenido dinámico por sección ---
st.title(f"{seleccion}")


#----i------------------------------------------------------------------------------------------------
if seleccion == "Dashboard":
    st.markdown("## Bienvenido ")

    # --- Datos de ventas, productos y costos ---
    ventas = leer_todas_ventas()
    productos = leer_todos_productos()
    costos = leer_todos_costos()

    # --- Crear DataFrames seguros ---
    def safe_to_df(obj):
        if isinstance(obj, list):
            if len(obj) == 0:
                return pd.DataFrame()
            if all(isinstance(v, dict) for v in obj):
                return pd.DataFrame(obj)
            return pd.DataFrame({"value": obj})
        if isinstance(obj, dict):
            vals = list(obj.values())
            if vals and all(isinstance(v, dict) for v in vals):
                return pd.DataFrame.from_dict(obj, orient="index")
            rows = []
            for k, v in obj.items():
                if isinstance(v, dict):
                    rows.append(v)
                else:
                    rows.append({"_key": k, "value": v})
            return pd.DataFrame(rows)
        return pd.DataFrame()

    df_ventas = safe_to_df(ventas)
    try:
        if "value" in df_ventas.columns and df_ventas["value"].dtype == object:
            parsed_v = df_ventas["value"].apply(
                lambda s: json.loads(s) if isinstance(s, str) and s.strip().startswith("{") else None
            )
            if parsed_v.notnull().any():
                pv = pd.json_normalize(parsed_v.dropna())
                pv.index = parsed_v.dropna().index
                df_ventas = pd.concat([df_ventas.drop(columns=["value"], errors="ignore"), pv], axis=1)
    except Exception:
        pass

    if df_ventas.empty or "total_venta" not in df_ventas.columns:
        ventas_list = []
        if isinstance(ventas, list):
            for v in ventas:
                if isinstance(v, dict):
                    ventas_list.append(v)
        elif isinstance(ventas, dict):
            for v in ventas.values():
                if isinstance(v, dict):
                    ventas_list.append(v)
        if ventas_list:
            df_ventas = pd.DataFrame(ventas_list)

    def _clean_currency(col):
        try:
            s = col.astype(str).str.replace(r"[^0-9\.-]", "", regex=True)
            return pd.to_numeric(s, errors="coerce").fillna(0.0)
        except Exception:
            return pd.to_numeric(col, errors="coerce").fillna(0.0)

    if "total_venta" in df_ventas.columns:
        df_ventas["total_venta"] = _clean_currency(df_ventas["total_venta"])

    df_prod = safe_to_df(productos)
    df_costos = safe_to_df(costos)

    # --- Métricas dinámicas ---
    ventas_mes = float(df_ventas["total_venta"].sum()) if not df_ventas.empty and "total_venta" in df_ventas.columns else 0.0
    stock_total = float(df_prod["stock"].sum()) if not df_prod.empty and "stock" in df_prod.columns else 0.0

    # --- Calcular suma de costos ---
    suma_costos = 0.0
    if not df_ventas.empty and "monto_por_100g" in df_ventas.columns:
        df_ventas["monto_por_100g"] = pd.to_numeric(df_ventas["monto_por_100g"], errors="coerce").fillna(0.0)
        suma_costos = float(df_ventas["monto_por_100g"].sum())

    if suma_costos == 0.0 and not df_costos.empty:
        if "monto_total" in df_costos.columns:
            suma_costos = float(pd.to_numeric(df_costos["monto_total"], errors="coerce").fillna(0.0).sum())
        elif "monto_por_100g" in df_costos.columns:
            suma_costos = float(pd.to_numeric(df_costos["monto_por_100g"], errors="coerce").fillna(0.0).sum())
        elif "costo" in df_costos.columns:
            suma_costos = float(pd.to_numeric(df_costos["costo"], errors="coerce").fillna(0.0).sum())

    utilidades = ventas_mes - suma_costos

    # --- Mostrar métricas ---
    col1, col2, col3 = st.columns(3)
    col1.metric("📦 Stock total", f"{int(stock_total)} unidades")
    col2.metric("💲 Ventas este mes", f"${ventas_mes:,.2f}")
    col3.metric("📈 Utilidades", f"${utilidades:,.2f}")

    # --- Primera fila de gráficas ---
    col_g1, col_g2 = st.columns(2)

    # Distribución de métodos de pago
    with col_g1:
        if not df_ventas.empty and "tipo_pago" in df_ventas.columns:
            pagos_totales = df_ventas["tipo_pago"].value_counts().reset_index()
            pagos_totales.columns = ["tipo_pago", "conteo"]

            fig_pie = px.pie(
                pagos_totales,
                names="tipo_pago",
                values="conteo",
                color="tipo_pago",
                color_discrete_sequence=['#553CDC', '#F5C8C8'],
                template="plotly_dark",
                title="Distribución de métodos de pago"
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No hay datos de métodos de pago disponibles.")

    # Evolución de ventas por fecha
    with col_g2:
        if not df_ventas.empty and "fecha" in df_ventas.columns and "total_venta" in df_ventas.columns:
            df_ventas["fecha"] = pd.to_datetime(df_ventas["fecha"], errors="coerce")
            ventas_por_fecha = df_ventas.groupby("fecha")["total_venta"].sum().reset_index()

            fig_line = px.line(
                ventas_por_fecha,
                x="fecha",
                y="total_venta",
                markers=True,
                template="plotly_dark",
                title="Evolución de ventas por fecha"
            )
            fig_line.update_traces(line_color="#553CDC", marker=dict(color="#F5C8C8", size=8))
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.info("No hay datos suficientes para mostrar evolución de ventas.")

    # --- Segunda fila de gráficas ---
    col_g3 = st.columns(1)[0]

    # Costos por proveedor
    with col_g3:
        if not df_costos.empty and "nombre_proveedor" in df_costos.columns and ("monto_total" in df_costos.columns or "costo" in df_costos.columns):
            col_cost = "monto_total" if "monto_total" in df_costos.columns else "costo"
            costos_por_proveedor = df_costos.groupby("nombre_proveedor")[col_cost].sum().reset_index()

            fig_costos = px.bar(
                costos_por_proveedor,
                x="nombre_proveedor",
                y=col_cost,
                text=col_cost,
                color="nombre_proveedor",
                color_discrete_sequence=['#553CDC', '#F5C8C8'],
                template="plotly_dark",
                title="Costos por proveedor"
            )
            fig_costos.update_traces(marker_line_color='white', marker_line_width=2, textposition='outside')
            st.plotly_chart(fig_costos, use_container_width=True)
        else:
            st.info("No hay datos de costos por proveedor disponibles.")

#--------------------------------------------------------------------------------------------------
elif seleccion == "Costos":

    # --- Función para actualizar inventario con Realtime Database ---
    def actualizar_inventario(id_producto, cantidad_comprada, nombre_producto):
        ref = db.reference(f"costo_productos/{id_producto}")
        producto = ref.get()
        if producto:
            stock_actual = producto.get("stock", 0)
            ref.update({
                "stock": stock_actual + cantidad_comprada,
                "nombre": nombre_producto
            })
        else:
            ref.set({
                "nombre": nombre_producto,
                "stock": cantidad_comprada
            })

    # --- Estilos globales ---
    st.markdown("""
        <style>
        body, div, h1, h2, h3, h4, h5, h6, label {
            font-family: 'Poppins', sans-serif !important;
        }
        input, select, textarea {
            border: 2px solid #553CDC !important;
            border-radius: 8px !important;
            padding: 6px !important;
            font-family: 'Poppins', sans-serif !important;
        }
        .stButton>button {
            background-color: #553CDC;
            color: white;
            font-weight: bold;
            border-radius: 8px;
            padding: 8px 16px;
            border: none;
        }
        .stButton>button:hover {
            background-color: #3726A6;
        }
        </style>
    """, unsafe_allow_html=True)

    # --- Tarjeta de encabezado ---
    st.markdown("""
        <div style="background-color:#553CDC; padding:12px 20px; border-radius:12px; 
             box-shadow: 0 2px 10px rgba(0,0,0,0.2); margin-bottom:12px;">
        <h3 style="color:#ffffff; text-align:center; font-weight:bold; margin-bottom:8px 0;">
               Registro de Costos
        </h3>
        </div>
    """, unsafe_allow_html=True)

    # --- Resumen de costos totales ---
    inventario_costos = db.reference("costo_productos").get()
    total_costos = 0.0
    if isinstance(inventario_costos, dict):
        df_costos = pd.DataFrame.from_dict(inventario_costos, orient="index")
        if "cantidad_comprada" in df_costos.columns and "monto_por_100g" in df_costos.columns:
            df_costos["cantidad_comprada"] = pd.to_numeric(df_costos["cantidad_comprada"], errors="coerce").fillna(0)
            df_costos["monto_por_100g"] = pd.to_numeric(df_costos["monto_por_100g"], errors="coerce").fillna(0.0)
            df_costos["monto_total"] = (df_costos["cantidad_comprada"] / 100.0) * df_costos["monto_por_100g"]
            total_costos = float(df_costos["monto_total"].sum())

    st.metric("💵 Resumen de costos totales", f"${total_costos:,.2f}")

    # --- Formulario con limpieza automática ---
    with st.form("form_costos_producto", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            id_compra = st.text_input("🆔 ID de compra")
        with col2:
            id_producto = st.text_input("📦 ID del producto")

        col3, col4 = st.columns(2)
        with col3:
            nombre_producto = st.text_input("🍿 Nombre del producto")
        with col4:
            fecha_compra = st.date_input("📅 Fecha de compra")

        col5, col6 = st.columns(2)
        with col5:
            cantidad_comprada = st.number_input(
                "⚖️ Cantidad comprada (en gramos)", min_value=100, step=100,
                help="Compra mínima al mayor: 1000 g (1 kg). Registra siempre en gramos."
            )
        with col6:
            monto_por_100g_str = st.text_input(
                "💲 Monto por 100 g", value="", placeholder="Ej: 4.50",
                help="Ingresa el precio de compra por cada 100 g."
            )
            try:
                monto_por_100g = float(monto_por_100g_str) if monto_por_100g_str else 0.0
            except ValueError:
                st.error("⚠️ Ingresa solo valores numéricos en 'Monto por 100 g'.")
                monto_por_100g = 0.0

        monto_total = 0.0
        if cantidad_comprada > 0 and monto_por_100g > 0:
            monto_total = (cantidad_comprada / 100) * monto_por_100g
            st.info(f"💵 Monto total calculado: {monto_total:.2f} $")

        monto_venta_str = st.text_input(
            "💲 Monto de venta (por 100 g)", value="", placeholder="Ej: 5.00",
            help="Ingresa el precio de venta por cada 100 g."
        )
        try:
            monto_venta = float(monto_venta_str) if monto_venta_str else 0.0
        except ValueError:
            st.error("⚠️ Ingresa solo valores numéricos en 'Monto de venta'.")
            monto_venta = 0.0

        col7, col8 = st.columns(2)
        with col7:
            numero_factura = st.text_input("🧾 Número de factura")
        with col8:
            nombre_proveedor = st.text_input("👤 Nombre del proveedor")

        id_proveedor = st.text_input("📞 ID del proveedor")

        submitted = st.form_submit_button("✅ Guardar costo")

        if submitted:
            agregar_costo_producto(
                id_compra=id_compra,
                id_producto=id_producto,
                nombre_producto=nombre_producto,
                fecha_compra=str(fecha_compra),
                cantidad_comprada=cantidad_comprada,
                monto_por_100g=monto_por_100g,
                monto_total=monto_total,
                monto_venta=monto_venta,
                id_proveedor=id_proveedor,
                nombre_proveedor=nombre_proveedor,
                numero_factura=numero_factura
            )
            actualizar_inventario(id_producto, cantidad_comprada, nombre_producto)
            st.success("✅ Costo registrado y stock actualizado en Realtime Database.")
            st.rerun()  # 🔄 Refrescar la página automáticamente

    # --- Inventario actual ---
    st.markdown("""
        <h3 style="color:#553CDC; font-family:'Poppins', sans-serif; margin-top:30px;">
            📦 Inventario actual
        </h3>
    """, unsafe_allow_html=True)

    inventario = db.reference("costo_productos").get()

    if isinstance(inventario, dict) and inventario:
        norm = {}
        for k, v in inventario.items():
            if isinstance(v, dict):
                norm[k] = v
            else:
                try:
                    norm[k] = {"stock": v}
                except Exception:
                    norm[k] = {"stock": 0}

        df_inventario = pd.DataFrame.from_dict(norm, orient="index")
        columnas = ["nombre", "stock"]
        columnas_existentes = [col for col in columnas if col in df_inventario.columns]
        df_inventario = df_inventario[columnas_existentes]
        df_inventario.index.name = "ID Producto"
        if "stock" in df_inventario.columns:
            df_inventario["stock"] = pd.to_numeric(df_inventario["stock"], errors="coerce").fillna(0.0)
            df_inventario["stock"] = df_inventario["stock"].apply(lambda g: f"{int(g)} g ({g/1000:.2f} kg)")
        st.dataframe(df_inventario)
    else:
        st.info("No hay productos registrados en el inventario.")

            #----------------------------------------------------------------------------------------


#-------------------------------------------------------------------------------------------
elif seleccion == "Inventario":
    
    productos = leer_todos_productos()  # esta función ya apunta a 'costo_productos'

    if productos:
        df = pd.DataFrame.from_dict(productos, orient="index")
        columnas_validas = [col for col in ["nombre", "stock"] if col in df.columns]
        if columnas_validas:
            df_inventario = df[columnas_validas].copy()
        else:
            df_inventario = pd.DataFrame(columns=["nombre", "stock"])

        df_inventario.index.name = "ID"

        # --- Tabla con encabezado chic ---
        st.markdown(
            "<h3 style='color:#553CDC; margin-top:20px;'>📋 Lista de productos</h3>",
            unsafe_allow_html=True
        )
        st.table(df_inventario)

        # --- Tarjeta para consultar/eliminar ---
        st.markdown(
            """
            <div style="background-color:#553CDC; padding:12px 20px; border-radius:12px; 
                        box-shadow: 0 2px 10px rgba(0,0,0,0.2); margin-bottom:12px;">
                <h3 style="color:#ffffff; text-align:center; margin-bottom:16px; font-weight:bold;">
                    🔎 Consultar / Eliminar producto
                </h3>
            """,
            unsafe_allow_html=True
        )

        with st.form("eliminar_form"):
            id_eliminar = st.selectbox("Seleccione el ID del producto a eliminar", df_inventario.index)
            confirmar = st.radio("¿Confirmas la eliminación?", ["No", "Sí"])
            submit = st.form_submit_button("🗑️ Eliminar producto")

            if submit and confirmar == "Sí":
                eliminar_producto(id_eliminar)
                st.success(f"✅ Producto con ID '{id_eliminar}' eliminado correctamente.")
                st.rerun()  # 🔄 Refrescar la página automáticamente
            elif submit and confirmar == "No":
                st.info("Eliminación cancelada.")

        st.markdown("</div>", unsafe_allow_html=True)

    else:
        df_vacio = pd.DataFrame(columns=["ID", "Nombre", "Stock"])
        st.table(df_vacio)
        st.info("No hay productos registrados en Firebase todavía.")

#PEDIDOS------------------------------------------------------------------
elif seleccion == "Gestion de ventas":

    # --- Función para descontar inventario por nombre ---
    def descontar_inventario_por_nombre(nombre_producto, cantidad_vendida):
        ref = db.reference("costo_productos")
        productos = ref.get()
        if isinstance(productos, dict):
            for pid, datos in productos.items():
                if isinstance(datos, dict) and datos.get("nombre") == nombre_producto:
                    stock_actual = float(datos.get("stock", 0) or 0)
                    nuevo_stock = max(stock_actual - float(cantidad_vendida or 0), 0)
                    db.reference(f"costo_productos/{pid}").update({"stock": nuevo_stock})
                    return
        st.warning(f"⚠️ El producto {nombre_producto} no existe en inventario.")

    # --- Utilidad: normalizar registros de ventas ---
    def normalizar_venta(v):
        if not isinstance(v, dict):
            return {
                "id_venta": "",
                "id_cliente": "",
                "fecha": "",
                "total_venta": 0.0,
                "estado": "Pagada",
                "tipo_pago": "",
                "nombre_producto": "",
                "cantidad_vendida": 0,
                "nombre_cliente": "",
                "cedula_cliente": ""
            }
        return {
            "id_venta": v.get("id_venta", "") or "",
            "id_cliente": v.get("id_cliente", "") or "",
            "fecha": v.get("fecha", "") or "",
            "total_venta": float(v.get("total_venta", 0.0) or 0.0),
            "estado": v.get("estado", "Pagada") or "Pagada",
            "tipo_pago": v.get("tipo_pago", "") or "",
            "nombre_producto": v.get("nombre_producto", "") or "",
            "cantidad_vendida": int(v.get("cantidad_vendida", 0) or 0),
            "nombre_cliente": v.get("nombre_cliente", "") or "",
            "cedula_cliente": v.get("cedula_cliente", "") or ""
        }

    # --- Consultar ventas (para resumen) ---
    ventas = leer_todas_ventas()
    if isinstance(ventas, list):
        ventas_norm = [normalizar_venta(v) for v in ventas if isinstance(v, dict)]
        df = pd.DataFrame(ventas_norm)
    elif isinstance(ventas, dict):
        ventas_norm = [normalizar_venta(v) for v in ventas.values() if isinstance(v, dict)]
        df = pd.DataFrame(ventas_norm)
    else:
        df = pd.DataFrame()

    # --- Resumen automático ---
    if not df.empty:
        total_vendido = float(df["total_venta"].sum()) if "total_venta" in df.columns else 0.0
        cantidad_ventas = len(df)
        metodo_pago_mas_usado = df["tipo_pago"].mode()[0] if "tipo_pago" in df.columns and not df["tipo_pago"].empty else "N/A"

        st.markdown("<h3 style='color:#553CDC; font-family:Poppins; margin-top:10px;'>📊 Resumen de ventas</h3>", unsafe_allow_html=True)
        colA, colB, colC = st.columns(3)
        colA.metric("💲 Total vendido", f"${total_vendido:,.2f}")
        colB.metric("🧾 Cantidad de ventas", cantidad_ventas)
        colC.metric("💳 Método de pago más usado", metodo_pago_mas_usado)
    else:
        st.info("No hay ventas registradas todavía.")

    # --- Formulario ---
    with st.form("form_agregar_venta", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            id_venta = st.text_input("🆔 ID de venta")
        with col2:
            nombre_cliente = st.text_input("👤 Nombre del cliente")

        col3, col4 = st.columns(2)
        with col3:
            cedula_cliente = st.text_input("🪪 Cédula del cliente")
        with col4:
            id_cliente = st.text_input("📞 ID del cliente")

        col5, col6 = st.columns(2)
        with col5:
            fecha = st.date_input("📅 Fecha de venta")
        with col6:
            tipo_pago = st.selectbox("💳 Tipo de pago", ["Efectivo", "Tarjeta", "Transferencia", "Pago Movil"])

        # Productos desde Firebase (mapeo robusto, case-insensitive)
        ref = db.reference("costo_productos")
        productos = ref.get()
        lista_productos = []
        productos_map = {}
        if isinstance(productos, dict):
            for pid, datos in productos.items():
                if not isinstance(datos, dict):
                    continue
                name = datos.get("nombre")
                if name:
                    lista_productos.append(name)
                    productos_map[str(name).strip().lower()] = datos

        nombre_producto = st.selectbox("📦 Producto vendido", lista_productos) if lista_productos else st.text_input("📦 Producto vendido")

        cantidad_vendida = st.number_input("⚖️ Cantidad vendida (en gramos)", min_value=100, step=100)

        # Permitir al usuario sobreescribir el precio por 100 g manualmente (opcional)
        precio_por_100g_manual = st.number_input("💲 Precio por 100 g (opcional)", min_value=0.0, step=0.01, value=0.0)

        # Buscar precio de venta (soportar varios nombres de campo), ignorando mayúsculas/minúsculas
        precio_venta = 0.0
        if nombre_producto:
            key = str(nombre_producto).strip().lower()
            datos = productos_map.get(key) if key in productos_map else None
            if datos:
                # Preferir campos comunes: 'monto_venta', 'precio_venta', 'monto_por_100g', 'precio_compra'
                for cand in ("monto_venta", "precio_venta", "monto_por_100g", "precio_compra"):
                    if cand in datos and datos.get(cand) is not None:
                        try:
                            precio_venta = float(datos.get(cand) or 0.0)
                        except Exception:
                            precio_venta = 0.0
                        break
        # Si el usuario proporcionó un precio manual, usarlo (override)
        if precio_por_100g_manual and precio_por_100g_manual > 0:
            precio_venta = float(precio_por_100g_manual)

        # Calcular total: asumimos precio por 100g → (cantidad_grams / 100) * precio_por_100g
        try:
            cantidad = float(cantidad_vendida or 0)
        except Exception:
            cantidad = 0.0
        total_venta = (cantidad / 100.0) * precio_venta
        st.info(f"💵 Total de la venta calculado: {total_venta:.2f} $")

        submitted = st.form_submit_button("✅ Guardar venta")

        if submitted:
            # Guarda con claves consistentes
            # Si no se proporciona un id_venta, generar uno con push() para
            # evitar sobreescribir la raíz "ventas" en la base de datos.
            if not id_venta or str(id_venta).strip() == "":
                id_venta = db.reference("ventas").push().key

            agregar_venta(
                id_venta=id_venta,
                id_cliente=id_cliente,
                fecha=str(fecha),
                total_venta=float(total_venta),
                estado="Pagada",
                tipo_pago=tipo_pago,
                nombre_producto=nombre_producto,
                cantidad_vendida=int(cantidad_vendida),
                nombre_cliente=nombre_cliente,
                cedula_cliente=cedula_cliente
            )
            descontar_inventario_por_nombre(nombre_producto, cantidad_vendida)
            st.success("✅ Venta registrada y stock actualizado en Realtime Database.")
            st.session_state["venta_guardada"] = True

    # --- Tabla actualizada ---
    if st.session_state.get("venta_guardada"):
        ventas = leer_todas_ventas()
        st.session_state["venta_guardada"] = False

    if isinstance(ventas, list):
        ventas_norm = [normalizar_venta(v) for v in ventas if isinstance(v, dict)]
        df_actualizado = pd.DataFrame(ventas_norm)
    elif isinstance(ventas, dict):
        ventas_norm = [normalizar_venta(v) for v in ventas.values() if isinstance(v, dict)]
        df_actualizado = pd.DataFrame(ventas_norm)
    else:
        df_actualizado = pd.DataFrame()

    columnas = [
        "id_venta", "id_cliente", "fecha", "total_venta", "estado",
        "tipo_pago", "nombre_producto", "cantidad_vendida",
        "nombre_cliente", "cedula_cliente"
    ]
    for col in columnas:
        if col not in df_actualizado.columns:
            df_actualizado[col] = 0 if col in ("total_venta", "cantidad_vendida") else ("Pagada" if col == "estado" else "")


    df_actualizado = df_actualizado[columnas]
    # Formateo

    def _fmt_g(g):
        try:
            g = float(g)
            return f"{int(g)} g ({g/1000:.2f} kg)"
        except:
            return "0 g"

    def _fmt_money(v):
        try:
            v = float(v)
            return f"${v:,.2f}"
        except:
            return "$0.00"

    df_mostrar = df_actualizado.copy()
    df_mostrar["cantidad_vendida"] = df_mostrar["cantidad_vendida"].apply(_fmt_g)
    df_mostrar["total_venta"] = df_mostrar["total_venta"].apply(_fmt_money)

    st.markdown("<h3 style='color:#553CDC; font-family:Poppins; margin-top:20px;'>📋 Tabla actualizada</h3>", unsafe_allow_html=True)
    st.dataframe(df_mostrar)


#------------------------------------------------------------------------------------------------------------

