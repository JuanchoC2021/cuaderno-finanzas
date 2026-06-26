"""
estadisticas.py
Agregaciones para el dashboard de gráficos (Fase 2).
Toda la lógica de cálculo vive acá; las rutas solo llaman y serializan.
"""
from datetime import date
from collections import OrderedDict

MESES_ES = [
    "Ene", "Feb", "Mar", "Abr", "May", "Jun",
    "Jul", "Ago", "Sep", "Oct", "Nov", "Dic",
]


def gastos_por_categoria(movimientos, mes_actual_only=False):
    """Suma de gastos agrupados por categoría. Devuelve lista ordenada desc."""
    hoy_str = date.today().strftime("%Y-%m")
    totales = {}
    for m in movimientos:
        if m["tipo"] != "gasto":
            continue
        if mes_actual_only and m["fecha"][:7] != hoy_str:
            continue
        totales[m["categoria"]] = totales.get(m["categoria"], 0) + m["monto"]

    items = sorted(totales.items(), key=lambda kv: kv[1], reverse=True)
    return {
        "labels": [k for k, _ in items],
        "valores": [round(v, 2) for _, v in items],
    }


def ingresos_vs_gastos_por_mes(movimientos, ultimos_n=6):
    """Series mensuales de ingresos y gastos, últimos N meses con datos o hasta hoy."""
    por_mes = OrderedDict()

    hoy = date.today()
    # Generar los últimos N meses en orden cronológico, aunque no tengan movimientos,
    # para que el eje X sea continuo y no salte.
    meses_clave = []
    y, mo = hoy.year, hoy.month
    for _ in range(ultimos_n):
        meses_clave.append(f"{y:04d}-{mo:02d}")
        mo -= 1
        if mo == 0:
            mo = 12
            y -= 1
    meses_clave.reverse()

    for clave in meses_clave:
        por_mes[clave] = {"ingreso": 0.0, "gasto": 0.0}

    for m in movimientos:
        clave = m["fecha"][:7]
        if clave in por_mes:
            por_mes[clave][m["tipo"]] += m["monto"]

    labels = []
    for clave in por_mes:
        anio, mes = clave.split("-")
        labels.append(f"{MESES_ES[int(mes) - 1]} {anio[2:]}")

    return {
        "labels": labels,
        "ingresos": [round(por_mes[c]["ingreso"], 2) for c in por_mes],
        "gastos": [round(por_mes[c]["gasto"], 2) for c in por_mes],
    }


def ingresos_vs_gastos_por_dia(movimientos, anio=None, mes=None):
    """Series diarias de ingresos y gastos para un mes puntual (default: mes actual).
    Genera todos los días del mes en orden, aunque no tengan movimientos,
    para que el eje X sea continuo."""
    hoy = date.today()
    anio = anio or hoy.year
    mes = mes or hoy.month

    if mes == 12:
        dias_en_mes = (date(anio + 1, 1, 1) - date(anio, mes, 1)).days
    else:
        dias_en_mes = (date(anio, mes + 1, 1) - date(anio, mes, 1)).days

    prefijo = f"{anio:04d}-{mes:02d}"
    por_dia = OrderedDict()
    for d in range(1, dias_en_mes + 1):
        por_dia[f"{prefijo}-{d:02d}"] = {"ingreso": 0.0, "gasto": 0.0}

    for m in movimientos:
        if m["fecha"][:7] != prefijo:
            continue
        if m["fecha"] in por_dia:
            por_dia[m["fecha"]][m["tipo"]] += m["monto"]

    labels = [clave.split("-")[2] for clave in por_dia]

    return {
        "labels": labels,
        "ingresos": [round(por_dia[c]["ingreso"], 2) for c in por_dia],
        "gastos": [round(por_dia[c]["gasto"], 2) for c in por_dia],
    }


def ahorro_acumulado(movimientos, ultimos_n=6):
    """Ahorro neto mes a mes y su acumulado, últimos N meses."""
    base = ingresos_vs_gastos_por_mes(movimientos, ultimos_n=ultimos_n)
    acumulado = []
    corrida = 0.0
    mensual = []
    for ing, gas in zip(base["ingresos"], base["gastos"]):
        neto = ing - gas
        corrida += neto
        mensual.append(round(neto, 2))
        acumulado.append(round(corrida, 2))

    return {
        "labels": base["labels"],
        "mensual": mensual,
        "acumulado": acumulado,
    }


def resumen_general(movimientos):
    total_ingresos = sum(m["monto"] for m in movimientos if m["tipo"] == "ingreso")
    total_gastos = sum(m["monto"] for m in movimientos if m["tipo"] == "gasto")
    return {
        "total_ingresos": round(total_ingresos, 2),
        "total_gastos": round(total_gastos, 2),
        "saldo": round(total_ingresos - total_gastos, 2),
        "cantidad_movimientos": len(movimientos),
    }
