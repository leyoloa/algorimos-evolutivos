

import tkinter as tk
from tkinter import ttk, messagebox
from database import conectar


def abrir_productos(ventana_principal):

    # ======================================
    # VENTANA DE PRODUCTOS
    # ======================================

    ventana = tk.Toplevel(ventana_principal)
    ventana.title("Gestion de productos")
    ventana.geometry("850x580")
    ventana.configure(bg="#F4F0E8")

    CAFE = "#493323"
    BLANCO = "#FFFFFF"

    tk.Label(
        ventana,
        text="GESTION DE PRODUCTOS",
        font=("Arial", 20, "bold"),
        bg="#F4F0E8",
        fg=CAFE
    ).pack(pady=15)

    # ======================================
    # FORMULARIO
    # ======================================

    formulario = tk.Frame(
        ventana,
        bg=BLANCO,
        padx=15,
        pady=15
    )

    formulario.pack(fill="x", padx=20, pady=10)

    tk.Label(
        formulario,
        text="Nombre:",
        bg=BLANCO
    ).grid(row=0, column=0, sticky="w", pady=5)

    entrada_nombre = tk.Entry(
        formulario,
        width=25
    )

    entrada_nombre.grid(row=0, column=1, padx=10)

    tk.Label(
        formulario,
        text="Categoria:",
        bg=BLANCO
    ).grid(row=0, column=2, sticky="w")

    categoria = ttk.Combobox(
        formulario,
        values=["Bebida", "Alimento", "Postre", "Otro"],
        width=20,
        state="readonly"
    )

    categoria.grid(row=0, column=3, padx=10)
    categoria.set("Bebida")

    tk.Label(
        formulario,
        text="Precio de venta:",
        bg=BLANCO
    ).grid(row=1, column=0, sticky="w", pady=10)

    entrada_precio = tk.Entry(
        formulario,
        width=25
    )

    entrada_precio.grid(row=1, column=1, padx=10)

    tk.Label(
        formulario,
        text="Costo de produccion:",
        bg=BLANCO
    ).grid(row=1, column=2, sticky="w")

    entrada_costo = tk.Entry(
        formulario,
        width=23
    )

    entrada_costo.grid(row=1, column=3, padx=10)

    # ======================================
    # TABLA DE PRODUCTOS
    # ======================================

    marco_tabla = tk.Frame(ventana)
    marco_tabla.pack(fill="both", expand=True, padx=20, pady=10)

    columnas = (
        "id",
        "nombre",
        "categoria",
        "precio",
        "costo"
    )

    tabla = ttk.Treeview(
        marco_tabla,
        columns=columnas,
        show="headings",
        height=12
    )

    tabla.heading("id", text="ID")
    tabla.heading("nombre", text="Producto")
    tabla.heading("categoria", text="Categoria")
    tabla.heading("precio", text="Precio")
    tabla.heading("costo", text="Costo")

    tabla.column("id", width=50, anchor="center")
    tabla.column("nombre", width=220)
    tabla.column("categoria", width=130)
    tabla.column("precio", width=110, anchor="center")
    tabla.column("costo", width=110, anchor="center")

    tabla.pack(fill="both", expand=True)

    # ======================================
    # ACTUALIZAR TABLA
    # ======================================

    def cargar_productos():

        for elemento in tabla.get_children():
            tabla.delete(elemento)

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT id, nombre, categoria, precio, costo
            FROM productos
            WHERE activo = 1
            ORDER BY id
        """)

        registros = cursor.fetchall()
        conexion.close()

        for registro in registros:
            tabla.insert("", "end", values=registro)

    # ======================================
    # LIMPIAR FORMULARIO
    # ======================================

    def limpiar():

        entrada_nombre.delete(0, tk.END)
        entrada_precio.delete(0, tk.END)
        entrada_costo.delete(0, tk.END)

        categoria.set("Bebida")

        for elemento in tabla.selection():
            tabla.selection_remove(elemento)

    # ======================================
    # VALIDAR INFORMACION
    # ======================================

    def obtener_datos():

        nombre = entrada_nombre.get().strip()
        tipo = categoria.get()

        try:
            precio = float(entrada_precio.get())
            costo = float(entrada_costo.get())

        except ValueError:
            messagebox.showerror(
                "Error",
                "El precio y el costo deben ser numeros."
            )
            return None

        if not nombre or not tipo:
            messagebox.showwarning(
                "Atencion",
                "Completa todos los campos."
            )
            return None

        if precio <= 0 or costo < 0:
            messagebox.showwarning(
                "Atencion",
                "El precio debe ser mayor a cero y "
                "el costo no puede ser negativo."
            )
            return None

        if costo > precio:
            messagebox.showwarning(
                "Atencion",
                "El costo no debe superar el precio de venta."
            )
            return None

        return nombre, tipo, precio, costo

    # ======================================
    # AGREGAR PRODUCTO
    # ======================================

    def agregar():

        datos = obtener_datos()

        if datos is None:
            return

        conexion = conectar()

        try:
            conexion.execute("""
                INSERT INTO productos
                (nombre, categoria, precio, costo)
                VALUES (?, ?, ?, ?)
            """, datos)

            conexion.commit()

            messagebox.showinfo(
                "Correcto",
                "Producto registrado correctamente."
            )

            limpiar()
            cargar_productos()

        except Exception as error:
            messagebox.showerror(
                "Error",
                "No se pudo registrar el producto.\n"
                + str(error)
            )

        finally:
            conexion.close()

    # ======================================
    # SELECCIONAR PRODUCTO
    # ======================================

    def seleccionar(event):

        seleccion = tabla.selection()

        if not seleccion:
            return

        valores = tabla.item(
            seleccion[0],
            "values"
        )

        entrada_nombre.delete(0, tk.END)
        entrada_precio.delete(0, tk.END)
        entrada_costo.delete(0, tk.END)

        entrada_nombre.insert(0, valores[1])
        categoria.set(valores[2])
        entrada_precio.insert(0, valores[3])
        entrada_costo.insert(0, valores[4])

    tabla.bind("<<TreeviewSelect>>", seleccionar)

    # ======================================
    # MODIFICAR PRODUCTO
    # ======================================

    def modificar():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Atencion",
                "Selecciona un producto de la tabla."
            )
            return

        datos = obtener_datos()

        if datos is None:
            return

        valores = tabla.item(
            seleccion[0],
            "values"
        )

        identificador = valores[0]

        conexion = conectar()

        try:
            conexion.execute("""
                UPDATE productos
                SET nombre = ?,
                    categoria = ?,
                    precio = ?,
                    costo = ?
                WHERE id = ?
            """, (*datos, identificador))

            conexion.commit()

            messagebox.showinfo(
                "Correcto",
                "Producto actualizado."
            )

            limpiar()
            cargar_productos()

        except Exception as error:
            messagebox.showerror(
                "Error",
                "No se pudo modificar el producto.\n"
                + str(error)
            )

        finally:
            conexion.close()

    # ======================================
    # ELIMINAR PRODUCTO
    # ======================================

    def eliminar():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Atencion",
                "Selecciona un producto."
            )
            return

        valores = tabla.item(
            seleccion[0],
            "values"
        )

        identificador = valores[0]

        confirmar = messagebox.askyesno(
            "Confirmar",
            "¿Deseas eliminar el producto "
            + valores[1] + "?"
        )

        if not confirmar:
            return

        conexion = conectar()

        try:
            # Baja logica para conservar el historial
            # de recetas y ventas.
            conexion.execute("""
                UPDATE productos
                SET activo = 0
                WHERE id = ?
            """, (identificador,))

            conexion.commit()

            messagebox.showinfo(
                "Correcto",
                "Producto eliminado del catalogo."
            )

            limpiar()
            cargar_productos()

        except Exception as error:
            messagebox.showerror(
                "Error",
                "No se pudo eliminar el producto.\n"
                + str(error)
            )

        finally:
            conexion.close()

    # ======================================
    # BOTONES
    # ======================================

    marco_botones = tk.Frame(
        ventana,
        bg="#F4F0E8"
    )

    marco_botones.pack(pady=15)

    tk.Button(
        marco_botones,
        text="AGREGAR",
        width=14,
        bg="#47765A",
        fg=BLANCO,
        command=agregar
    ).grid(row=0, column=0, padx=5)

    tk.Button(
        marco_botones,
        text="MODIFICAR",
        width=14,
        bg="#795548",
        fg=BLANCO,
        command=modificar
    ).grid(row=0, column=1, padx=5)

    tk.Button(
        marco_botones,
        text="ELIMINAR",
        width=14,
        bg="#A94442",
        fg=BLANCO,
        command=eliminar
    ).grid(row=0, column=2, padx=5)

    tk.Button(
        marco_botones,
        text="LIMPIAR",
        width=14,
        command=limpiar
    ).grid(row=0, column=3, padx=5)

    cargar_productos()
