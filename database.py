
import sqlite3
from pathlib import Path

# ==========================================
# BASE DE DATOS - CAFE INTELIGENTE
# ==========================================

RUTA = Path(__file__).resolve().parent
DB_PATH = RUTA / "cafeteria.db"


def conectar():
    conexion = sqlite3.connect(DB_PATH)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_base_datos():

    conexion = conectar()
    cursor = conexion.cursor()

    # ======================================
    # 1. TABLA DE PRODUCTOS
    # ======================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL,
            costo REAL NOT NULL,
            activo INTEGER DEFAULT 1
        )
    """)

    # ======================================
    # 2. TABLA DE INGREDIENTES
    # ======================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ingredientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL,
            unidad TEXT NOT NULL,
            existencia REAL NOT NULL,
            minimo REAL DEFAULT 0
        )
    """)

    # ======================================
    # 3. TABLA DE RECETAS
    # ======================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recetas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto_id INTEGER NOT NULL,
            ingrediente_id INTEGER NOT NULL,
            cantidad REAL NOT NULL,

            FOREIGN KEY (producto_id)
                REFERENCES productos(id),

            FOREIGN KEY (ingrediente_id)
                REFERENCES ingredientes(id),

            UNIQUE(producto_id, ingrediente_id)
        )
    """)

    # ======================================
    # 4. TABLA DE VENTAS
    # ======================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT DEFAULT CURRENT_TIMESTAMP,
            total REAL NOT NULL
        )
    """)

    # ======================================
    # 5. DETALLES DE VENTAS
    # ======================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS detalle_ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venta_id INTEGER NOT NULL,
            producto_id INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            precio_unitario REAL NOT NULL,
            subtotal REAL NOT NULL,

            FOREIGN KEY (venta_id)
                REFERENCES ventas(id),

            FOREIGN KEY (producto_id)
                REFERENCES productos(id)
        )
    """)

    # ======================================
    # 6. PRODUCTOS DE EJEMPLO
    # ======================================

    productos = [
        ("Cafe americano", "Bebida", 30, 10),
        ("Capuchino", "Bebida", 45, 18),
        ("Cafe latte", "Bebida", 42, 16),
        ("Sandwich", "Alimento", 55, 25),
        ("Galletas", "Alimento", 20, 7),
        ("Chocolate frio", "Bebida", 40, 15),
        ("Chocolate caliente", "Bebida", 40, 15)
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO productos
        (nombre, categoria, precio, costo)
        VALUES (?, ?, ?, ?)
    """, productos)

    # ======================================
    # 7. INGREDIENTES DE EJEMPLO
    # ======================================

    ingredientes = [
        ("Cafe", "gramos", 2000, 200),
        ("Leche", "mililitros", 5000, 500),
        ("Agua", "mililitros", 10000, 1000),
        ("Vasos", "piezas", 100, 10),
        ("Pan", "rebanadas", 100, 10),
        ("Queso", "gramos", 2000, 200),
        ("Jamon", "gramos", 1500, 150),
        ("Galletas", "piezas", 100, 10),
        ("Chocolate en polvo", "gramos", 1500, 150)
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO ingredientes
        (nombre, unidad, existencia, minimo)
        VALUES (?, ?, ?, ?)
    """, ingredientes)

    # ======================================
    # 8. IDENTIFICAR PRODUCTOS E INGREDIENTES
    # ======================================

    productos_id = {
        nombre: identificador
        for identificador, nombre in cursor.execute(
            "SELECT id, nombre FROM productos"
        ).fetchall()
    }

    ingredientes_id = {
        nombre: identificador
        for identificador, nombre in cursor.execute(
            "SELECT id, nombre FROM ingredientes"
        ).fetchall()
    }

    # ======================================
    # 9. RECETAS DE LOS PRODUCTOS
    # ======================================

    recetas = [
        ("Cafe americano", "Cafe", 18),
        ("Cafe americano", "Agua", 200),
        ("Cafe americano", "Vasos", 1),

        ("Capuchino", "Cafe", 18),
        ("Capuchino", "Leche", 150),
        ("Capuchino", "Agua", 30),
        ("Capuchino", "Vasos", 1),

        ("Cafe latte", "Cafe", 18),
        ("Cafe latte", "Leche", 200),
        ("Cafe latte", "Agua", 30),
        ("Cafe latte", "Vasos", 1),

        ("Sandwich", "Pan", 2),
        ("Sandwich", "Queso", 30),
        ("Sandwich", "Jamon", 30),

        ("Galletas", "Galletas", 1),

      # Receta de chocolate
("Chocolate frio", "Chocolate en polvo", 25),
("Chocolate frio", "Leche", 200),
("Chocolate frio", "Agua", 30),
("Chocolate frio", "Vasos", 1),

# Receta de chocolate caliente
("Chocolate caliente", "Chocolate en polvo", 25),
("Chocolate caliente", "Leche", 200),
("Chocolate caliente", "Agua", 30),
("Chocolate caliente", "Vasos", 1)
    ]

    for producto, ingrediente, cantidad in recetas:

        cursor.execute("""
            INSERT OR IGNORE INTO recetas
            (producto_id, ingrediente_id, cantidad)
            VALUES (?, ?, ?)
        """, (
            productos_id[producto],
            ingredientes_id[ingrediente],
            cantidad
        ))

    # ======================================
    # 10. GUARDAR CAMBIOS
    # ======================================

    conexion.commit()

    # ======================================
    # 11. COMPROBACION
    # ======================================

    total_productos = cursor.execute(
        "SELECT COUNT(*) FROM productos"
    ).fetchone()[0]

    total_ingredientes = cursor.execute(
        "SELECT COUNT(*) FROM ingredientes"
    ).fetchone()[0]

    total_recetas = cursor.execute(
        "SELECT COUNT(*) FROM recetas"
    ).fetchone()[0]

    conexion.close()

    print("===================================")
    print(" CAFE INTELIGENTE")
    print(" BASE DE DATOS ACTUALIZADA")
    print("===================================")
    print("Productos:", total_productos)
    print("Ingredientes:", total_ingredientes)
    print("Recetas:", total_recetas)
    print("Ubicacion:", DB_PATH)
    print("===================================")


# ==========================================
# EJECUTAR
# ==========================================

if __name__ == "__main__":
    crear_base_datos()
