import sys
from database.models import crear_tablas
from ui.styles import APP_STYLE


def main():
    print("Iniciando Cafeteria Ventas...")

    # 1. Conectar a MySQL y crear tablas
    try:
        crear_tablas()
    except Exception as e:
        print(f"ERROR: No se pudo conectar a la base de datos: {e}")
        print("   Verifica tu archivo .env y que MySQL este corriendo.")
        sys.exit(1)

    # 2. Iniciar la interfaz gráfica (PyQt6)
    from PyQt6.QtWidgets import QApplication
    from ui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName("Cafeteria Ventas")
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
