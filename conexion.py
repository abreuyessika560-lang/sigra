import firebase_admin
from firebase_admin import credentials, db

# Inicializa Firebase solo si no está ya inicializado
if not firebase_admin._apps:
    cred = credentials.Certificate("C:/Users/Yessikaabreu/OneDrive/Escritorio/SIGRA/credenciales.json")
    firebase_admin.initialize_app(cred, {
        'databaseURL': 'https://proyecto-sigra-default-rtdb.firebaseio.com/'
    })

# Exporta la referencia para usarla en otros módulos
ref_productos = db.reference('productos')
