import multiprocessing
import os

def run_dashboard():
    # Ejecuta tu dashboard con Streamlit
    os.system("streamlit run app.py")

def run_bot():
    # Ejecuta tu bot de Telegram
    os.system("python bot.py")

if __name__ == "__main__":
    # Crear procesos paralelos
    p1 = multiprocessing.Process(target=run_dashboard)
    p2 = multiprocessing.Process(target=run_bot)

    # Iniciar ambos
    p1.start()
    p2.start()

    # Esperar que terminen
    p1.join()
    p2.join()
