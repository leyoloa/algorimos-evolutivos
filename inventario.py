
import tkinter as tk
from tkinter import ttk, messagebox
from database import conectar


def abrir_inventario(ventana_principal):

    ventana = tk.Toplevel(ventana_principal)
    ventana.title("Control de inventario")
    ventana.geometry("850x570")
    ventana.resizable(False, False)

    # ======================================
    # TITULO
    # ======================================

    titulo = tk.Label(
        ventana,
        text="CONTROL DE INVENTARIO",
        font=("Arial", 18, "bold")
    )
    titulo.pack(pady=15)

    subtitulo = tk.Label(
        ventana,
        text="Consulta y actualizacion de existencias"
    )
    subtitulo.pack()

    # ======================================
    # TABLA DE INGREDIENTES
    # ======================================

    marco_tabla = tk.Frame(ventana)
    marco_tabla.pack(padx=20, pady=15, fill="both")

    columnas = (
        "id",
        "nombre",
        "unidad",
        "existencia",
        "minimo",
        "estado"
    )

    tabla = ttk.Treeview(
        marco_tabla,
        columns=columnas,
        show="headings",
        height=12
    )

    encabezados = {
        "id": "ID",
        "nombre": "Ingrediente",
        "unidad": "Unidad",
        "existencia": "Existencia",
        "minimo": "Minimo",
        "estado": "Estado"
    }

    for columna in columnas:
        tabla.heading(
            columna,
            text=encabezados[columna]
        )

    tabla.column("id", width=45, anchor="center")
    tabla.column("nombre", width=190)
    tabla.column("unidad", width=100, anchor="center")
    tabla.column("existencia", width=110, anchor="center")
    tabla.column("minimo", width=100, anchor="center")
    tabla.column("estado", width=130, anchor="center")

    tabla.pack(fill="both", expand=True)

    # ======================================
    # CARGAR INGREDIENTES
    # ======================================

    def cargar_ingredientes():

        for elemento in tabla.get_children():
            tabla.delete(elemento)

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT id, nombre, unidad, existencia, minimo
            FROM ingredientes
            ORDER BY nombre
        """)

        ingredientes = cursor.fetchall()
        conexion.close()

        for ingrediente in ingredientes:

            id_ingrediente = ingrediente[0]
            nombre = ingrediente[1]
            unidad = ingrediente[2]
            existencia = ingrediente[3]
            minimo = ingrediente[4]

            if existencia <= minimo:
                estado = "BAJO"
            else:
                estado = "DISPONIBLE"

            tabla.insert(
                "",
                tk.END,
                values=(
                    id_ingrediente,
                    nombre,
                    unidad,
                    existencia,
                    minimo,
                    estado
                )
            )

    # ======================================
    # FORMULARIO DE ACTUALIZACION
    # ======================================

    marco_formulario = tk.LabelFrame(
        ventana,
        text="Actualizar existencia",
        padx=15,
        pady=10
    )
    marco_formulario.pack(padx=20, pady=10, fill="x")

    tk.Label(
        marco_formulario,
        text="Ingrediente:"
    ).grid(row=0, column=0, padx=8, pady=8)

    entrada_nombre = tk.Entry(
        marco_formulario,
        width=22,
        state="readonly"
    )
    entrada_nombre.grid(row=0, column=1, padx=8)

    tk.Label(
        marco_formulario,
        text="Nueva existencia:"
    ).grid(row=0, column=2, padx=8)

    entrada_existencia = tk.Entry(
        marco_formulario,
        width=15
    )
    entrada_existencia.grid(row=0, column=3, padx=8)

    # ======================================
    # SELECCIONAR INGREDIENTE
    # ======================================

    def seleccionar(event):

        seleccion = tabla.selection()

        if not seleccion:
            return

        valores = tabla.item(
            seleccion[0],
            "values"
        )

        entrada_nombre.config(state="normal")
        entrada_nombre.delete(0, tk.END)
        entrada_nombre.insert(0, valores[1])
        entrada_nombre.config(state="readonly")

        entrada_existencia.delete(0, tk.END)
        entrada_existencia.insert(0, valores[3])

    tabla.bind(
        "<<TreeviewSelect>>",
        seleccionar
    )

    # ======================================
    # ACTUALIZAR EXISTENCIA
    # ======================================

    def actualizar_existencia():

        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Atencion",
                "Selecciona un ingrediente."
            )
            return

        try:
            nueva_existencia = float(
                entrada_existencia.get()
            )

            if nueva_existencia < 0:
                messagebox.showerror(
                    "Error",
                    "La existencia no puede ser negativa."
                )
                return

        except ValueError:
            messagebox.showerror(
                "Error",
                "Introduce una cantidad numerica valida."
            )
            return

        valores = tabla.item(
            seleccion[0],
            "values"
        )

        id_ingrediente = valores[0]

        conexion = conectar()
        cursor = conexion.cursor()

        cursor.execute("""
            UPDATE ingredientes
            SET existencia = ?
            WHERE id = ?
        """, (nueva_existencia, id_ingrediente))

        conexion.commit()
        conexion.close()

        messagebox.showinfo(
            "Actualizacion",
            "La existencia se actualizo correctamente."
        )

        entrada_nombre.config(state="normal")
        entrada_nombre.delete(0, tk.END)
        entrada_nombre.config(state="readonly")
        entrada_existencia.delete(0, tk.END)

        cargar_ingredientes()

    # ======================================
    # BOTONES
    # ======================================

    marco_botones = tk.Frame(ventana)
    marco_botones.pack(pady=12)

    tk.Button(
        marco_botones,
        text="ACTUALIZAR EXISTENCIA",
        width=23,
        command=actualizar_existencia
    ).grid(row=0, column=0, padx=8)

    tk.Button(
        marco_botones,
        text="ACTUALIZAR TABLA",
        width=18,
        command=cargar_ingredientes
    ).grid(row=0, column=1, padx=8)

    tk.Button(
        marco_botones,
        text="CERRAR",
        width=12,
        command=ventana.destroy
    ).grid(row=0, column=2, padx=8)

    # ======================================
    # INICIAR MODULO
    # ======================================

    cargar_ingredientes()
