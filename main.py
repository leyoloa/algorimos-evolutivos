import tkinter as tk
from tkinter import ttk, messagebox
from productos import abrir_productos
from inventario import abrir_inventario
from ventas import abrir_ventas
from reportes import abrir_reportes
# ==========================================
# SISTEMA CAFE INTELIGENTE
# ==========================================

ventana = tk.Tk()

ventana.title("Cafe Inteligente - Sistema de Gestion")
ventana.geometry("1000x650")
ventana.minsize(850, 550)

# Colores del sistema
FONDO = "#F4F0E8"
CAFE = "#493323"
CAFE_CLARO = "#795548"
BLANCO = "#FFFFFF"
VERDE = "#47765A"

ventana.configure(bg=FONDO)


# ==========================================
# FUNCIONES DEL MENU
# ==========================================

def mostrar_mensaje(modulo):
    messagebox.showinfo(
        "Cafe Inteligente",
        "El modulo de " + modulo +
        " se desarrollara en la siguiente etapa."
    )


def salir():
    respuesta = messagebox.askyesno(
        "Salir",
        "¿Deseas cerrar el sistema?"
    )

    if respuesta:
        ventana.destroy()


# ==========================================
# ENCABEZADO
# ==========================================

encabezado = tk.Frame(
    ventana,
    bg=CAFE,
    height=110
)

encabezado.pack(fill="x")
encabezado.pack_propagate(False)

titulo = tk.Label(
    encabezado,
    text="CAFE INTELIGENTE",
    font=("Arial", 25, "bold"),
    fg=BLANCO,
    bg=CAFE
)

titulo.pack(pady=(18, 5))

subtitulo = tk.Label(
    encabezado,
    text="Sistema de gestion y optimizacion de una cafeteria",
    font=("Arial", 11),
    fg="#E8DCCB",
    bg=CAFE
)

subtitulo.pack()


# ==========================================
# TITULO DEL MENU
# ==========================================

titulo_menu = tk.Label(
    ventana,
    text="PANEL PRINCIPAL",
    font=("Arial", 18, "bold"),
    bg=FONDO,
    fg=CAFE
)

titulo_menu.pack(pady=25)


# ==========================================
# CONTENEDOR DE BOTONES
# ==========================================

panel = tk.Frame(
    ventana,
    bg=FONDO
)

panel.pack(expand=True)


def crear_boton(texto, fila, columna, funcion):
    boton = tk.Button(
        panel,
        text=texto,
        font=("Arial", 13, "bold"),
        bg=CAFE_CLARO,
        fg=BLANCO,
        activebackground=CAFE,
        activeforeground=BLANCO,
        width=22,
        height=3,
        relief="flat",
        cursor="hand2",
        command=funcion
    )

    boton.grid(
        row=fila,
        column=columna,
        padx=15,
        pady=15
    )


# ==========================================
# BOTONES DEL MENU PRINCIPAL
# ==========================================

crear_boton(
    "PRODUCTOS",
    0, 0,
    lambda: abrir_productos(ventana)
)

crear_boton(
    "INVENTARIO",
    0, 1,
    lambda: abrir_inventario(ventana)
)

crear_boton(
    "VENTAS",
    1, 0,
    lambda: abrir_ventas(ventana)
)

crear_boton(
    "OPTIMIZACION GENETICA",
    1, 1,
    lambda: mostrar_mensaje("Optimizacion genetica")
)

crear_boton(
    "REPORTES Y ESTADISTICAS",
    2, 0,
    lambda: abrir_reportes(ventana)
)

crear_boton(
    "SALIR",
    2, 1,
    salir
)





# ==========================================
# PIE DE PAGINA
# ==========================================

pie = tk.Label(
    ventana,
    text="Proyecto de Algoritmos Evolutivos | Python",
    font=("Arial", 10),
    bg=FONDO,
    fg=CAFE
)

pie.pack(pady=15)


# ==========================================
# EJECUCION DEL SISTEMA
# ==========================================

ventana.mainloop()
