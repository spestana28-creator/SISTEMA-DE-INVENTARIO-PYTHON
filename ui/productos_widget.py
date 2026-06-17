from decimal import Decimal

from PyQt6.QtCore import QStringListModel, Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QCheckBox,
    QCompleter,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from services.productos_service import ProductosService


class ProductosWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.service = ProductosService()
        self.producto_id = None
        self.productos = []
        self.categorias_model = QStringListModel()
        self._build_ui()
        self._load_categorias()
        self._load_productos()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(24)

        title = QLabel("Productos")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: #111827;")
        root.addWidget(title)

        content = QHBoxLayout()
        content.setSpacing(24)
        root.addLayout(content)

        content.addWidget(self._build_table_panel(), 2)
        content.addWidget(self._build_form_panel(), 1)

    def _build_table_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("card")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)

        header = QHBoxLayout()
        label = QLabel("Catalogo")
        label.setStyleSheet("font-size: 21px; font-weight: bold;")
        header.addWidget(label)

        self.category_search_input = QLineEdit()
        self.category_search_input.setPlaceholderText("Buscar categoria")
        self.category_search_input.setMinimumHeight(46)
        self.category_search_input.textChanged.connect(self._load_productos)
        header.addWidget(self.category_search_input)

        self.product_search_input = QLineEdit()
        self.product_search_input.setPlaceholderText("Buscar producto")
        self.product_search_input.setMinimumHeight(46)
        self.product_search_input.textChanged.connect(self._load_productos)
        header.addWidget(self.product_search_input)

        self.show_inactive_input = QCheckBox("Ver inactivos")
        self.show_inactive_input.stateChanged.connect(self._load_productos)
        header.addWidget(self.show_inactive_input)
        layout.addLayout(header)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Categoria", "Producto", "Precio", "Activo"])
        self.table.setColumnHidden(0, True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setDefaultSectionSize(46)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.table.itemSelectionChanged.connect(self._load_selected_product)
        layout.addWidget(self.table)

        return panel

    def _build_form_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("card")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)

        self.form_title = QLabel("Nuevo producto")
        self.form_title.setStyleSheet("font-size: 21px; font-weight: bold;")
        layout.addWidget(self.form_title)

        form = QGridLayout()
        form.setHorizontalSpacing(14)
        form.setVerticalSpacing(16)
        layout.addLayout(form)

        form.addWidget(QLabel("Categoria"), 0, 0)
        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText("Escribe o busca una categoria")
        self.category_input.setMinimumHeight(46)
        self.category_completer = QCompleter(self.categorias_model, self)
        self.category_completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.category_completer.setFilterMode(Qt.MatchFlag.MatchContains)
        self.category_input.setCompleter(self.category_completer)
        form.addWidget(self.category_input, 0, 1)

        form.addWidget(QLabel("Nombre"), 1, 0)
        self.name_input = QLineEdit()
        self.name_input.setMinimumHeight(46)
        form.addWidget(self.name_input, 1, 1)

        form.addWidget(QLabel("Descripcion"), 2, 0)
        self.description_input = QLineEdit()
        self.description_input.setMinimumHeight(46)
        form.addWidget(self.description_input, 2, 1)

        form.addWidget(QLabel("Precio"), 3, 0)
        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 99999999)
        self.price_input.setDecimals(0)
        self.price_input.setSingleStep(500)
        self.price_input.setPrefix("$")
        self.price_input.setMinimumHeight(46)
        form.addWidget(self.price_input, 3, 1)

        form.addWidget(QLabel("Activo"), 4, 0)
        self.active_input = QCheckBox("Disponible para vender")
        self.active_input.setChecked(True)
        form.addWidget(self.active_input, 4, 1)

        actions = QHBoxLayout()
        actions.addStretch()

        new_button = QPushButton("Nuevo")
        new_button.setMinimumHeight(50)
        new_button.clicked.connect(self._clear_form)
        actions.addWidget(new_button)

        save_button = QPushButton("Guardar")
        save_button.setObjectName("primaryButton")
        save_button.setMinimumHeight(50)
        save_button.clicked.connect(self._save_product)
        actions.addWidget(save_button)

        layout.addLayout(actions)
        layout.addStretch()
        return panel

    def _load_categorias(self):
        try:
            categorias = self.service.listar_categorias()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            categorias = []

        self.categorias_model.setStringList([categoria["nombre"] for categoria in categorias])

    def _load_productos(self, *_):
        texto_producto = self.product_search_input.text().strip()
        texto_categoria = self.category_search_input.text().strip()

        if not texto_producto and not texto_categoria:
            self.productos = []
            self._refresh_table()
            return

        try:
            self.productos = self.service.listar_productos(
                texto_producto,
                texto_categoria,
                self.show_inactive_input.isChecked(),
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.productos = []

        self._refresh_table()

    def _refresh_table(self):
        self.table.blockSignals(True)
        self.table.setRowCount(0)
        for producto in self.productos:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, self._item(str(producto["id"]), align_right=True))
            self.table.setItem(row, 1, self._item(producto["categoria"]))
            self.table.setItem(row, 2, self._item(producto["nombre"]))
            self.table.setItem(row, 3, self._item(self._money(producto["precio"]), align_right=True))
            self.table.setItem(row, 4, self._item("Si" if producto["activo"] else "No"))
        self.table.blockSignals(False)

    def _load_selected_product(self):
        row = self.table.currentRow()
        if row < 0:
            return

        producto_id = int(self.table.item(row, 0).text())
        producto = next((item for item in self.productos if item["id"] == producto_id), None)
        if not producto:
            return

        self.producto_id = producto_id
        self.form_title.setText(f"Editar producto #{producto_id}")
        self.category_input.setText(producto["categoria"])
        self.name_input.setText(producto["nombre"])
        self.description_input.setText(producto["descripcion"] or "")
        self.price_input.setValue(float(producto["precio"]))
        self.active_input.setChecked(bool(producto["activo"]))

    def _save_product(self):
        categoria = self.category_input.text().strip()
        nombre = self.name_input.text().strip()
        descripcion = self.description_input.text().strip()
        precio = Decimal(str(self.price_input.value()))
        activo = self.active_input.isChecked()

        try:
            if self.producto_id:
                self.service.actualizar_producto(
                    self.producto_id,
                    categoria,
                    nombre,
                    descripcion,
                    precio,
                    activo,
                )
                message = "Producto actualizado correctamente."
            else:
                self.producto_id = self.service.crear_producto(
                    categoria,
                    nombre,
                    descripcion,
                    precio,
                    activo,
                )
                message = f"Producto creado con ID #{self.producto_id}."
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        QMessageBox.information(self, "Productos", message)
        self._load_categorias()
        self._load_productos()
        self._clear_form()

    def _clear_form(self):
        self.producto_id = None
        self.form_title.setText("Nuevo producto")
        self.category_input.clear()
        self.name_input.clear()
        self.description_input.clear()
        self.price_input.setValue(0)
        self.active_input.setChecked(True)
        self.table.clearSelection()

    def _item(self, text: str, align_right: bool = False) -> QTableWidgetItem:
        item = QTableWidgetItem(text)
        item.setForeground(QColor("#111827"))
        if align_right:
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        else:
            item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        return item

    def _money(self, value) -> str:
        amount = Decimal(str(value))
        return f"${amount:,.0f}".replace(",", ".")
