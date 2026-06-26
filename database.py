"""
database.py
Maneja la conexión a SQLite y la creación de tablas.
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "finanzas.db"

CATEGORIAS_INGRESO = ["Sueldo", "Freelance", "Inversiones", "Otro ingreso"]
CATEGORIAS_GASTO = ["Comida", "Transporte", "Servicios", "Ocio", "Salud", "Otro gasto"]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            tipo TEXT NOT NULL CHECK (tipo IN ('ingreso', 'gasto')),
            categoria TEXT NOT NULL,
            descripcion TEXT,
            monto REAL NOT NULL CHECK (monto > 0),
            creado_en TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS metas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            objetivo REAL NOT NULL CHECK (objetivo > 0),
            actual REAL NOT NULL DEFAULT 0 CHECK (actual >= 0),
            emoji TEXT DEFAULT '🎯',
            completada INTEGER NOT NULL DEFAULT 0,
            creado_en TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
