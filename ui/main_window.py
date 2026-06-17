from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cafeteria Ventas")
        self.setMinimumSize(1280, 820)
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        logo = QLabel("Cafeteria")
        logo.setObjectName("sidebarTitle")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFixedHeight(88)
        logo.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        sidebar_layout.addWidget(logo)

        self.nav_buttons = []
        nav_items = [
            (" Ventas", 0),
            (" Productos", 1),
            (" Reportes", 2),
        ]

        for label, index in nav_items:
            button = QPushButton(label)
            button.setObjectName("navButton")
            button.setFixedHeight(64)
            button.setCheckable(True)
            button.clicked.connect(lambda _, i=index: self._navigate(i))
            sidebar_layout.addWidget(button)
            self.nav_buttons.append(button)

        sidebar_layout.addStretch()

        version = QLabel("v1.0.0")
        version.setObjectName("sidebarVersion")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setFixedHeight(46)
        sidebar_layout.addWidget(version)

        root.addWidget(sidebar)

        self.stack = QStackedWidget()

        from ui.productos_widget import ProductosWidget
        from ui.reportes_widget import ReportesWidget
        from ui.ventas_widget import VentasWidget

        self.stack.addWidget(VentasWidget())
        self.stack.addWidget(ProductosWidget())
        self.stack.addWidget(ReportesWidget())

        root.addWidget(self.stack)
        self._navigate(0)

    def _navigate(self, index: int):
        self.stack.setCurrentIndex(index)
        current_widget = self.stack.currentWidget()
        if hasattr(current_widget, "refresh_catalog"):
            current_widget.refresh_catalog()
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
