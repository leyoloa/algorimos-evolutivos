
import os
import csv
import tkinter as tk
from tkinter import messagebox

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ==========================================================
# CAFE INTELIGENTE
# MODULO DE REPORTES Y ESTADISTICAS
# ==========================================================

CARPETA = os.path.dirname(os.path.abspath(__file__))


# ==========================================================
# 1. LEER ARCHIVOS CSV
# ==========================================================

def leer_csv(nombre_archivo):

    ruta = os.path.join(CARPETA, nombre_archivo)

    if not os.path.exists(ruta):
        raise FileNotFoundError(
            "No se encontro el archivo: " + nombre_archivo
        )

    with open(
        ruta,
        "r",
        encoding="utf-8-sig"
    ) as archivo:

        lector = csv.DictReader(archivo)

        return list(lector)


# ==========================================================
# 2. GENERAR REPORTES
# ==========================================================

def abrir_reportes(ventana_principal=None):

    try:

        historial = leer_csv("historial_optimizacion.csv")
        productos = leer_csv("resultado_optimizacion.csv")
        ingredientes = leer_csv("consumo_ingredientes.csv")

    except Exception as error:

        messagebox.showerror(
            "Error de reportes",
            str(error)
        )

        return

    # Crear ventana

    ventana = tk.Toplevel(ventana_principal)

    ventana.title("Cafe Inteligente - Reportes y Estadisticas")
    ventana.geometry("1100x800")
    ventana.configure(bg="#F2F2F2")

    titulo = tk.Label(
        ventana,
        text="REPORTES Y ESTADISTICAS",
        font=("Arial", 20, "bold"),
        bg="#F2F2F2"
    )

    titulo.pack(pady=15)

    # ======================================================
    # DATOS DE LAS GENERACIONES
    # ======================================================

    generaciones = [
        int(fila["generacion"])
        for fila in historial
    ]

    mejores = [
        float(fila["mejor_ganancia"])
        for fila in historial
    ]

    promedios = [
        float(fila["promedio"])
        for fila in historial
    ]

    # ======================================================
    # DATOS DE PRODUCTOS
    # ======================================================

    nombres_productos = [
        fila["producto"]
        for fila in productos
    ]

    cantidades_productos = [
        int(fila["cantidad"])
        for fila in productos
    ]

    ganancias_productos = [
        float(fila["ganancia_total"])
        for fila in productos
    ]

    # ======================================================
    # DATOS DE INGREDIENTES
    # ======================================================

    nombres_ingredientes = [
        fila["ingrediente"]
        for fila in ingredientes
    ]

    utilizados = [
        float(fila["utilizado"])
        for fila in ingredientes
    ]

    disponibles = [
        float(fila["disponible"])
        for fila in ingredientes
    ]

    porcentajes = [
        float(fila["porcentaje_utilizado"])
        for fila in ingredientes
    ]

    # ======================================================
    # CREAR FIGURA
    # ======================================================

    figura, ejes = plt.subplots(
        2,
        2,
        figsize=(13, 8)
    )

    figura.suptitle(
        "Analisis de optimizacion de produccion",
        fontsize=15,
        fontweight="bold"
    )

    # ======================================================
    # GRAFICA 1: EVOLUCION DE GANANCIA
    # ======================================================

    ejes[0, 0].plot(
        generaciones,
        mejores,
        marker="o",
        label="Mejor ganancia"
    )

    ejes[0, 0].set_title(
        "Evolucion de la mejor ganancia"
    )

    ejes[0, 0].set_xlabel("Generacion")
    ejes[0, 0].set_ylabel("Ganancia ($)")
    ejes[0, 0].grid(True)
    ejes[0, 0].legend()

    # ======================================================
    # GRAFICA 2: MEJOR GANANCIA VS PROMEDIO
    # ======================================================

    ejes[0, 1].plot(
        generaciones,
        mejores,
        marker="o",
        label="Mejor ganancia"
    )

    ejes[0, 1].plot(
        generaciones,
        promedios,
        marker="s",
        label="Ganancia promedio"
    )

    ejes[0, 1].set_title(
        "Comparacion de ganancias"
    )

    ejes[0, 1].set_xlabel("Generacion")
    ejes[0, 1].set_ylabel("Ganancia ($)")
    ejes[0, 1].grid(True)
    ejes[0, 1].legend()

    # ======================================================
    # GRAFICA 3: CONSUMO DE INGREDIENTES
    # ======================================================

    posiciones = range(len(nombres_ingredientes))

    ejes[1, 0].bar(
        posiciones,
        disponibles,
        label="Existencia disponible",
        alpha=0.7
    )

    ejes[1, 0].bar(
        posiciones,
        utilizados,
        label="Cantidad utilizada",
        alpha=0.9
    )

    ejes[1, 0].set_title(
        "Consumo de ingredientes"
    )

    ejes[1, 0].set_ylabel("Cantidad")
    ejes[1, 0].set_xticks(list(posiciones))
    ejes[1, 0].set_xticklabels(
        nombres_ingredientes,
        rotation=45,
        ha="right"
    )

    ejes[1, 0].legend()

    # ======================================================
    # GRAFICA 4: PRODUCCION DE PRODUCTOS
    # ======================================================

    ejes[1, 1].bar(
        nombres_productos,
        cantidades_productos
    )

    ejes[1, 1].set_title(
        "Cantidades recomendadas de produccion"
    )

    ejes[1, 1].set_ylabel("Unidades")
    ejes[1, 1].tick_params(
        axis="x",
        rotation=45
    )

    # Ajustar distribucion

    figura.tight_layout(
        rect=[0, 0, 1, 0.95]
    )

    # ======================================================
    # MOSTRAR GRAFICAS EN TKINTER
    # ======================================================

    marco_grafica = tk.Frame(ventana)
    marco_grafica.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    lienzo = FigureCanvasTkAgg(
        figura,
        master=marco_grafica
    )

    lienzo.draw()

    lienzo.get_tk_widget().pack(
        fill="both",
        expand=True
    )

    # ======================================================
    # RESUMEN DE RESULTADOS
    # ======================================================

    mejor_ganancia = max(mejores)

    promedio_final = promedios[-1]

    total_produccion = sum(
        cantidades_productos
    )

    resumen = tk.Label(
        ventana,
        text=(
            f"Mejor ganancia: ${mejor_ganancia:,.2f}    |    "
            f"Promedio final: ${promedio_final:,.2f}    |    "
            f"Produccion total: {total_produccion} unidades"
        ),
        font=("Arial", 11, "bold"),
        bg="#F2F2F2"
    )

    resumen.pack(pady=10)

    # Boton cerrar

    tk.Button(
        ventana,
        text="CERRAR REPORTES",
        font=("Arial", 11, "bold"),
        command=lambda: cerrar_reportes(ventana, figura)
    ).pack(pady=10)


# ==========================================================
# 3. CERRAR VENTANA Y LIBERAR FIGURA
# ==========================================================

def cerrar_reportes(ventana, figura):

    plt.close(figura)
    ventana.destroy()


# ==========================================================
# 4. PRUEBA INDEPENDIENTE
# ==========================================================

if __name__ == "__main__":

    raiz = tk.Tk()
    raiz.withdraw()

    abrir_reportes(raiz)

    raiz.mainloop()
