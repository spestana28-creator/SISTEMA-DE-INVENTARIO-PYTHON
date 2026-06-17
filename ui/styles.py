APP_STYLE = """
QMainWindow,
QWidget {
    background-color: #f4f6f8;
    color: #111827;
    font-family: Arial;
    font-size: 16px;
}

QLabel {
    color: #111827;
    background: transparent;
}

QFrame#sidebar {
    background-color: #182230;
    border: none;
}

QLabel#sidebarTitle {
    color: #ffffff;
    background-color: #182230;
    border-bottom: 1px solid #253348;
    font-size: 20px;
    font-weight: bold;
}

QLabel#sidebarVersion {
    color: #94a3b8;
    background-color: #182230;
    font-size: 13px;
}

QPushButton#navButton {
    background-color: transparent;
    color: #cbd5e1;
    border: none;
    text-align: left;
    padding-left: 28px;
    font-size: 17px;
}

QPushButton#navButton:hover {
    background-color: #253348;
    color: #ffffff;
}

QPushButton#navButton:checked {
    background-color: #2f3f58;
    color: #ffffff;
    border-left: 4px solid #38bdf8;
    font-weight: bold;
}

QFrame#card {
    background-color: #ffffff;
    border: 1px solid #d9e2ec;
    border-radius: 8px;
}

QPushButton {
    background-color: #ffffff;
    color: #111827;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 10px 16px;
    font-size: 16px;
}

QPushButton:hover {
    background-color: #f1f5f9;
    border-color: #94a3b8;
}

QPushButton:disabled {
    background-color: #e5e7eb;
    color: #6b7280;
    border-color: #d1d5db;
}

QPushButton#primaryButton {
    background-color: #0f766e;
    color: #ffffff;
    border: 1px solid #0f766e;
    font-weight: bold;
}

QPushButton#primaryButton:hover {
    background-color: #115e59;
    border-color: #115e59;
}

QLineEdit,
QComboBox,
QSpinBox,
QDoubleSpinBox {
    background-color: #ffffff;
    color: #111827;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 9px 10px;
    min-height: 28px;
    font-size: 16px;
}

QLineEdit:focus,
QComboBox:focus,
QSpinBox:focus,
QDoubleSpinBox:focus {
    border: 1px solid #0f766e;
}

QLineEdit:disabled,
QComboBox:disabled,
QSpinBox:disabled,
QDoubleSpinBox:disabled {
    background-color: #eef2f7;
    color: #64748b;
}

QCheckBox {
    color: #111827;
    spacing: 8px;
    font-size: 16px;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #111827;
    border: 1px solid #cbd5e1;
    selection-background-color: #ccfbf1;
    selection-color: #111827;
}

QTableWidget {
    background-color: #ffffff;
    color: #111827;
    gridline-color: #e2e8f0;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    selection-background-color: #ccfbf1;
    selection-color: #111827;
    font-size: 16px;
}

QTableWidget::item {
    color: #111827;
    padding: 9px;
}

QTableWidget::item:selected {
    background-color: #ccfbf1;
    color: #111827;
}

QHeaderView::section {
    background-color: #eef2f7;
    color: #111827;
    border: none;
    border-bottom: 1px solid #cbd5e1;
    padding: 10px;
    font-weight: bold;
    font-size: 16px;
}
"""
