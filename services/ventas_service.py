from datetime import date
from decimal import Decimal

from mysql.connector import Error

from database.connection import db


class VentasService:
    def listar_categorias(self) -> list[dict]:
        """Devuelve las categorias activas."""
        return db.fetch_all(
            """
            SELECT id, nombre
            FROM categorias
            WHERE activo = 1
            ORDER BY nombre
            """
        )

    def listar_productos(self, categoria_id: int | None = None) -> list[dict]:
        """Devuelve los productos activos disponibles para vender."""
        params = ()
        filtro_categoria = ""
        if categoria_id:
            filtro_categoria = "AND p.categoria_id = %s"
            params = (categoria_id,)

        return db.fetch_all(
            """
            SELECT
                p.id,
                p.nombre,
                p.descripcion,
                p.precio,
                c.nombre AS categoria
            FROM productos p
            INNER JOIN categorias c ON c.id = p.categoria_id
            WHERE p.activo = 1 AND c.activo = 1
            """ + filtro_categoria + """
            ORDER BY c.nombre, p.nombre
            """,
            params,
        )

    def obtener_caja_abierta(self) -> dict:
        """Busca la caja abierta del dia o la crea si no existe."""
        hoy = date.today()
        caja = db.fetch_one(
            "SELECT id, fecha, estado FROM caja WHERE fecha = %s",
            (hoy,),
        )
        if caja and caja["estado"] == "abierta":
            return caja
        if caja:
            raise ValueError("La caja de hoy esta cerrada. No se pueden registrar ventas.")

        caja_id = db.get_last_insert_id(
            """
            INSERT INTO caja (fecha, monto_apertura, estado, observaciones)
            VALUES (%s, 0.00, 'abierta', 'Apertura automatica desde ventas')
            """,
            (hoy,),
        )
        return {"id": caja_id, "fecha": hoy, "estado": "abierta"}

    def registrar_venta(
        self,
        items: list[dict],
        metodo_pago: str,
        observaciones: str = "",
    ) -> int:
        """Registra una venta completa junto con su detalle."""
        if not items:
            raise ValueError("La venta debe tener al menos un producto.")

        caja = self.obtener_caja_abierta()
        total = sum(Decimal(str(item["subtotal"])) for item in items)

        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            venta_id = self._obtener_siguiente_venta_id(cursor)
            cursor.execute(
                """
                INSERT INTO ventas (id, caja_id, total, metodo_pago, observaciones)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (venta_id, caja["id"], total, metodo_pago, observaciones or None),
            )

            for item in items:
                cursor.execute(
                    """
                    INSERT INTO detalle_ventas
                        (venta_id, producto_id, cantidad, precio_unitario, subtotal)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        venta_id,
                        item["producto_id"],
                        item["cantidad"],
                        Decimal(str(item["precio_unitario"])),
                        Decimal(str(item["subtotal"])),
                    ),
                )

            conn.commit()
            return venta_id
        except Error as e:
            conn.rollback()
            raise Exception(f"Error al registrar la venta: {e}") from e
        finally:
            cursor.close()

    def eliminar_venta(self, venta_id: int) -> None:
        """Elimina una venta y deja disponible su numero."""
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id FROM ventas WHERE id = %s", (venta_id,))
            if not cursor.fetchone():
                raise ValueError(f"No existe la venta #{venta_id}.")

            cursor.execute("DELETE FROM detalle_ventas WHERE venta_id = %s", (venta_id,))
            cursor.execute("DELETE FROM ventas WHERE id = %s", (venta_id,))
            self._reiniciar_autoincrement(cursor, "ventas")
            self._reiniciar_autoincrement(cursor, "detalle_ventas")
            conn.commit()
        except Error as e:
            conn.rollback()
            raise Exception(f"Error al eliminar la venta: {e}") from e
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def listar_historial_ventas(self, fecha: date | None = None) -> list[dict]:
        """Devuelve las ventas registradas con un resumen de productos."""
        filtro_fecha = ""
        params = ()
        if fecha:
            filtro_fecha = "WHERE DATE(v.fecha) = %s"
            params = (fecha,)

        return db.fetch_all(
            f"""
            SELECT
                v.id,
                v.fecha,
                v.total,
                v.metodo_pago,
                v.estado,
                COALESCE(
                    GROUP_CONCAT(
                        CONCAT(dv.cantidad, ' x ', p.nombre)
                        ORDER BY p.nombre
                        SEPARATOR ', '
                    ),
                    ''
                ) AS detalle
            FROM ventas v
            LEFT JOIN detalle_ventas dv ON dv.venta_id = v.id
            LEFT JOIN productos p ON p.id = dv.producto_id
            {filtro_fecha}
            GROUP BY v.id, v.fecha, v.total, v.metodo_pago, v.estado
            ORDER BY v.fecha DESC, v.id DESC
            """,
            params,
        )

    def obtener_resumen_ventas(self, fecha_inicio: date, fecha_fin: date) -> dict:
        """Totaliza ventas completadas entre dos fechas inclusive."""
        resumen = db.fetch_one(
            """
            SELECT
                COUNT(*) AS ventas,
                COALESCE(SUM(total), 0) AS total
            FROM ventas
            WHERE estado = 'completada'
              AND DATE(fecha) BETWEEN %s AND %s
            """,
            (fecha_inicio, fecha_fin),
        )
        return {
            "ventas": int(resumen["ventas"] or 0),
            "total": Decimal(str(resumen["total"] or 0)),
        }

    def listar_totales_por_dia(self, fecha_inicio: date, fecha_fin: date) -> list[dict]:
        """Agrupa ventas por dia en un rango de fechas."""
        return db.fetch_all(
            """
            SELECT
                DATE(fecha) AS dia,
                COUNT(*) AS ventas,
                COALESCE(SUM(total), 0) AS total
            FROM ventas
            WHERE estado = 'completada'
              AND DATE(fecha) BETWEEN %s AND %s
            GROUP BY DATE(fecha)
            ORDER BY dia
            """,
            (fecha_inicio, fecha_fin),
        )

    def _obtener_siguiente_venta_id(self, cursor) -> int:
        cursor.execute("SELECT id FROM ventas ORDER BY id")
        esperado = 1
        for (venta_id,) in cursor.fetchall():
            if venta_id > esperado:
                break
            esperado = venta_id + 1
        return esperado

    def _reiniciar_autoincrement(self, cursor, tabla: str) -> None:
        if tabla not in {"ventas", "detalle_ventas"}:
            raise ValueError("Tabla no permitida para reiniciar autoincrement.")

        cursor.execute(f"SELECT COALESCE(MAX(id), 0) + 1 FROM {tabla}")
        siguiente_id = cursor.fetchone()[0]
        cursor.execute(f"ALTER TABLE {tabla} AUTO_INCREMENT = {int(siguiente_id)}")
