import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import firebase_admin
from firebase_admin import credentials, db

# Inicializar Firebase
if not firebase_admin._apps:
    cred = credentials.Certificate("C:/Users/Yessikaabreu/OneDrive/Escritorio/SIGRA/credenciales.json")
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://proyecto-sigra-default-rtdb.firebaseio.com/'
    })

logging.basicConfig(level=logging.INFO)

# --- Mensaje de bienvenida con estilo ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mensaje = (
        "✨ *Bienvenida al Bot de SIGRA* ✨\n\n"
        "Aquí tienes lo que puedes consultar:\n"
        "🕒 */horario* — Ver horario laboral\n"
        "📍 */ubicacion* — Ver dirección del local\n"
        "📦 */productos* — Ver todos los productos disponibles\n"
        "🔎 */disponibilidad <nombre>* — Consultar stock de un producto específico\n\n"
        "Escribe cualquier comando para comenzar 💅"
    )
    await update.message.reply_markdown(mensaje)

# --- Opcional: si el cliente escribe cualquier texto que no sea comando ---
async def mensaje_generico(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)  # mostrar la lista de comandos


# --- Comando /horario ---
async def horario(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🕒 Nuestro horario laboral es:\nLunes a Sábado: 9:00 AM - 7:00 PM\nDomingos: cerrado.")

# --- Comando /ubicacion ---
async def ubicacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📍 Estamos ubicados en: Av. Principal de Caracas, Centro Comercial SIGRA, Nivel 1.")

# --- Comando /productos ---
async def productos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ref = db.reference("costo_productos")
    productos = ref.get()

    if productos:
        lista = []
        for _, datos in productos.items():
            nombre = datos.get("nombre", "Producto")
            stock = datos.get("stock", 0)
            if stock > 0:  # solo mostrar disponibles
                lista.append(f"📦 {nombre} — {stock} g disponibles")
        if lista:
            await update.message.reply_text("\n".join(lista))
        else:
            await update.message.reply_text("⚠️ No hay productos disponibles en este momento.")
    else:
        await update.message.reply_text("⚠️ No hay productos registrados en la base de datos.")

# --- Comando /disponibilidad <nombre> ---
async def disponibilidad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Por favor indica el nombre del producto. Ejemplo: /disponibilidad Palomitas")
        return
    
    nombre_busqueda = " ".join(context.args).lower()
    ref = db.reference("costo_productos")
    productos = ref.get()

    if productos:
        encontrado = False
        for _, datos in productos.items():
            nombre = datos.get("nombre", "").lower()
            stock = datos.get("stock", 0)
            if nombre_busqueda in nombre:
                await update.message.reply_text(f"📦 {datos.get('nombre')} tiene {stock} g disponibles en inventario.")
                encontrado = True
        if not encontrado:
            await update.message.reply_text("❌ No se encontró ningún producto con ese nombre.")
    else:
        await update.message.reply_text("⚠️ No hay productos registrados en la base de datos.")

# --- Crear aplicación del bot ---
app = ApplicationBuilder().token("7730968279:AAHYCrOAnKZXAVvhTbpyxDxupiJyALPfDdI").build()

# Registrar comandos
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("horario", horario))
app.add_handler(CommandHandler("ubicacion", ubicacion))
app.add_handler(CommandHandler("productos", productos))
app.add_handler(CommandHandler("disponibilidad", disponibilidad))

# --- Opcional: si el cliente escribe cualquier cosa que no sea comando ---
async def mensaje_generico(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)  # mostrar la lista de comandos

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mensaje_generico))

# Iniciar bot
app.run_polling()
