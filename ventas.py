
import tkinter as tk
from tkinter import ttk, messagebox
from database import conectar


def abrir_ventas(ventana_principal):

    ventana = tk.Toplevel(ventana_principal)
    ventana.title("Registro de ventas")
    ventana.geometry("900x650")
    ventana.resizable(False, False)

    carrito = {}
    productos = {}

    # ======================================
    # TITULO
    # ======================================

    tk.Label(
        ventana,
        text="REGISTRO DE VENTAS",
        font=("Arial", 20, "bold")
    ).pack(pady=15)

    # ======================================
    # CARGAR PRODUCTOS
    # ======================================

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id, nombre, precio
        FROM productos
        WHERE activo = 1
        ORDER BY nombre
    """)

    registros = cursor.fetchall()
    conexion.close()

    for registro in registros:
        productos[registro[1]] = {
            "id": registro[0],
            "precio": float(registro[2])
        }

    # ======================================
    # FORMULARIO
    # ======================================

    marco = tk.LabelFrame(
        ventana,
        text="Agregar productos a la venta",
        padx=15,
        pady=15
    )
    marco.pack(padx=20, pady=10, fill="x")

    tk.Label(
        marco,
        text="Producto:"
    ).grid(row=0, column=0, padx=8, pady=8)

    lista_productos = ttk.Combobox(
        marco,
        values=list(productos.keys()),
        state="readonly",
        width=25
    )
    lista_productos.grid(row=0, column=1, padx=8)

    tk.Label(
        marco,
        text="Cantidad:"
    ).grid(row=0, column=2, padx=8)

    entrada_cantidad = tk.Entry(
        marco,
        width=10
    )
    entrada_cantidad.grid(row=0, column=3, padx=8)
    entrada_cantidad.insert(0, "1")

    # ======================================
    # TABLA DEL CARRITO
    # ======================================

    marco_tabla = tk.Frame(ventana)
    marco_tabla.pack(padx=20, pady=15, fill="both")

    columnas = (
        "id",
        "producto",
        "cantidad",
        "precio",
        "subtotal"
    )

    tabla = ttk.Treeview(
        marco_tabla,
        columns=columnas,
        show="headings",
        height=10
    )

    encabezados = {
        "id": "ID",
        "producto": "Producto",
        "cantidad": "Cantidad",
        "precio": "Precio",
        "subtotal": "Subtotal"
    }

    for columna in columnas:
        tabla.heading(
            columna,
            text=encabezados[columna]
        )

    tabla.column("id", width=50, anchor="center")
    tabla.column("producto", width=250)
    tabla.column("cantidad", width=100, anchor="center")
    tabla.column("precio", width=120, anchor="center")
    tabla.column("subtotal", width=130, anchor="center")

    tabla.pack(fill="both", expand=True)

    # ======================================
    # TOTAL
    # ======================================

    etiqueta_total = tk.Label(
        ventana,
        text="TOTAL: $0.00",
        font=("Arial", 18, "bold")
    )
    etiqueta_total.pack(pady=10)

    # ======================================
    # ACTUALIZAR TABLA Y TOTAL
    # ======================================

    def actualizar_carrito():

        for elemento in tabla.get_children():
            tabla.delete(elemento)

        total = 0

        for id_producto, datos in carrito.items():

            subtotal = datos["cantidad"] * datos["precio"]
            total += subtotal

            tabla.insert(
                "",
                tk.END,
                values=(
                    id_producto,
                    datos["nombre"],
                    datos["cantidad"],
                    f"${datos['precio']:.2f}",
                    f"${subtotal:.2f}"
                )
            )

        etiqueta_total.config(
            text=f"TOTAL: ${total:.2f}"
        )

    # ======================================
    # AGREGAR PRODUCTO
    # ======================================

    def agregar_producto():

        nombre = lista_productos.get()

        if nombre not in productos:
            messagebox.showwarning(
                "Atencion",
                "Selecciona un producto."
            )
            return

        try:
            cantidad = int(entrada_cantidad.get())

            if cantidad <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Error",
                "Introduce una cantidad entera mayor que cero."
            )
            return

        id_producto = productos[nombre]["id"]
        precio = productos[nombre]["precio"]

        if id_producto in carrito:

            carrito[id_producto]["cantidad"] += cantidad

        else:

            carrito[id_producto] = {
                "nombre": nombre,
                "cantidad": cantidad,
                "precio": precio
            }

        actualizar_carrito()

        entrada_cantidad.delete(0, tk.END)
        entrada_cantidad.insert(0, "1")

    # ======================================
    # ELIMINAR PRODUCTO DEL CARRITO
    # ======================================

    def eliminar_producto():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Atencion",
                "Selecciona un producto de la tabla."
            )
            return

        valores = tabla.item(
            seleccion[0],
            "values"
        )

        id_producto = int(valores[0])

        del carrito[id_producto]

        actualizar_carrito()

    # ======================================
    # REGISTRAR VENTA
    # ======================================

    def registrar_venta():

        if not carrito:
            messagebox.showwarning(
                "Atencion",
                "Agrega al menos un producto."
            )
            return

        conexion = conectar()
        cursor = conexion.cursor()

        try:

            # Comprobar disponibilidad de ingredientes
            requeridos = {}

            for id_producto, datos in carrito.items():

                cursor.execute("""
                    SELECT ingrediente_id, cantidad
                    FROM recetas
                    WHERE producto_id = ?
                """, (id_producto,))

                receta = cursor.fetchall()

                if not receta:
                    raise Exception(
                        "El producto " + datos["nombre"] +
                        " no tiene una receta registrada."
                    )

                for id_ingrediente, cantidad_receta in receta:

                    consumo = float(cantidad_receta) * datos["cantidad"]

                    requeridos[id_ingrediente] = (
                        requeridos.get(id_ingrediente, 0) + consumo
                    )

            # Verificar existencias
            for id_ingrediente, cantidad_necesaria in requeridos.items():

                cursor.execute("""
                    SELECT nombre, existencia
                    FROM ingredientes
                    WHERE id = ?
                """, (id_ingrediente,))

                ingrediente = cursor.fetchone()

                if ingrediente is None:
                    raise Exception("No se encontro un ingrediente.")

                nombre = ingrediente[0]
                existencia = float(ingrediente[1])

                if cantidad_necesaria > existencia:
                    raise Exception(
                        "Existencias insuficientes de " + nombre +
                        ". Disponible: " + str(existencia) +
                        ". Necesario: " + str(cantidad_necesaria)
                    )

            # Calcular total
            total = sum(
                datos["cantidad"] * datos["precio"]
                for datos in carrito.values()
            )

            # Crear venta
            cursor.execute("""
                INSERT INTO ventas (total)
                VALUES (?)
            """, (total,))

            id_venta = cursor.lastrowid

            # Guardar detalles y descontar ingredientes
            for id_producto, datos in carrito.items():

                cantidad = datos["cantidad"]
                precio = datos["precio"]
                subtotal = cantidad * precio

                cursor.execute("""
                    INSERT INTO detalle_ventas
                    (venta_id, producto_id, cantidad,
                     precio_unitario, subtotal)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    id_venta,
                    id_producto,
                    cantidad,
                    precio,
                    subtotal
                ))

            for id_ingrediente, cantidad_necesaria in requeridos.items():

                cursor.execute("""
                    UPDATE ingredientes
                    SET existencia = existencia - ?
                    WHERE id = ?
                """, (cantidad_necesaria, id_ingrediente))

            conexion.commit()

            messagebox.showinfo(
                "Venta registrada",
                "La venta se registro correctamente.\n\n"
                "Folio: " + str(id_venta) +
                "\nTotal: $" + f"{total:.2f}" +
                "\n\nEl inventario fue actualizado."
            )

            carrito.clear()
            actualizar_carrito()
            lista_productos.set("")

        except Exception as error:

            conexion.rollback()

            messagebox.showerror(
                "Error al registrar",
                str(error)
            )

        finally:
            conexion.close()

    # ======================================
    # BOTONES
    # ======================================

    marco_botones = tk.Frame(ventana)
    marco_botones.pack(pady=15)

    tk.Button(
        marco_botones,
        text="AGREGAR PRODUCTO",
        width=20,
        command=agregar_producto
    ).grid(row=0, column=0, padx=8)

    tk.Button(
        marco_botones,
        text="ELIMINAR PRODUCTO",
        width=20,
        command=eliminar_producto
    ).grid(row=0, column=1, padx=8)

    tk.Button(
        marco_botones,
        text="REGISTRAR VENTA",
        width=20,
        command=registrar_venta
    ).grid(row=0, column=2, padx=8)

    tk.Button(
        ventana,
        text="CERRAR",
        width=15,
        command=ventana.destroy
    ).pack(pady=5)
