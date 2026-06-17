from decimal import Decimal

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from services.ventas_service import VentasService


class VentasWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.service = VentasService()
        self.categorias = []
        self.productos = []
        self.carrito = []

        self._build_ui()
        self._load_categorias()

    def refresh_catalog(self):
        self._load_categorias()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(24)

        title = QLabel("Ventas")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: #111827;")
        root.addWidget(title)

        content = QHBoxLayout()
        content.setSpacing(24)
        root.addLayout(content)

        content.addWidget(self._build_product_panel(), 1)
        content.addWidget(self._build_cart_panel(), 2)

    def _build_product_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("card")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)

        label = QLabel("Agregar producto")
        label.setStyleSheet("font-size: 21px; font-weight: bold;")
        layout.addWidget(label)

        form = QGridLayout()
        form.setHorizontalSpacing(14)
        form.setVerticalSpacing(16)
        layout.addLayout(form)

        form.addWidget(QLabel("Categoria"), 0, 0)
        self.category_combo = QComboBox()
        self.category_combo.setMinimumHeight(46)
        form.addWidget(self.category_combo, 0, 1)

        form.addWidget(QLabel("Producto"), 1, 0)
        self.product_combo = QComboBox()
        self.product_combo.setMinimumHeight(46)
        form.addWidget(self.product_combo, 1, 1)

        form.addWidget(QLabel("Cantidad"), 2, 0)
        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 100)
        self.quantity_input.setValue(1)
        self.quantity_input.setMinimumHeight(46)
        form.addWidget(self.quantity_input, 2, 1)

        self.price_label = QLabel("$0")
        self.price_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #0f766e;")
        form.addWidget(QLabel("Precio"), 3, 0)
        form.addWidget(self.price_label, 3, 1)

        self.add_button = QPushButton("Agregar al carrito")
        self.add_button.setObjectName("primaryButton")
        self.add_button.setMinimumHeight(50)
        self.add_button.clicked.connect(self._add_to_cart)
        layout.addWidget(self.add_button)

        layout.addStretch()
        self.category_combo.currentIndexChanged.connect(self._load_productos)
        self.product_combo.currentIndexChanged.connect(self._update_selected_price)
        return panel

    def _build_cart_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("card")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)

        header = QHBoxLayout()
        title = QLabel("Carrito de venta")
        title.setStyleSheet("font-size: 21px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()

        remove_button = QPushButton("Quitar item")
        remove_button.setMinimumHeight(44)
        remove_button.clicked.connect(self._remove_selected_item)
        header.addWidget(remove_button)
        layout.addLayout(header)

        self.cart_table = QTableWidget(0, 5)
        self.cart_table.setHorizontalHeaderLabels(
            ["Producto", "Cantidad", "Precio", "Subtotal", "ID"]
        )
        self.cart_table.setColumnHidden(4, True)
        self.cart_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.cart_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.cart_table.verticalHeader().setDefaultSectionSize(44)
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.cart_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.cart_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.cart_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.cart_table)

        footer = QGridLayout()
        footer.setHorizontalSpacing(16)
        footer.setVerticalSpacing(14)
        layout.addLayout(footer)

        footer.addWidget(QLabel("Metodo de pago"), 0, 0)
        self.payment_combo = QComboBox()
        self.payment_combo.addItems(["efectivo", "tarjeta", "transferencia"])
        self.payment_combo.setMinimumHeight(46)
        footer.addWidget(self.payment_combo, 0, 1)

        footer.addWidget(QLabel("Observaciones"), 1, 0)
        self.notes_input = QLineEdit()
        self.notes_input.setPlaceholderText("Opcional")
        self.notes_input.setMinimumHeight(46)
        footer.addWidget(self.notes_input, 1, 1)

        self.total_label = QLabel("Total: $0")
        self.total_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.total_label.setStyleSheet("font-size: 30px; font-weight: bold; color: #111827;")
        layout.addWidget(self.total_label)

        actions = QHBoxLayout()
        actions.addStretch()

        clear_button = QPushButton("Limpiar")
        clear_button.setMinimumHeight(50)
        clear_button.clicked.connect(self._clear_cart)
        actions.addWidget(clear_button)

        save_button = QPushButton("Registrar venta")
        save_button.setObjectName("primaryButton")
        save_button.setMinimumHeight(50)
        save_button.clicked.connect(self._save_sale)
        actions.addWidget(save_button)

        layout.addLayout(actions)
        return panel

    def _load_categorias(self):
        try:
            self.categorias = self.service.listar_categorias()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.categorias = []

        self.category_combo.clear()
        self.category_combo.addItem("Todas las categorias", None)
        for categoria in self.categorias:
            self.category_combo.addItem(categoria["nombre"], categoria["id"])

        self.category_combo.setEnabled(bool(self.categorias))
        self._load_productos()

    def _load_productos(self, *_):
        categoria_id = self.category_combo.currentData()
        try:
            self.productos = self.service.listar_productos(categoria_id)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.productos = []

        self.product_combo.clear()
        self.product_combo.setEnabled(bool(self.productos))
        self.add_button.setEnabled(bool(self.productos))

        if not self.productos:
            self.product_combo.addItem("No hay productos para esta categoria", None)
            self._update_selected_price()
            return

        for producto in self.productos:
            text = f"{producto['nombre']} - {self._money(producto['precio'])}"
            self.product_combo.addItem(text, producto)

        self._update_selected_price()

    def _update_selected_price(self):
        producto = self.product_combo.currentData()
        if producto:
            self.price_label.setText(self._money(producto["precio"]))
        else:
            self.price_label.setText("$0")

    def _add_to_cart(self):
        producto = self.product_combo.currentData()
        if not producto:
            QMessageBox.warning(self, "Sin productos", "No hay productos disponibles.")
            return

        cantidad = self.quantity_input.value()
        precio = Decimal(str(producto["precio"]))
        subtotal = precio * cantidad

        for item in self.carrito:
            if item["producto_id"] == producto["id"]:
                item["cantidad"] += cantidad
                item["subtotal"] = item["precio_unitario"] * item["cantidad"]
                self._refresh_cart()
                return

        self.carrito.append(
            {
                "producto_id": producto["id"],
                "nombre": producto["nombre"],
                "cantidad": cantidad,
                "precio_unitario": precio,
                "subtotal": subtotal,
            }
        )
        self._refresh_cart()

    def _remove_selected_item(self):
        row = self.cart_table.currentRow()
        if row < 0:
            return

        producto_id = int(self.cart_table.item(row, 4).text())
        self.carrito = [
            item for item in self.carrito if item["producto_id"] != producto_id
        ]
        self._refresh_cart()

    def _clear_cart(self):
        self.carrito = []
        self.notes_input.clear()
        self.quantity_input.setValue(1)
        self._refresh_cart()

    def _refresh_cart(self):
        self.cart_table.setRowCount(0)

        for item in self.carrito:
            row = self.cart_table.rowCount()
            self.cart_table.insertRow(row)
            self.cart_table.setItem(row, 0, self._table_item(item["nombre"]))
            self.cart_table.setItem(row, 1, self._table_item(str(item["cantidad"]), align_right=True))
            self.cart_table.setItem(row, 2, self._table_item(self._money(item["precio_unitario"]), align_right=True))
            self.cart_table.setItem(row, 3, self._table_item(self._money(item["subtotal"]), align_right=True))
            self.cart_table.setItem(row, 4, self._table_item(str(item["producto_id"])))

        total = sum(item["subtotal"] for item in self.carrito)
        self.total_label.setText(f"Total: {self._money(total)}")

    def _save_sale(self):
        if not self.carrito:
            QMessageBox.warning(self, "Carrito vacio", "Agrega al menos un producto.")
            return

        try:
            venta_id = self.service.registrar_venta(
                self.carrito,
                self.payment_combo.currentText(),
                self.notes_input.text().strip(),
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        QMessageBox.information(
            self,
            "Venta registrada",
            f"La venta #{venta_id} fue registrada correctamente.",
        )
        self._clear_cart()

    def _money(self, value) -> str:
        amount = Decimal(str(value))
        return f"${amount:,.0f}".replace(",", ".")

    def _table_item(self, text: str, align_right: bool = False) -> QTableWidgetItem:
        item = QTableWidgetItem(text)
        item.setForeground(QColor("#111827"))
        if align_right:
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        else:
            item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        return item
