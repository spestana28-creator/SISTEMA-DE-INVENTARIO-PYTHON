from decimal import Decimal, InvalidOperation
from pathlib import Path

from openpyxl import load_workbook

from database.connection import db


def importar_productos_excel(ruta_excel: str) -> dict:
    productos = _leer_productos_excel(ruta_excel)
    insertados = 0
    actualizados = 0

    for producto in productos:
        categoria_id = _obtener_o_crear_categoria(producto["categoria"])
        existente = db.fetch_one(
            """
            SELECT id
            FROM productos
            WHERE categoria_id = %s AND LOWER(nombre) = LOWER(%s)
            LIMIT 1
            """,
            (categoria_id, producto["nombre"]),
        )

        if existente:
            db.execute_query(
                """
                UPDATE productos
                SET nombre = %s, precio = %s, descripcion = %s, activo = 1
                WHERE id = %s
                """,
                (
                    producto["nombre"],
                    producto["precio"],
                    producto["descripcion"],
                    existente["id"],
                ),
            )
            actualizados += 1
        else:
            db.execute_query(
                """
                INSERT INTO productos (categoria_id, nombre, descripcion, precio)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    categoria_id,
                    producto["nombre"],
                    producto["descripcion"],
                    producto["precio"],
                ),
            )
            insertados += 1

    return {
        "leidos": len(productos),
        "insertados": insertados,
        "actualizados": actualizados,
    }


def reemplazar_catalogo_excel(ruta_excel: str) -> dict:
    """Deja activo solo el catalogo incluido en el archivo de Excel."""
    db.execute_query("UPDATE productos SET activo = 0")
    db.execute_query("UPDATE categorias SET activo = 0")
    return importar_productos_excel(ruta_excel)


def _leer_productos_excel(ruta_excel: str) -> list[dict]:
    path = Path(ruta_excel)
    if not path.exists():
        raise FileNotFoundError(f"No existe el archivo: {ruta_excel}")

    workbook = load_workbook(path, data_only=True, read_only=True)
    sheet = workbook.active

    headers = [
        str(cell).strip().lower() if cell is not None else ""
        for cell in next(sheet.iter_rows(min_row=1, max_row=1, values_only=True))
    ]

    categoria_idx = _buscar_columna(headers, "categoria")
    nombre_idx = _buscar_columna(headers, "nombre", "producto")
    precio_idx = _buscar_columna(headers, "precio", "valor")
    descripcion_idx = _buscar_columna(headers, "descripcion", "descripción")

    productos = []
    categoria_actual = None

    for row in sheet.iter_rows(min_row=2, values_only=True):
        categoria = _limpiar_texto(row[categoria_idx]) if categoria_idx is not None else None
        nombre = _limpiar_texto(row[nombre_idx]) if nombre_idx is not None else None
        precio = row[precio_idx] if precio_idx is not None else None

        if categoria:
            categoria_actual = categoria

        if not nombre or precio in (None, ""):
            continue
        if not categoria_actual:
            raise ValueError(f"El producto {nombre} no tiene categoria.")

        descripcion = ""
        if descripcion_idx is not None and descripcion_idx < len(row):
            descripcion = _limpiar_texto(row[descripcion_idx])

        productos.append(
            {
                "categoria": categoria_actual,
                "nombre": nombre,
                "descripcion": descripcion,
                "precio": _limpiar_precio(precio),
            }
        )

    if not productos:
        raise ValueError("No se encontraron productos para importar.")

    return productos


def _buscar_columna(headers: list[str], *nombres: str) -> int | None:
    for nombre in nombres:
        if nombre in headers:
            return headers.index(nombre)
    return None


def _obtener_o_crear_categoria(nombre: str) -> int:
    categoria = db.fetch_one(
        "SELECT id FROM categorias WHERE LOWER(nombre) = LOWER(%s) LIMIT 1",
        (nombre,),
    )
    if categoria:
        db.execute_query(
            "UPDATE categorias SET nombre = %s, activo = 1 WHERE id = %s",
            (nombre, categoria["id"]),
        )
        return categoria["id"]

    return db.get_last_insert_id(
        "INSERT INTO categorias (nombre, descripcion) VALUES (%s, %s)",
        (nombre, ""),
    )


def _limpiar_texto(value) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _limpiar_precio(value) -> Decimal:
    if isinstance(value, str):
        value = value.replace("$", "").replace(".", "").replace(",", ".").strip()

    try:
        return Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"Precio invalido: {value}") from exc
