from database.connection import db


def crear_tablas():
    """Crea todas las tablas de la base de datos si no existen."""

    tablas = [
        # 1. Categorías de productos
        """
        CREATE TABLE IF NOT EXISTS categorias (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            nombre      VARCHAR(100) NOT NULL UNIQUE,
            descripcion VARCHAR(255),
            activo      TINYINT(1) DEFAULT 1,
            creado_en   DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,

        # 2. Productos del menú
        """
        CREATE TABLE IF NOT EXISTS productos (
            id           INT AUTO_INCREMENT PRIMARY KEY,
            categoria_id INT NOT NULL,
            nombre       VARCHAR(150) NOT NULL,
            descripcion  VARCHAR(255),
            precio       DECIMAL(10,2) NOT NULL,
            activo       TINYINT(1) DEFAULT 1,
            creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (categoria_id) REFERENCES categorias(id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,

        # 3. Caja diaria
        """
        CREATE TABLE IF NOT EXISTS caja (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            fecha          DATE NOT NULL UNIQUE,
            monto_apertura DECIMAL(10,2) DEFAULT 0.00,
            monto_cierre   DECIMAL(10,2) DEFAULT NULL,
            estado         ENUM('abierta','cerrada') DEFAULT 'abierta',
            observaciones  VARCHAR(255),
            creado_en      DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,

        # 4. Ventas
        """
        CREATE TABLE IF NOT EXISTS ventas (
            id           INT AUTO_INCREMENT PRIMARY KEY,
            caja_id      INT NOT NULL,
            fecha        DATETIME DEFAULT CURRENT_TIMESTAMP,
            total        DECIMAL(10,2) NOT NULL,
            metodo_pago  ENUM('efectivo','tarjeta','transferencia') DEFAULT 'efectivo',
            estado       ENUM('completada','anulada') DEFAULT 'completada',
            observaciones VARCHAR(255),
            FOREIGN KEY (caja_id) REFERENCES caja(id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,

        # 5. Detalle de ventas
        """
        CREATE TABLE IF NOT EXISTS detalle_ventas (
            id              INT AUTO_INCREMENT PRIMARY KEY,
            venta_id        INT NOT NULL,
            producto_id     INT NOT NULL,
            cantidad        INT NOT NULL DEFAULT 1,
            precio_unitario DECIMAL(10,2) NOT NULL,
            subtotal        DECIMAL(10,2) NOT NULL,
            FOREIGN KEY (venta_id)    REFERENCES ventas(id),
            FOREIGN KEY (producto_id) REFERENCES productos(id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,
    ]

    for sql in tablas:
        db.execute_query(sql)

    print(" Tablas creadas correctamente.")
    _insertar_datos_iniciales()


def _insertar_datos_iniciales():
    """Inserta categorías y productos de ejemplo si la BD está vacía."""

    total = db.fetch_one("SELECT COUNT(*) as total FROM categorias")
    if total and total["total"] > 0:
        return  # Ya hay datos, no insertamos de nuevo

    categorias = [
        ("Bebidas calientes", "Café, té, chocolate"),
        ("Bebidas frías", "Jugos, limonadas, frapés"),
        ("Comidas", "Platos del día, snacks"),
        ("Postres", "Pasteles, galletas, helados"),
    ]

    for nombre, desc in categorias:
        db.execute_query(
            "INSERT INTO categorias (nombre, descripcion) VALUES (%s, %s)",
            (nombre, desc)
        )

    # Productos de ejemplo
    productos = [
        (1, "Café americano",    "Café negro clásico",       3500),
        (1, "Cappuccino",        "Espresso con leche vapor", 5000),
        (1, "Chocolate caliente","Bebida de chocolate",      4500),
        (2, "Jugo de naranja",   "Jugo natural 400ml",       4000),
        (2, "Limonada",          "Limonada natural",         3500),
        (3, "Sándwich mixto",    "Jamón y queso",            7000),
        (3, "Tostadas",          "Con mantequilla y mermelada", 4000),
        (4, "Brownie",           "Brownie de chocolate",     4500),
        (4, "Porción de torta",  "Torta del día",            5500),
    ]

    for cat_id, nombre, desc, precio in productos:
        db.execute_query(
            "INSERT INTO productos (categoria_id, nombre, descripcion, precio) VALUES (%s, %s, %s, %s)",
            (cat_id, nombre, desc, precio)
        )

    print("Datos iniciales insertados.")
