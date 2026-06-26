"""
app.py
Dashboard financiero personal
Registrar ingresos/gastos, ver saldo e historial, estadísticas y metas.
"""
import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import date
from database import get_connection, init_db, CATEGORIAS_INGRESO, CATEGORIAS_GASTO
from estadisticas import (
    gastos_por_categoria,
    ingresos_vs_gastos_por_mes,
    ingresos_vs_gastos_por_dia,
    ahorro_acumulado,
    resumen_general,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-cambiar-en-produccion")

init_db()


def formatear_monto(valor):
    """Formatea un número como moneda estilo argentino: $1.000.000 / -$50.000"""
    signo = "-" if valor < 0 else ""
    return f"{signo}${abs(valor):,.0f}".replace(",", ".")


app.jinja_env.filters["moneda"] = formatear_monto


@app.route("/")
def index():
    conn = get_connection()
    movimientos = conn.execute(
        "SELECT * FROM movimientos ORDER BY fecha DESC, id DESC"
    ).fetchall()
    conn.close()

    total_ingresos = sum(m["monto"] for m in movimientos if m["tipo"] == "ingreso")
    total_gastos = sum(m["monto"] for m in movimientos if m["tipo"] == "gasto")
    saldo = total_ingresos - total_gastos

    hoy = date.today()
    movimientos_mes = [
        m for m in movimientos
        if m["fecha"][:7] == hoy.strftime("%Y-%m")
    ]
    ingresos_mes = sum(m["monto"] for m in movimientos_mes if m["tipo"] == "ingreso")
    gastos_mes = sum(m["monto"] for m in movimientos_mes if m["tipo"] == "gasto")

    return render_template(
        "index.html",
        movimientos=movimientos,
        saldo=saldo,
        total_ingresos=total_ingresos,
        total_gastos=total_gastos,
        ingresos_mes=ingresos_mes,
        gastos_mes=gastos_mes,
        ahorro_mes=ingresos_mes - gastos_mes,
        categorias_ingreso=CATEGORIAS_INGRESO,
        categorias_gasto=CATEGORIAS_GASTO,
        hoy=hoy.isoformat(),
    )


@app.route("/movimiento/nuevo", methods=["POST"])
def nuevo_movimiento():
    tipo = request.form.get("tipo")
    categoria = request.form.get("categoria", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    fecha = request.form.get("fecha") or date.today().isoformat()
    monto_raw = request.form.get("monto", "").strip()

    errores = []
    if tipo not in ("ingreso", "gasto"):
        errores.append("Tipo de movimiento inválido.")
    if not categoria:
        errores.append("Falta la categoría.")
    try:
        monto = float(monto_raw)
        if monto <= 0:
            errores.append("El monto tiene que ser mayor a cero.")
    except ValueError:
        errores.append("El monto no es un número válido.")
        monto = None

    if errores:
        for e in errores:
            flash(e, "error")
        return redirect(url_for("index"))

    conn = get_connection()
    conn.execute(
        "INSERT INTO movimientos (fecha, tipo, categoria, descripcion, monto) VALUES (?, ?, ?, ?, ?)",
        (fecha, tipo, categoria, descripcion, monto),
    )
    conn.commit()
    conn.close()

    flash(f"{'Ingreso' if tipo == 'ingreso' else 'Gasto'} registrado correctamente.", "success")
    return redirect(url_for("index"))


@app.route("/movimiento/<int:mov_id>/editar", methods=["POST"])
def editar_movimiento(mov_id):
    tipo = request.form.get("tipo")
    categoria = request.form.get("categoria", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    fecha = request.form.get("fecha")
    monto_raw = request.form.get("monto", "").strip()

    try:
        monto = float(monto_raw)
        if monto <= 0:
            raise ValueError
    except ValueError:
        flash("El monto no es válido.", "error")
        return redirect(url_for("index"))

    conn = get_connection()
    conn.execute(
        """UPDATE movimientos
           SET tipo = ?, categoria = ?, descripcion = ?, fecha = ?, monto = ?
           WHERE id = ?""",
        (tipo, categoria, descripcion, fecha, monto, mov_id),
    )
    conn.commit()
    conn.close()

    flash("Movimiento actualizado.", "success")
    return redirect(url_for("index"))


@app.route("/movimiento/<int:mov_id>/eliminar", methods=["POST"])
def eliminar_movimiento(mov_id):
    conn = get_connection()
    conn.execute("DELETE FROM movimientos WHERE id = ?", (mov_id,))
    conn.commit()
    conn.close()
    flash("Movimiento eliminado.", "success")
    return redirect(url_for("index"))


@app.route("/api/movimiento/<int:mov_id>")
def api_get_movimiento(mov_id):
    """Devuelve un movimiento en JSON, usado para precargar el modal de edición."""
    conn = get_connection()
    mov = conn.execute("SELECT * FROM movimientos WHERE id = ?", (mov_id,)).fetchone()
    conn.close()
    if not mov:
        return jsonify({"error": "no encontrado"}), 404
    return jsonify(dict(mov))


@app.route("/estadisticas")
def estadisticas():
    return render_template("estadisticas.html", hoy=date.today().isoformat())


@app.route("/metas")
def metas():
    conn = get_connection()
    metas_list = conn.execute(
        "SELECT * FROM metas ORDER BY completada ASC, id DESC"
    ).fetchall()
    conn.close()
    return render_template("metas.html", metas=metas_list, hoy=date.today().isoformat())


@app.route("/meta/nueva", methods=["POST"])
def nueva_meta():
    nombre = request.form.get("nombre", "").strip()
    objetivo_raw = request.form.get("objetivo", "").strip()
    actual_raw = request.form.get("actual", "0").strip() or "0"
    emoji = request.form.get("emoji", "🎯").strip() or "🎯"

    errores = []
    if not nombre:
        errores.append("El nombre de la meta no puede estar vacío.")
    try:
        objetivo = float(objetivo_raw)
        if objetivo <= 0:
            errores.append("El objetivo tiene que ser mayor a cero.")
    except ValueError:
        errores.append("El objetivo no es un número válido.")
        objetivo = None
    try:
        actual = float(actual_raw)
        if actual < 0:
            errores.append("El monto actual no puede ser negativo.")
    except ValueError:
        errores.append("El monto actual no es un número válido.")
        actual = 0

    if errores:
        for e in errores:
            flash(e, "error")
        return redirect(url_for("metas"))

    completada = 1 if objetivo and actual >= objetivo else 0
    conn = get_connection()
    conn.execute(
        "INSERT INTO metas (nombre, objetivo, actual, emoji, completada) VALUES (?, ?, ?, ?, ?)",
        (nombre, objetivo, actual, emoji, completada),
    )
    conn.commit()
    conn.close()
    flash("Meta creada correctamente.", "success")
    return redirect(url_for("metas"))


@app.route("/meta/<int:meta_id>/aportar", methods=["POST"])
def aportar_meta(meta_id):
    aporte_raw = request.form.get("aporte", "").strip()
    try:
        aporte = float(aporte_raw)
        if aporte <= 0:
            raise ValueError
    except ValueError:
        flash("El aporte tiene que ser un número mayor a cero.", "error")
        return redirect(url_for("metas"))

    conn = get_connection()
    meta = conn.execute("SELECT * FROM metas WHERE id = ?", (meta_id,)).fetchone()
    if not meta:
        conn.close()
        flash("Meta no encontrada.", "error")
        return redirect(url_for("metas"))

    nuevo_actual = meta["actual"] + aporte
    completada = 1 if nuevo_actual >= meta["objetivo"] else 0
    conn.execute(
        "UPDATE metas SET actual = ?, completada = ? WHERE id = ?",
        (nuevo_actual, completada, meta_id),
    )
    conn.commit()
    conn.close()

    if completada and not meta["completada"]:
        flash(f"🎉 ¡Alcanzaste la meta \"{meta['nombre']}\"!", "success")
    else:
        flash("Aporte registrado.", "success")
    return redirect(url_for("metas"))


@app.route("/meta/<int:meta_id>/editar", methods=["POST"])
def editar_meta(meta_id):
    nombre = request.form.get("nombre", "").strip()
    objetivo_raw = request.form.get("objetivo", "").strip()
    actual_raw = request.form.get("actual", "0").strip() or "0"
    emoji = request.form.get("emoji", "🎯").strip() or "🎯"

    try:
        objetivo = float(objetivo_raw)
        actual = float(actual_raw)
        if objetivo <= 0 or actual < 0:
            raise ValueError
    except ValueError:
        flash("Valores inválidos.", "error")
        return redirect(url_for("metas"))

    completada = 1 if actual >= objetivo else 0
    conn = get_connection()
    conn.execute(
        "UPDATE metas SET nombre = ?, objetivo = ?, actual = ?, emoji = ?, completada = ? WHERE id = ?",
        (nombre, objetivo, actual, emoji, completada, meta_id),
    )
    conn.commit()
    conn.close()
    flash("Meta actualizada.", "success")
    return redirect(url_for("metas"))


@app.route("/meta/<int:meta_id>/eliminar", methods=["POST"])
def eliminar_meta(meta_id):
    conn = get_connection()
    conn.execute("DELETE FROM metas WHERE id = ?", (meta_id,))
    conn.commit()
    conn.close()
    flash("Meta eliminada.", "success")
    return redirect(url_for("metas"))


@app.route("/api/meta/<int:meta_id>")
def api_get_meta(meta_id):
    conn = get_connection()
    meta = conn.execute("SELECT * FROM metas WHERE id = ?", (meta_id,)).fetchone()
    conn.close()
    if not meta:
        return jsonify({"error": "no encontrada"}), 404
    return jsonify(dict(meta))


@app.route("/api/estadisticas")
def api_estadisticas():
    conn = get_connection()
    movimientos = conn.execute("SELECT * FROM movimientos").fetchall()
    conn.close()

    granularidad = request.args.get("granularidad", "mes")
    if granularidad == "dia":
        evolucion = ingresos_vs_gastos_por_dia(movimientos)
    else:
        evolucion = ingresos_vs_gastos_por_mes(movimientos, ultimos_n=6)

    return jsonify({
        "resumen": resumen_general(movimientos),
        "por_categoria": gastos_por_categoria(movimientos, mes_actual_only=True),
        "evolucion": evolucion,
        "granularidad": granularidad,
        "ahorro": ahorro_acumulado(movimientos, ultimos_n=6),
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
