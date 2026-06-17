import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()


class DatabaseConnection:
    _instance = None
    _connection = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_connection(self):
        if self._connection is None or not self._connection.is_connected():
            self._connect()
        return self._connection

    def _connect(self):
        try:
            self._connection = mysql.connector.connect(
                host=os.getenv("DB_HOST", "localhost"),
                port=int(os.getenv("DB_PORT", 3306)),
                database=os.getenv("DB_NAME", "cafeteria_db"),
                user=os.getenv("DB_USER", "root"),
                password=os.getenv("DB_PASSWORD", ""),
                autocommit=False,
                charset="utf8mb4",
            )
            print("Conexion a MySQL establecida.")
        except Error as e:
            print(f"Error al conectar a MySQL: {e}")
            raise

    def close(self):
        if self._connection and self._connection.is_connected():
            self._connection.close()
            print("Conexion cerrada.")

    def execute_query(self, query: str, params: tuple = None) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params or ())
            conn.commit()
            return cursor.rowcount
        except Error as e:
            conn.rollback()
            raise Exception(f"Error en BD: {e}")
        finally:
            cursor.close()

    def get_last_insert_id(self, query: str, params: tuple = None) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params or ())
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            conn.rollback()
            raise Exception(f"Error en BD: {e}")
        finally:
            cursor.close()

    def fetch_all(self, query: str, params: tuple = None) -> list:
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            return cursor.fetchall()
        except Error as e:
            raise Exception(f"Error en BD: {e}")
        finally:
            cursor.close()

    def fetch_one(self, query: str, params: tuple = None) -> dict:
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            return cursor.fetchone()
        except Error as e:
            raise Exception(f"Error en BD: {e}")
        finally:
            cursor.close()


db = DatabaseConnection()