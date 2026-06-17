import calendar
from datetime import timedelta
from decimal import Decimal

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QDateEdit,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from services.ventas_service import VentasService


class ReportesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.service = VentasService()
        self._build_ui()
        self._load_reporte_diario()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(24)

        header = QHBoxLayout()
        title = QLabel("Reporte diario")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: #111827;")
        header.addWidget(title)
        header.addStretch()

        date_label = QLabel("Dia")
        date_label.setStyleSheet("font-weight: bold;")
        header.addWidget(date_label)

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setMinimumHeight(46)
        self.date_input.dateChanged.connect(self._load_reporte_diario)
        header.addWidget(self.date_input)

        today_button = QPushButton("Hoy")
        today_button.setMinimumHeight(46)
        today_button.clicked.connect(self._set_today)
        header.addWidget(today_button)

        delete_button = QPushButton("Eliminar venta")
        delete_button.setMinimumHeight(46)
        delete_button.clicked.connect(self._delete_selected_sale)
        header.addWidget(delete_button)

        refresh_button = QPushButton("Actualizar")
        refresh_button.setMinimumHeight(46)
        refresh_button.clicked.connect(self._load_reporte_diario)
        header.addWidget(refresh_button)
        root.addLayout(header)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 24, 24, 24)
        card_layout.setSpacing(18)

        totals_layout = QHBoxLayout()
        totals_layout.setSpacing(16)
        self.day_total_label = self._total_label("Dia", "$0", "")
        self.week_total_label = self._total_label("Semana", "$0", "")
        self.month_total_label = self._total_label("Mes", "$0", "")
        totals_layout.addWidget(self.day_total_label)
        totals_layout.addWidget(self.week_total_label)
        totals_layout.addWidget(self.month_total_label)
        card_layout.addLayout(totals_layout)

        detail_title = QLabel("Detalle del dia seleccionado")
        detail_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #111827;")
        card_layout.addWidget(detail_title)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Fecha", "Metodo", "Estado", "Total", "Detalle"]
        )
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setDefaultSectionSize(48)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        card_layout.addWidget(self.table)

        root.addWidget(card)

    def _set_today(self):
        self.date_input.setDate(QDate.currentDate())
        self._load_reporte_diario()

    def _load_reporte_diario(self):
        fecha = self.date_input.date().toPyDate()
        try:
            ventas = self.service.listar_historial_ventas(fecha)
            resumen_dia = self.service.obtener_resumen_ventas(fecha, fecha)
            semana_inicio = fecha - timedelta(days=fecha.weekday())
            semana_fin = semana_inicio + timedelta(days=6)
            resumen_semana = self.service.obtener_resumen_ventas(semana_inicio, semana_fin)
            mes_inicio = fecha.replace(day=1)
            mes_fin = fecha.replace(day=calendar.monthrange(fecha.year, fecha.month)[1])
            resumen_mes = self.service.obtener_resumen_ventas(mes_inicio, mes_fin)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            ventas = []
            resumen_dia = {"ventas": 0, "total": Decimal("0")}
            resumen_semana = {"ventas": 0, "total": Decimal("0")}
            resumen_mes = {"ventas": 0, "total": Decimal("0")}

        self.table.setRowCount(0)

        for venta in ventas:
            total = Decimal(str(venta["total"]))

            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, self._item(str(venta["id"]), align_right=True))
            self.table.setItem(row, 1, self._item(str(venta["fecha"])))
            self.table.setItem(row, 2, self._item(str(venta["metodo_pago"])))
            self.table.setItem(row, 3, self._item(str(venta["estado"])))
            self.table.setItem(row, 4, self._item(self._money(total), align_right=True))
            self.table.setItem(row, 5, self._item(venta["detalle"] or ""))

        self.day_total_label.setText(
            self._total_text("Dia", resumen_dia, fecha, fecha)
        )
        self.week_total_label.setText(
            self._total_text("Semana", resumen_semana, semana_inicio, semana_fin)
        )
        self.month_total_label.setText(
            self._total_text("Mes", resumen_mes, mes_inicio, mes_fin)
        )

    def _delete_selected_sale(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Sin seleccion", "Selecciona una venta para eliminar.")
            return

        venta_id = int(self.table.item(row, 0).text())
        total = self.table.item(row, 4).text()
        respuesta = QMessageBox.question(
            self,
            "Eliminar venta",
            f"Seguro que quieres eliminar la venta #{venta_id} por {total}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if respuesta != QMessageBox.StandardButton.Yes:
            return

        try:
            self.service.eliminar_venta(venta_id)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        QMessageBox.information(
            self,
            "Venta eliminada",
            f"La venta #{venta_id} fue eliminada y su numero quedo disponible.",
        )
        self._load_reporte_diario()

    def _total_label(self, titulo: str, total: str, ventas: str) -> QLabel:
        label = QLabel(f"{titulo}\n{total}\n{ventas}")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setMinimumHeight(110)
        label.setStyleSheet("""
            QLabel {
                background-color: #ecfdf5;
                color: #064e3b;
                border: 1px solid #99f6e4;
                border-radius: 8px;
                padding: 12px;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        return label

    def _total_text(self, titulo: str, resumen: dict, inicio, fin) -> str:
        rango = str(inicio) if inicio == fin else f"{inicio} a {fin}"
        return (
            f"{titulo}\n"
            f"{self._money(resumen['total'])}\n"
            f"{rango}"
        )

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
