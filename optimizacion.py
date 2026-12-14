
import random
import csv
import os
from database import conectar


# ==========================================================
# CAFE INTELIGENTE
# ALGORITMO GENETICO DE OPTIMIZACION
# ==========================================================

TAMANO_POBLACION = 10
NUM_GENERACIONES = 30
PROBABILIDAD_MUTACION = 0.10
NUM_ELITISMO = 2
MAX_PRODUCCION = 15


# CARPETA DONDE SE GUARDARAN LOS RESULTADOS

CARPETA_RESULTADOS = os.path.dirname(os.path.abspath(__file__))


# ==========================================================
# 1. CARGAR DATOS DE SQLITE
# ==========================================================

def cargar_datos():

    conexion = conectar()
    cursor = conexion.cursor()

    try:

        productos = cursor.execute("""
            SELECT id, nombre, precio, costo
            FROM productos
            WHERE activo = 1
        """).fetchall()

        ingredientes = cursor.execute("""
            SELECT id, nombre, existencia
            FROM ingredientes
        """).fetchall()

        recetas = cursor.execute("""
            SELECT producto_id, ingrediente_id, cantidad
            FROM recetas
        """).fetchall()

        return productos, ingredientes, recetas

    finally:
        conexion.close()


# ==========================================================
# 2. CREAR INDIVIDUO
# ==========================================================

def crear_individuo(numero_productos):

    return [
        random.randint(0, MAX_PRODUCCION)
        for _ in range(numero_productos)
    ]


# ==========================================================
# 3. CALCULAR CONSUMO DE INGREDIENTES
# ==========================================================

def calcular_consumo(individuo, productos, ingredientes, recetas):

    consumo = {
        ingrediente[0]: 0
        for ingrediente in ingredientes
    }

    for i, cantidad in enumerate(individuo):

        producto_id = productos[i][0]

        for receta in recetas:

            if receta[0] == producto_id:

                ingrediente_id = receta[1]
                cantidad_receta = receta[2]

                consumo[ingrediente_id] += (
                    cantidad * cantidad_receta
                )

    return consumo


# ==========================================================
# 4. REPARAR INDIVIDUO
# ==========================================================

def reparar_individuo(
    individuo,
    productos,
    ingredientes,
    recetas
):

    individuo = individuo[:]

    existencias = {
        ingrediente[0]: ingrediente[2]
        for ingrediente in ingredientes
    }

    while True:

        consumo = calcular_consumo(
            individuo,
            productos,
            ingredientes,
            recetas
        )

        excedidos = [
            ingrediente_id
            for ingrediente_id in consumo
            if consumo[ingrediente_id] > existencias[ingrediente_id]
        ]

        if not excedidos:
            break

        ingrediente_id = excedidos[0]

        candidatos = []

        for i, producto in enumerate(productos):

            if individuo[i] <= 0:
                continue

            producto_id = producto[0]

            for receta in recetas:

                if (
                    receta[0] == producto_id
                    and receta[1] == ingrediente_id
                    and receta[2] > 0
                ):

                    candidatos.append((i, receta[2]))

        if not candidatos:
            break

        posicion, consumo_unitario = max(
            candidatos,
            key=lambda elemento: elemento[1]
        )

        individuo[posicion] -= 1

    return individuo


# ==========================================================
# 5. EVALUAR INDIVIDUO
# ==========================================================

def evaluar_individuo(
    individuo,
    productos,
    ingredientes,
    recetas
):

    ganancia = 0

    consumo = calcular_consumo(
        individuo,
        productos,
        ingredientes,
        recetas
    )

    for i, cantidad in enumerate(individuo):

        precio = productos[i][2]
        costo = productos[i][3]

        ganancia += (precio - costo) * cantidad

    factible = True

    for ingrediente in ingredientes:

        ingrediente_id = ingrediente[0]
        existencia = ingrediente[2]

        if consumo[ingrediente_id] > existencia:

            factible = False
            break

    fitness = ganancia if factible else 0

    return fitness, ganancia, factible, consumo


# ==========================================================
# 6. CREAR POBLACION INICIAL
# ==========================================================

def crear_poblacion(
    numero_productos,
    productos,
    ingredientes,
    recetas
):

    poblacion = []

    for _ in range(TAMANO_POBLACION):

        individuo = crear_individuo(numero_productos)

        individuo = reparar_individuo(
            individuo,
            productos,
            ingredientes,
            recetas
        )

        poblacion.append(individuo)

    return poblacion


# ==========================================================
# 7. EVALUAR POBLACION
# ==========================================================

def evaluar_poblacion(
    poblacion,
    productos,
    ingredientes,
    recetas
):

    resultados = []

    for individuo in poblacion:

        fitness, ganancia, factible, consumo = evaluar_individuo(
            individuo,
            productos,
            ingredientes,
            recetas
        )

        resultados.append({
            "individuo": individuo,
            "fitness": fitness,
            "ganancia": ganancia,
            "factible": factible,
            "consumo": consumo
        })

    return resultados


# ==========================================================
# 8. SELECCION POR TORNEO
# ==========================================================

def seleccionar_padre(resultados, excluir=None):

    participantes = [
        resultado
        for resultado in resultados
        if resultado["factible"]
        and resultado["individuo"] != excluir
    ]

    if not participantes:

        participantes = [
            resultado
            for resultado in resultados
            if resultado["factible"]
        ]

    torneo = random.sample(
        participantes,
        min(2, len(participantes))
    )

    mejor = max(
        torneo,
        key=lambda resultado: resultado["fitness"]
    )

    return mejor["individuo"][:]


# ==========================================================
# 9. CRUCE GENETICO
# ==========================================================

def cruzar_padres(padre1, padre2):

    punto = random.randint(1, len(padre1) - 1)

    hijo1 = padre1[:punto] + padre2[punto:]
    hijo2 = padre2[:punto] + padre1[punto:]

    return hijo1, hijo2


# ==========================================================
# 10. MUTACION GENETICA
# ==========================================================

def mutar_individuo(individuo):

    individuo_mutado = individuo[:]

    for i in range(len(individuo_mutado)):

        if random.random() < PROBABILIDAD_MUTACION:

            individuo_mutado[i] = random.randint(
                0,
                MAX_PRODUCCION
            )

    return individuo_mutado


# ==========================================================
# 11. CREAR NUEVA GENERACION
# ==========================================================

def crear_nueva_generacion(
    resultados,
    productos,
    ingredientes,
    recetas
):

    ordenados = sorted(
        resultados,
        key=lambda resultado: resultado["fitness"],
        reverse=True
    )

    nueva_poblacion = []

    for resultado in ordenados[:NUM_ELITISMO]:

        nueva_poblacion.append(
            resultado["individuo"][:]
        )

    while len(nueva_poblacion) < TAMANO_POBLACION:

        padre1 = seleccionar_padre(resultados)

        padre2 = seleccionar_padre(
            resultados,
            excluir=padre1
        )

        hijo1, hijo2 = cruzar_padres(
            padre1,
            padre2
        )

        for hijo in [hijo1, hijo2]:

            if len(nueva_poblacion) >= TAMANO_POBLACION:
                break

            hijo = mutar_individuo(hijo)

            hijo = reparar_individuo(
                hijo,
                productos,
                ingredientes,
                recetas
            )

            nueva_poblacion.append(hijo)

    return nueva_poblacion


# ==========================================================
# 12. EXPORTAR HISTORIAL DE GENERACIONES
# ==========================================================

def exportar_historial(historial):

    ruta = os.path.join(
        CARPETA_RESULTADOS,
        "historial_optimizacion.csv"
    )

    with open(
        ruta,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as archivo:

        campos = [
            "generacion",
            "mejor_ganancia",
            "promedio",
            "factibles"
        ]

        escritor = csv.DictWriter(
            archivo,
            fieldnames=campos
        )

        escritor.writeheader()
        escritor.writerows(historial)

    print("\nHistorial guardado en:", ruta)


# ==========================================================
# 13. EXPORTAR RESULTADO DE PRODUCCION
# ==========================================================

def exportar_resultado(mejor, productos):

    ruta = os.path.join(
        CARPETA_RESULTADOS,
        "resultado_optimizacion.csv"
    )

    with open(
        ruta,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as archivo:

        campos = [
            "producto",
            "cantidad",
            "precio",
            "costo",
            "ganancia_unitaria",
            "ganancia_total"
        ]

        escritor = csv.DictWriter(
            archivo,
            fieldnames=campos
        )

        escritor.writeheader()

        for i, cantidad in enumerate(mejor["individuo"]):

            producto = productos[i]

            precio = producto[2]
            costo = producto[3]
            ganancia_unitaria = precio - costo

            escritor.writerow({
                "producto": producto[1],
                "cantidad": cantidad,
                "precio": precio,
                "costo": costo,
                "ganancia_unitaria": ganancia_unitaria,
                "ganancia_total": ganancia_unitaria * cantidad
            })

    print("Resultado de produccion guardado en:", ruta)


# ==========================================================
# 14. EXPORTAR CONSUMO DE INGREDIENTES
# ==========================================================

def exportar_consumo(mejor, ingredientes):

    ruta = os.path.join(
        CARPETA_RESULTADOS,
        "consumo_ingredientes.csv"
    )

    with open(
        ruta,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as archivo:

        campos = [
            "ingrediente",
            "utilizado",
            "disponible",
            "restante",
            "porcentaje_utilizado"
        ]

        escritor = csv.DictWriter(
            archivo,
            fieldnames=campos
        )

        escritor.writeheader()

        existencias = {
            ingrediente[0]: ingrediente[2]
            for ingrediente in ingredientes
        }

        for ingrediente in ingredientes:

            ingrediente_id = ingrediente[0]
            utilizado = mejor["consumo"][ingrediente_id]
            disponible = existencias[ingrediente_id]

            restante = disponible - utilizado

            if disponible > 0:
                porcentaje = (utilizado / disponible) * 100
            else:
                porcentaje = 0

            escritor.writerow({
                "ingrediente": ingrediente[1],
                "utilizado": utilizado,
                "disponible": disponible,
                "restante": restante,
                "porcentaje_utilizado": round(porcentaje, 2)
            })

    print("Consumo de ingredientes guardado en:", ruta)


# ==========================================================
# 15. MOSTRAR MEJOR SOLUCION
# ==========================================================

def mostrar_mejor_solucion(
    mejor,
    productos,
    ingredientes
):

    print("\n===================================")
    print(" MEJOR PLAN DE PRODUCCION")
    print("===================================")

    print("\nPRODUCTOS:")

    for i, cantidad in enumerate(mejor["individuo"]):

        print(
            productos[i][1],
            ":",
            cantidad,
            "unidades"
        )

    print(
        "\nGANANCIA ESTIMADA: $",
        round(mejor["ganancia"], 2)
    )

    print("\nCONSUMO DE INGREDIENTES:")

    existencias = {
        ingrediente[0]: ingrediente[2]
        for ingrediente in ingredientes
    }

    for ingrediente in ingredientes:

        ingrediente_id = ingrediente[0]

        utilizado = mejor["consumo"][ingrediente_id]
        disponible = existencias[ingrediente_id]

        print(
            ingrediente[1],
            ":",
            utilizado,
            "/",
            disponible
        )


# ==========================================================
# 16. ALGORITMO EVOLUTIVO COMPLETO
# ==========================================================

def ejecutar_algoritmo():

    productos, ingredientes, recetas = cargar_datos()

    print("===================================")
    print(" CAFE INTELIGENTE")
    print(" OPTIMIZACION GENETICA")
    print("===================================")

    print("Productos encontrados:", len(productos))
    print("Ingredientes encontrados:", len(ingredientes))
    print("Recetas encontradas:", len(recetas))

    if len(productos) < 2:
        print("Error: se necesitan al menos dos productos.")
        return

    poblacion = crear_poblacion(
        len(productos),
        productos,
        ingredientes,
        recetas
    )

    mejor_global = None
    historial = []

    for generacion in range(1, NUM_GENERACIONES + 1):

        resultados = evaluar_poblacion(
            poblacion,
            productos,
            ingredientes,
            recetas
        )

        factibles = [
            resultado
            for resultado in resultados
            if resultado["factible"]
        ]

        if not factibles:
            print("No se encontraron soluciones factibles.")
            return

        mejor_generacion = max(
            factibles,
            key=lambda resultado: resultado["fitness"]
        )

        promedio = sum(
            resultado["ganancia"]
            for resultado in factibles
        ) / len(factibles)

        if (
            mejor_global is None
            or mejor_generacion["fitness"] > mejor_global["fitness"]
        ):

            mejor_global = {
                "individuo": mejor_generacion["individuo"][:],
                "fitness": mejor_generacion["fitness"],
                "ganancia": mejor_generacion["ganancia"],
                "factible": True,
                "consumo": mejor_generacion["consumo"].copy()
            }

        historial.append({
            "generacion": generacion,
            "mejor_ganancia": round(
                mejor_generacion["ganancia"], 2
            ),
            "promedio": round(promedio, 2),
            "factibles": len(factibles)
        })

        print("\n===================================")
        print(" GENERACION:", generacion)
        print("===================================")

        print(
            "Mejor ganancia: $",
            round(mejor_generacion["ganancia"], 2)
        )

        print(
            "Promedio de ganancia: $",
            round(promedio, 2)
        )

        print(
            "Individuos factibles:",
            len(factibles),
            "/",
            TAMANO_POBLACION
        )

        print(
            "Mejor individuo:",
            mejor_generacion["individuo"]
        )

        if generacion < NUM_GENERACIONES:

            poblacion = crear_nueva_generacion(
                resultados,
                productos,
                ingredientes,
                recetas
            )

    # MOSTRAR RESULTADO FINAL

    mostrar_mejor_solucion(
        mejor_global,
        productos,
        ingredientes
    )

    # EXPORTAR LOS TRES ARCHIVOS CSV

    exportar_historial(historial)

    exportar_resultado(
        mejor_global,
        productos
    )

    exportar_consumo(
        mejor_global,
        ingredientes
    )

    print("\n===================================")
    print(" RESUMEN DEL ALGORITMO")
    print("===================================")

    print("Generaciones ejecutadas:", NUM_GENERACIONES)
    print("Tamano de poblacion:", TAMANO_POBLACION)
    print("Probabilidad de mutacion:", PROBABILIDAD_MUTACION)
    print("Elitismo:", NUM_ELITISMO)

    print(
        "Mejor ganancia encontrada: $",
        round(mejor_global["ganancia"], 2)
    )

    print("\nARCHIVOS CSV GENERADOS CORRECTAMENTE")
    print("\nPROCESO EVOLUTIVO COMPLETADO")


# ==========================================================
# 17. EJECUCION PRINCIPAL
# ==========================================================

if __name__ == "__main__":

    ejecutar_algoritmo()


