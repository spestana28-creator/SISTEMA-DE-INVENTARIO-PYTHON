from decimal import Decimal

from database.connection import db


class ProductosService:
    def listar_categorias(self) -> list[dict]:
        return db.fetch_all(
            """
            SELECT id, nombre
            FROM categorias
            WHERE activo = 1
            ORDER BY nombre
            """
        )

    def listar_productos(
        self,
        texto_producto: str = "",
        texto_categoria: str = "",
        incluir_inactivos: bool = False,
    ) -> list[dict]:
        filtros = []
        params = []
        if texto_producto:
            filtros.append("AND LOWER(p.nombre) LIKE LOWER(%s)")
            params.append(f"%{texto_producto}%")
        if texto_categoria:
            filtros.append("AND LOWER(c.nombre) LIKE LOWER(%s)")
            params.append(f"%{texto_categoria}%")

        filtro_activos = "" if incluir_inactivos else "AND p.activo = 1 AND c.activo = 1"

        return db.fetch_all(
            """
            SELECT
                p.id,
                p.nombre,
                p.descripcion,
                p.precio,
                p.activo,
                c.nombre AS categoria
            FROM productos p
            INNER JOIN categorias c ON c.id = p.categoria_id
            WHERE 1 = 1
            """ + filtro_activos + """
            """ + "\n".join(filtros) + """
            ORDER BY c.nombre, p.nombre
            """,
            tuple(params),
        )

    def crear_producto(
        self,
        categoria: str,
        nombre: str,
        descripcion: str,
        precio,
        activo: bool = True,
    ) -> int:
        categoria_id = self._obtener_o_crear_categoria(categoria)
        self._validar_producto(categoria_id, nombre)

        return db.get_last_insert_id(
            """
            INSERT INTO productos (categoria_id, nombre, descripcion, precio, activo)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                categoria_id,
                nombre.strip(),
                descripcion.strip() or None,
                Decimal(str(precio)),
                1 if activo else 0,
            ),
        )

    def actualizar_producto(
        self,
        producto_id: int,
        categoria: str,
        nombre: str,
        descripcion: str,
        precio,
        activo: bool = True,
    ) -> None:
        categoria_id = self._obtener_o_crear_categoria(categoria)
        self._validar_producto(categoria_id, nombre, producto_id)

        db.execute_query(
            """
            UPDATE productos
            SET categoria_id = %s,
                nombre = %s,
                descripcion = %s,
                precio = %s,
                activo = %s
            WHERE id = %s
            """,
            (
                categoria_id,
                nombre.strip(),
                descripcion.strip() or None,
                Decimal(str(precio)),
                1 if activo else 0,
                producto_id,
            ),
        )

    def _obtener_o_crear_categoria(self, nombre: str) -> int:
        nombre = nombre.strip()
        if not nombre:
            raise ValueError("La categoria es obligatoria.")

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
            "INSERT INTO categorias (nombre, descripcion, activo) VALUES (%s, %s, 1)",
            (nombre, ""),
        )

    def _validar_producto(
        self,
        categoria_id: int,
        nombre: str,
        producto_id: int | None = None,
    ) -> None:
        nombre = nombre.strip()
        if not nombre:
            raise ValueError("El nombre del producto es obligatorio.")

        existente = db.fetch_one(
            """
            SELECT id
            FROM productos
            WHERE categoria_id = %s
              AND LOWER(nombre) = LOWER(%s)
              AND (%s IS NULL OR id <> %s)
            LIMIT 1
            """,
            (categoria_id, nombre, producto_id, producto_id),
        )
        if existente:
            raise ValueError("Ya existe un producto con ese nombre en esa categoria.")
