# Cuaderno — Dashboard financiero personal (Fase 1)

MVP de finanzas personales: registrar ingresos y gastos, ver saldo actual,
resumen del mes e historial completo. Flask + SQLite, sin dependencias raras.

## Cómo correrlo

```bash
cd finanzas
pip install -r requirements.txt
python3 app.py
```

Abrí `http://127.0.0.1:5000` en el navegador. La base de datos `finanzas.db`
se crea sola la primera vez que corrés `app.py` (queda en la misma carpeta).

## Qué incluye esta fase

- Registrar ingresos y gastos, con categorías predefinidas (distintas según
  el tipo de movimiento: Sueldo/Freelance/Inversiones para ingresos;
  Comida/Transporte/Servicios/Ocio/Salud para gastos).
- Saldo disponible (ingresos totales − gastos totales), calculado siempre
  en el servidor, nunca en el cliente.
- Resumen del mes en curso: ingresos, gastos y ahorro de junio (o el mes
  que corresponda según la fecha de cada movimiento).
- Historial completo, editable y eliminable, con confirmación antes de borrar.
- Validaciones del lado del servidor: tipo válido, categoría no vacía,
  monto numérico y mayor a cero. Si falla algo, te avisa con un mensaje
  arriba de todo y no inserta nada raro en la base.

## Fase 2 — Estadísticas

Pestaña nueva (**Inicio / Estadísticas** arriba de todo) con tres gráficos,
todos con Chart.js:

- **Gastos por categoría** (donut) — solo el mes en curso, con leyenda y
  porcentaje de cada categoría sobre el total.
- **Ingresos vs. gastos** (barras agrupadas) — con un selector **Por mes /
  Por día**. Por mes muestra los últimos 6 meses corridos (aunque algún mes
  no tenga movimientos, igual aparece en el eje para que no haya saltos).
  Por día muestra el mes en curso, día por día.
- **Evolución del ahorro acumulado** (línea con área) — ingresos menos
  gastos, acumulado mes a mes.

Toda la agregación vive en `estadisticas.py`, separada de las rutas. El
endpoint `/api/estadisticas` devuelve todo en JSON (acepta
`?granularidad=mes` o `?granularidad=dia` para el gráfico de barras) y
`estadisticas.html` solo consume eso y dibuja. Si no hay datos todavía para
algún gráfico, se muestra un estado vacío en vez de un gráfico roto.

## Estructura

```
finanzas/
├── app.py              rutas y lógica de negocio
├── database.py         conexión a SQLite, categorías, creación de tabla
├── estadisticas.py      agregaciones para los gráficos (Fase 2)
├── finanzas.db         se genera solo al arrancar (SQLite)
├── requirements.txt
└── templates/
    ├── index.html       dashboard principal (registrar + historial)
    └── estadisticas.html  gráficos (Fase 2)
```

La tabla `movimientos` tiene: `id`, `fecha`, `tipo` (ingreso/gasto),
`categoria`, `descripcion`, `monto`, `creado_en`. No hizo falta agregar
columnas para los gráficos — todo se calcula agrupando esto mismo.

## Datos de ejemplo

Te dejé varios movimientos cargados (sueldo, freelance, gastos en distintas
categorías, mayo y junio) para que los gráficos no se vean vacíos la primera
vez que abrís la pestaña de Estadísticas. Los borrás cuando quieras desde
la tabla del Inicio.

## Siguiente paso (Fase 3, cuando quieras)

Metas financieras: definir un objetivo (monto + nombre), ver progreso actual
y cuánto falta. Encaja bien como una pestaña más al lado de Estadísticas.
# cuaderno-finanzas
# cuaderno-finanzas
# cuaderno-finanzas
# cuaderno-finanzas
# cuaderno-finanzas
