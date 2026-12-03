"""EcoLeopold - Matriz de Leopold digital + EcoNormas (Streamlit).

Ejecutar:  streamlit run streamlit_app.py
"""
import html as _html
import json
from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="EcoLeopold", page_icon="🌿", layout="wide")

# ------------------------------------------------------------------ DATOS
FACT = [
    ("aire", "Aire"), ("agua", "Agua"), ("suelo", "Suelo"), ("ruido", "Ruido"), ("flora", "Flora"),
    ("fauna", "Fauna"), ("paisaje", "Paisaje"), ("salud", "Salud y seguridad"),
    ("empleo", "Empleo"), ("economia", "Economía local"),
]
FID = [f[0] for f in FACT]
FNAME = dict(FACT)

ACC = {
    "desmonte": ("Desmonte y limpieza", [-6, -4, -7, -5, -9, -8, -7, -3, 3, 0]),
    "excavacion": ("Excavación", [-8, -6, -9, -7, -6, -6, -6, -5, 3, 1]),
    "transporte": ("Transporte", [-6, -2, -3, -7, -3, -5, -2, -4, 4, 4]),
    "construccion": ("Construcción", [-5, -4, -5, -6, -3, -4, -5, -3, 8, 7]),
    "operacion": ("Operación", [-3, -3, -2, -3, 0, -2, -2, 0, 7, 8]),
    "abandono": ("Abandono y cierre", [2, 1, 3, -2, 4, 3, 3, 1, -6, -4]),
    "asfaltado": ("Pavimentación", [-6, -2, -3, -4, -1, -2, -2, -4, 3, 3]),
    "disposicion": ("Disposición de residuos", [-7, -7, -6, -3, -2, -4, -6, -7, 3, 2]),
    "lixiviados": ("Manejo de lixiviados", [-4, -9, -7, 0, -2, -4, -3, -7, 1, 0]),
    "voladura": ("Voladura", [-8, -4, -7, -9, -5, -7, -6, -6, 1, 1]),
    "procesamiento": ("Procesamiento de mineral", [-8, -9, -6, -6, -3, -4, -5, -7, 5, 8]),
    "efluentes": ("Descarga de efluentes", [-2, -6, -3, 0, -2, -5, -1, -3, 1, 0]),
    "lodos": ("Manejo de lodos", [-5, -5, -5, -1, 0, -1, -2, -5, 2, 0]),
    "cimentacion": ("Cimentación y estructura", [-4, -3, -6, -6, -2, -2, -4, -2, 6, 5]),
    "resobra": ("Residuos de obra", [-4, -3, -5, -2, -1, -1, -4, -3, 1, 0]),
}
BASE = ["desmonte", "excavacion", "transporte", "construccion", "operacion", "abandono"]
PROJ = {
    "Carretera": dict(x=["asfaltado"], op=[-4, -2, -3, -6, -3, -6, -3, -2, 6, 8], imp=[6, 6, 8, 6, 8, 8, 7, 6, 7, 8]),
    "Relleno sanitario": dict(x=["disposicion", "lixiviados"], op=[-8, -9, -7, -3, -3, -5, -6, -8, 5, 3], imp=[8, 10, 9, 4, 5, 6, 8, 10, 6, 6]),
    "Mina": dict(x=["voladura", "procesamiento"], op=[-9, -9, -8, -8, -5, -6, -7, -7, 8, 9], imp=[8, 10, 9, 6, 8, 8, 8, 8, 8, 9]),
    "Planta de tratamiento": dict(x=["efluentes", "lodos"], op=[-2, 7, -1, -3, 0, 0, -1, 6, 5, 4], imp=[5, 10, 6, 4, 5, 6, 4, 9, 6, 6]),
    "Edificio": dict(x=["cimentacion", "resobra"], op=[-3, -3, -1, -4, 0, 0, -1, 0, 5, 6], imp=[5, 5, 6, 7, 5, 4, 7, 5, 7, 8]),
}

MITF = {
    "aire": ["Regar las vías de acceso y los frentes de trabajo 2 veces al día", "Cubrir con malla o lona la carga de los volquetes y los acopios", "Dar EPP respiratorio (mascarilla) y lentes al personal", "Limitar la velocidad a 30 km/h dentro de la obra", "Mantener la maquinaria y monitorear PM10 y PM2.5"],
    "agua": ["Construir pozas de sedimentación y trampas de grasa antes de cualquier descarga", "Prohibir lavar maquinaria o cambiar aceite cerca de cuerpos de agua", "Almacenar combustibles sobre piso impermeable y con bermas de contención", "Monitorear la calidad del agua cada trimestre frente al ECA Agua", "Tener kits antiderrame y un plan de contingencia"],
    "suelo": ["Retirar y guardar la capa orgánica para usarla en la restauración", "Controlar la erosión con cunetas, taludes estables y revegetación temprana", "Segregar residuos sólidos y peligrosos y entregarlos a una EO-RS autorizada", "Usar depósitos de material excedente autorizados y estabilizados"],
    "ruido": ["Hacer los trabajos ruidosos solo de día (7:00 a 18:00)", "Mantener la maquinaria con silenciadores en buen estado", "Instalar barreras acústicas cerca de viviendas, colegios o postas", "Monitorear el ruido ambiental frente al ECA Ruido", "Entregar protectores auditivos al personal"],
    "flora": ["Delimitar y señalizar el área mínima de intervención", "Rescatar y reubicar las especies de flora de valor", "Aplicar un plan de revegetación con especies nativas", "Prohibir la quema y la tala fuera del área autorizada"],
    "fauna": ["Rescatar y ahuyentar fauna antes de desbrozar", "Poner señales y reductores de velocidad en zonas de paso de fauna", "Prohibir la caza, captura y tenencia de fauna al personal", "Usar iluminación dirigida para no perturbar de noche"],
    "paisaje": ["Integrar las obras al entorno con colores, alturas y taludes suaves", "Sembrar cortinas verdes en el perímetro", "Mantener el orden y la limpieza de los frentes de trabajo", "Restaurar el paisaje al cerrar"],
    "salud": ["Aplicar un plan de seguridad y salud en el trabajo con capacitaciones", "Exigir EPP completo (casco, chaleco, botas, guantes)", "Tener botiquín, brigada de emergencia y evacuación médica", "Señalizar y controlar el acceso de terceros a la obra", "Vigilar la salud de trabajadores y vecinos"],
    "empleo": ["Hacer un plan de reconversión laboral y capacitación antes del cierre", "Priorizar la contratación de mano de obra local", "Acordar con la comunidad alternativas de ingreso"],
    "economia": ["Comprar bienes y servicios a proveedores locales", "Mantener un plan de relaciones comunitarias y fondo de desarrollo local", "Planear una transición económica antes del cierre"],
}
MITA = {
    ("excavacion", "aire"): ["Humedecer el material antes de excavar y de cargarlo", "Instalar mallas cortavientos en el perímetro"],
    ("desmonte", "aire"): ["Desbrozar por tramos para exponer menos suelo"],
    ("transporte", "aire"): ["Elegir rutas alejadas de viviendas y lavar llantas a la salida de obra"],
    ("voladura", "aire"): ["Usar mallas y riego previo a cada voladura"],
    ("operacion", "aire"): ["Instalar filtros y control de emisiones en chimeneas"],
    ("excavacion", "agua"): ["Abrir zanjas de coronación para desviar el agua de lluvia"],
    ("operacion", "agua"): ["Tratar los efluentes antes de verter y cumplir los LMP", "Revisar cada mes la impermeabilización del sistema"],
    ("lixiviados", "agua"): ["Recircular y tratar el lixiviado, sin verter al suelo ni a quebradas"],
    ("disposicion", "agua"): ["Compactar y cubrir diariamente las celdas para reducir infiltración"],
    ("procesamiento", "agua"): ["Reutilizar agua de proceso en circuito cerrado"],
    ("desmonte", "flora"): ["Aplicar un plan de rescate de flora antes del desbroce"],
    ("desmonte", "fauna"): ["Hacer un barrido de fauna con especialista antes de entrar con maquinaria"],
    ("transporte", "ruido"): ["Evitar transporte de noche y limitar el uso de bocinas"],
    ("voladura", "ruido"): ["Programar voladuras en horarios fijos y avisar a la población"],
    ("abandono", "empleo"): ["Dar prioridad de recolocación al personal local"],
    ("excavacion", "suelo"): ["Guardar el topsoil por separado y reutilizarlo al cerrar"],
}
POTE = {
    "empleo": ["Contratar y capacitar mano de obra local", "Cumplir pagos justos y la normativa laboral"],
    "economia": ["Priorizar proveedores y comercios del entorno", "Firmar alianzas con emprendedores locales"],
}

ECA_AIRE = [
    ("pm10", "PM10 (24 h)", "µg/m³", "max", 100, 130.0), ("pm25", "PM2.5 (24 h)", "µg/m³", "max", 50, None),
    ("so2", "Dióxido de azufre SO₂ (24 h)", "µg/m³", "max", 250, 80.0), ("no2", "Dióxido de nitrógeno NO₂ (1 h)", "µg/m³", "max", 200, None),
    ("co", "Monóxido de carbono CO (8 h)", "µg/m³", "max", 10000, None), ("o3", "Ozono O₃ (8 h)", "µg/m³", "max", 100, None),
]
ECA_AGUA = {
    "Cat. 1 A2 · Agua que se potabiliza con tratamiento convencional": [
        ("ph", "pH", "", "range", (5.5, 9.0), 7.1), ("od", "Oxígeno disuelto", "mg/L", "min", 5, 6.0), ("dbo", "DBO5", "mg/L", "max", 5, None),
        ("pb", "Plomo", "mg/L", "max", 0.05, 0.08), ("cd", "Cadmio", "mg/L", "max", 0.005, None), ("as", "Arsénico", "mg/L", "max", 0.01, None), ("hg", "Mercurio", "mg/L", "max", 0.002, None)],
    "Cat. 3 D1 · Riego de vegetales": [
        ("ph", "pH", "", "range", (6.5, 8.5), None), ("od", "Oxígeno disuelto", "mg/L", "min", 4, None), ("dbo", "DBO5", "mg/L", "max", 15, None),
        ("pb", "Plomo", "mg/L", "max", 0.05, None), ("cd", "Cadmio", "mg/L", "max", 0.01, None), ("as", "Arsénico", "mg/L", "max", 0.1, None), ("hg", "Mercurio", "mg/L", "max", 0.001, None)],
    "Cat. 4 E2 · Ríos de costa y sierra": [
        ("ph", "pH", "", "range", (6.5, 9.0), None), ("od", "Oxígeno disuelto", "mg/L", "min", 5, None),
        ("pb", "Plomo", "mg/L", "max", 0.0025, None), ("cd", "Cadmio", "mg/L", "max", 0.00025, None), ("as", "Arsénico", "mg/L", "max", 0.15, None), ("hg", "Mercurio", "mg/L", "max", 0.0001, None)],
}
ECA_RUIDO = {
    "Zona de protección especial": (50, 40), "Zona residencial": (60, 50),
    "Zona comercial": (70, 60), "Zona industrial": (80, 70),
}

# ------------------------------------------------------------------ COLOR Y CALCULO
NEG = [(0, (253, 243, 176)), (.3, (249, 199, 79)), (.58, (243, 114, 44)), (1, (176, 18, 27))]
POS = [(0, (214, 240, 205)), (.5, (116, 196, 118)), (1, (27, 122, 58))]


def _lerp(stops, t):
    for i in range(1, len(stops)):
        if t <= stops[i][0]:
            t0, c0 = stops[i - 1]
            t1, c1 = stops[i]
            k = (t - t0) / (t1 - t0)
            return tuple(round(a + (b - a) * k) for a, b in zip(c0, c1))
    return stops[-1][1]


def color_for(p):
    """Devuelve (fondo, texto) en hex para un valor entre -100 y +100."""
    if not p:
        return "#e5eee9", "#4f6b66"
    r, g, b = _lerp(NEG if p < 0 else POS, min(1.0, abs(p) / 90))
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    return f"#{r:02x}{g:02x}{b:02x}", ("#1a2a27" if lum > 0.56 else "#ffffff")


def cat_of(p):
    return ("Crítico" if p <= -50 else "Severo" if p <= -25 else "Moderado" if p <= -10
            else "Leve" if p < 0 else "Sin efecto" if p == 0 else "Positivo")


CAT_COLORS = {"Crítico": "#9e1220", "Severo": "#e4572e", "Moderado": "#f2b134",
              "Leve": "#f5df8a", "Sin efecto": "#9bb0aa", "Positivo": "#3f9d5c"}


def sg(n):
    n = round(n)
    return ("+" if n > 0 else "−" if n < 0 else "") + str(abs(n))


def sg1(n):
    n = round(n, 1)
    return ("+" if n > 0 else "−" if n < 0 else "") + f"{abs(n):.1f}"


def esc(s):
    return _html.escape(str(s))


def default_cells(proj):
    pr = PROJ[proj]
    cells = {}
    for a in BASE + pr["x"]:
        v = pr["op"] if a == "operacion" else ACC[a][1]
        for i, f in enumerate(FID):
            cells[f"{a}|{f}"] = [v[i], pr["imp"][i]]
    return cells


def aname(a):
    if a in ACC:
        return ACC[a][0]
    return st.session_state.custom.get(a, a)


def veredicto(idx, crit):
    if idx >= 0:
        k = "viable"
    elif idx >= -15:
        k = "mit"
    elif idx >= -30:
        k = "cond"
    else:
        k = "no"
    if k == "viable" and crit > 0:
        k = "mit"
    t = {
        "viable": ("VIABLE", "El balance del proyecto es positivo. Mantén el monitoreo y potencia los beneficios.", "#c9f2d6"),
        "mit": ("VIABLE CON MEDIDAS DE MITIGACIÓN", "El proyecto puede ejecutarse si se aplican las medidas de mitigación y un plan de monitoreo.", "#fff0b8"),
        "cond": ("VIABLE CONDICIONADO", "Hay impactos severos. Solo es viable con mitigación estricta, monitoreo continuo y rediseño de las acciones más dañinas.", "#ffd3a8"),
        "no": ("NO VIABLE EN SU DISEÑO ACTUAL", "El balance es muy negativo. Hay que rediseñar el proyecto o buscar alternativas antes de continuar.", "#ffc9c4"),
    }[k]
    return k, t[0], t[1], t[2]


def measures_for(a, f):
    out = list(MITA.get((a, f), []))
    for m in MITF.get(f, []):
        if len(out) >= 5:
            break
        if m not in out:
            out.append(m)
    return out


def eca_check(kind, lim, v):
    if v is None:
        return None
    if kind == "max":
        return v <= lim
    if kind == "min":
        return v >= lim
    return lim[0] <= v <= lim[1]


def lim_text(kind, lim, unit):
    u = f" {unit}" if unit else ""
    if kind == "max":
        return f"≤ {lim:g}{u}"
    if kind == "min":
        return f"≥ {lim:g}{u}"
    return f"{lim[0]:g} a {lim[1]:g}"


# ------------------------------------------------------------------ ESTADO
if "proj" not in st.session_state:
    st.session_state.proj = "Carretera"
    st.session_state.cells = default_cells("Carretera")
    st.session_state.custom = {}
    st.session_state.ver = 0  # cambia al reiniciar para refrescar los editores


def reset_project(name):
    st.session_state.proj = name
    st.session_state.cells = default_cells(name)
    st.session_state.custom = {}
    st.session_state.ver += 1
    for k in ("sel_a", "sel_f"):
        st.session_state.pop(k, None)


# ------------------------------------------------------------------ CABECERA
st.markdown(
    """
<style>
.eco-hero{background:linear-gradient(125deg,#0a4542,#1c8062);color:#f2fbf8;border-radius:18px;padding:28px 30px;margin-bottom:18px}
.eco-hero h1{margin:0;font-size:2.6rem;letter-spacing:-.02em;color:#f2fbf8}
.eco-hero h1 em{font-style:normal;color:#9df0d4}
.eco-hero p{margin:8px 0 0;opacity:.92;max-width:62ch}
.verdict{border-radius:14px;padding:18px 22px;color:#10302c}
.verdict h3{margin:2px 0 6px;font-size:1.5rem;color:#10302c}
.banner{background:linear-gradient(120deg,#fde4e1,#fdf0d0);border-radius:14px;padding:16px 20px;color:#10302c;margin-bottom:12px}
.alertbox{border-radius:10px;padding:10px 14px;margin:6px 0;font-size:.95rem}
.a-viol{background:#fde4e1;color:#8a1a12}.a-ok{background:#dcf2e4;color:#14633a}.a-none{background:#fdf0d0;color:#7a4b00}
.mcard{border-left:6px solid #e4572e;background:rgba(127,127,127,.08);border-radius:10px;padding:10px 14px;margin-bottom:10px}
.mcard.pot{border-left-color:#1f7a45}
</style>
<div class="eco-hero"><h1>Eco<em>Leopold</em></h1>
<p>Matriz de Leopold digital con EcoNormas. Elige el proyecto, llena magnitud e importancia, y todo se recalcula, se colorea y se compara con los ECA.</p></div>
""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ 1. PROYECTO
st.subheader("1 · Proyecto, acciones y factores")
c1, c2 = st.columns([1, 2])
with c1:
    proj = st.selectbox("Tipo de proyecto", list(PROJ), index=list(PROJ).index(st.session_state.proj))
    if proj != st.session_state.proj:
        reset_project(proj)
        st.rerun()
    if st.button("Restablecer valores de ejemplo"):
        reset_project(proj)
        st.rerun()

catalog = BASE + PROJ[proj]["x"] + list(st.session_state.custom)
with c2:
    new = st.text_input("Agregar una acción propia (ej. Voladura)", max_chars=40, key=f"new{st.session_state.ver}")
    if new.strip() and st.button("Agregar acción"):
        aid = f"c{len(st.session_state.custom) + 1}_{abs(hash(new)) % 10000}"
        st.session_state.custom[aid] = new.strip()
        for i, f in enumerate(FID):
            st.session_state.cells[f"{aid}|{f}"] = [0, PROJ[proj]["imp"][i]]
        st.session_state.pop("sel_a", None)
        st.rerun()

acts = st.multiselect("Acciones del proyecto (columnas)", catalog, default=[a for a in BASE if a in catalog],
                      format_func=aname, key="sel_a")
facs = st.multiselect("Factores ambientales (filas)", FID, default=FID, format_func=FNAME.get, key="sel_f")
if not acts or not facs:
    st.warning("Elige al menos una acción y un factor para armar la matriz.")
    st.stop()
acts = [a for a in catalog if a in acts]
facs = [f for f in FID if f in facs]
for a in acts:
    for i, f in enumerate(FID):
        st.session_state.cells.setdefault(f"{a}|{f}", [0, PROJ[proj]["imp"][i]])

# ------------------------------------------------------------------ 2. MATRIZ
st.subheader("2 · Matriz de Leopold")
st.caption("Magnitud de −10 a +10 (negativa daña, positiva beneficia) e importancia de 1 a 10. "
           "Cada casilla vale magnitud × importancia (−100 a +100).")
cfg_m = {a: st.column_config.NumberColumn(aname(a), min_value=-10, max_value=10, step=1, format="%d") for a in acts}
cfg_i = {a: st.column_config.NumberColumn(aname(a), min_value=1, max_value=10, step=1, format="%d") for a in acts}
df_m = pd.DataFrame({a: [st.session_state.cells[f"{a}|{f}"][0] for f in facs] for a in acts}, index=[FNAME[f] for f in facs])
df_i = pd.DataFrame({a: [st.session_state.cells[f"{a}|{f}"][1] for f in facs] for a in acts}, index=[FNAME[f] for f in facs])
sig = f"{st.session_state.ver}_{proj}_{'-'.join(acts)}_{'-'.join(facs)}"
e1, e2 = st.columns(2)
with e1:
    st.markdown("**Magnitud** (−10 a +10)")
    em = st.data_editor(df_m, column_config=cfg_m, key=f"m_{sig}", width="stretch")
with e2:
    st.markdown("**Importancia** (1 a 10)")
    ei = st.data_editor(df_i, column_config=cfg_i, key=f"i_{sig}", width="stretch")
for a in acts:
    for f in facs:
        m = int(max(-10, min(10, em.loc[FNAME[f], a] if pd.notna(em.loc[FNAME[f], a]) else 0)))
        i = int(max(1, min(10, ei.loc[FNAME[f], a] if pd.notna(ei.loc[FNAME[f], a]) else 1)))
        st.session_state.cells[f"{a}|{f}"] = [m, i]

# ------------------------------------------------------------------ CALCULO
rows = []
for f in facs:
    for a in acts:
        m, i = st.session_state.cells[f"{a}|{f}"]
        rows.append(dict(f=f, a=a, m=m, i=i, p=m * i))
cells = pd.DataFrame(rows)
P = cells.pivot(index="f", columns="a", values="p").loc[facs, acts]
rs = P.sum(axis=1)
cs = P.sum(axis=0)
total = int(P.values.sum())
n = len(acts) * len(facs)
idx = total / n
wa, wf, ba = cs.idxmin(), rs.idxmin(), cs.idxmax()
crit = int((cells.p <= -50).sum())
vk, vtitle, vdesc, vcolor = veredicto(idx, crit)

# matriz coloreada con totales
M = P.copy()
M["Σ Factor"] = rs
M.loc["Σ Acción"] = list(cs) + [total]
M.index = [FNAME.get(i, i) for i in M.index]
M.columns = [aname(c) if c in catalog else c for c in M.columns]


def paint(v):
    bg, fg = color_for(v)
    return f"background-color:{bg};color:{fg};font-weight:700;text-align:center"


styler = M.style
styler = (styler.map(paint) if hasattr(styler, "map") else styler.applymap(paint))
st.markdown("**Matriz de impactos (magnitud × importancia)**: rojo fuerte muy negativo, amarillo moderado, verde positivo.")
st.dataframe(styler.format("{:+.0f}"), width="stretch")

# ------------------------------------------------------------------ 3. RESULTADOS
st.subheader("3 · Resultados")
st.markdown(
    f'<div class="verdict" style="background:{vcolor}"><small>CONCLUSIÓN DE VIABILIDAD</small>'
    f"<h3>{esc(vtitle)}</h3>{esc(vdesc)}</div>",
    unsafe_allow_html=True,
)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Impacto total", sg(total))
k2.metric("Índice (−100 a +100)", sg1(idx))
k3.metric("Acción más dañina", aname(wa), sg(cs[wa]))
k4.metric("Factor más afectado", FNAME[wf], sg(rs[wf]))
sub = f"La acción más beneficiosa es {aname(ba)} (Σ {sg(cs[ba])}). " if cs[ba] > 0 else ""
st.markdown(
    f'<div class="banner" style="margin-top:12px">La acción más dañina es <b>{esc(aname(wa))}</b> (Σ {sg(cs[wa])}) '
    f"y el factor más afectado es <b>{esc(FNAME[wf])}</b> (Σ {sg(rs[wf])}).<br><small>{esc(sub)}"
    f"{crit} casilla(s) crítica(s) de {n}.</small></div>",
    unsafe_allow_html=True,
)


def bar_chart(series, names, title):
    d = pd.DataFrame({"nombre": [names(k) for k in series.index], "valor": series.values})
    mx = max(1, d.valor.abs().max())
    d["color"] = [color_for((-1 if v < 0 else 1) * max(8, abs(v) / mx * 85))[0] for v in d.valor]
    d["etiqueta"] = [sg(v) for v in d.valor]
    base = alt.Chart(d).encode(y=alt.Y("nombre:N", sort=alt.EncodingSortField("valor", order="ascending"), title=None))
    bars = base.mark_bar(cornerRadius=4).encode(x=alt.X("valor:Q", title="Σ impacto"), color=alt.Color("color:N", scale=None),
                                                tooltip=["nombre", "valor"])
    txt = base.mark_text(align="left", dx=4, fontWeight="bold").encode(x="valor:Q", text="etiqueta:N")
    return (bars + txt).properties(title=title, height=max(160, 34 * len(d)))


g1, g2 = st.columns(2)
with g1:
    st.altair_chart(bar_chart(cs, aname, "Impacto por acción (Σ columna)"), width="stretch")
with g2:
    st.altair_chart(bar_chart(rs, lambda f: FNAME[f], "Impacto por factor (Σ fila)"), width="stretch")

d1, d2 = st.columns(2)
with d1:
    dist = cells.p.map(cat_of).value_counts().reindex(list(CAT_COLORS), fill_value=0).reset_index()
    dist.columns = ["nivel", "casillas"]
    donut = alt.Chart(dist).mark_arc(innerRadius=55).encode(
        theta="casillas:Q", color=alt.Color("nivel:N", scale=alt.Scale(domain=list(CAT_COLORS), range=list(CAT_COLORS.values())), title="Nivel"),
        tooltip=["nivel", "casillas"]).properties(title="Distribución de los impactos", height=260)
    st.altair_chart(donut, width="stretch")
with d2:
    st.markdown("**Las 5 casillas más críticas**")
    for r, row in enumerate(cells.sort_values("p").head(5).itertuples(), 1):
        bg, fg = color_for(row.p)
        st.markdown(
            f"{r}. {esc(FNAME[row.f])} · {esc(aname(row.a))} &nbsp; `{row.m} × {row.i}` "
            f'<span style="background:{bg};color:{fg};padding:2px 10px;border-radius:99px;font-weight:700">{sg(row.p)}</span>',
            unsafe_allow_html=True)

# ------------------------------------------------------------------ 4. MITIGACION
st.subheader("4 · Medidas de mitigación sugeridas")
st.caption("Se generan para toda casilla severa o crítica (magnitud × importancia de −25 o menos).")
sev = cells[cells.p <= -25].sort_values("p")
mit_all = []
if sev.empty:
    st.info("No hay casillas severas ni críticas con los valores actuales.")
for row in sev.itertuples():
    ms = measures_for(row.a, row.f)
    mit_all.append((row, ms))
show = st.toggle(f"Ver todas ({len(mit_all)})", value=False) if len(mit_all) > 8 else True
for row, ms in (mit_all if show else mit_all[:8]):
    bg, fg = color_for(row.p)
    st.markdown(
        f'<div class="mcard"><b>{esc(FNAME[row.f])} · {esc(aname(row.a))}</b> '
        f'<span style="background:{bg};color:{fg};padding:1px 9px;border-radius:99px;font-weight:700;font-size:.85rem">'
        f"{row.m} × {row.i} = {sg(row.p)} · {cat_of(row.p)}</span><ul style='margin:6px 0 0'>"
        + "".join(f"<li>{esc(m)}</li>" for m in ms) + "</ul></div>", unsafe_allow_html=True)
seen = set()
for row in cells[cells.p >= 40].sort_values("p", ascending=False).itertuples():
    if row.f in POTE and row.f not in seen and len(seen) < 2:
        seen.add(row.f)
        st.markdown(
            f'<div class="mcard pot"><b>Potenciar: {esc(FNAME[row.f])}</b> ({sg(row.p)})<ul style="margin:6px 0 0">'
            + "".join(f"<li>{esc(m)}</li>" for m in POTE[row.f]) + "</ul></div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ 5. ECONORMAS
st.subheader("5 · EcoNormas: ¿cumples los ECA?")
st.info("Los límites son de referencia (D.S. 003-2017-MINAM, D.S. 004-2017-MINAM y D.S. 085-2003-PCM). "
        "Los valores que aparecen escritos son de ejemplo: reemplázalos por tus mediciones y confirma con la norma vigente.")


def factor_impact(f):
    if f not in facs:
        return None
    return min(0, min(st.session_state.cells[f"{a}|{f}"][0] for a in acts)), int(rs[f])


eca_results = {}
tabs = st.tabs(["Aire", "Agua", "Ruido"])
with tabs[0]:
    st.caption("Norma: D.S. N° 003-2017-MINAM")
    items = []
    for pid, nm, u, kind, lim, ex in ECA_AIRE:
        cc1, cc2, cc3 = st.columns([2, 1.3, 1])
        v = cc2.number_input(f"{nm} [{u}]", value=ex, min_value=0.0, format="%.4f", key=f"aire_{pid}", label_visibility="collapsed",
                             placeholder=f"Tu valor ({u})")
        ok = eca_check(kind, lim, v)
        cc1.markdown(f"**{nm}**  \nLímite: {lim_text(kind, lim, u)}")
        cc3.markdown("—" if ok is None else ("✅ CUMPLE" if ok else "❌ NO CUMPLE"))
        items.append((nm, kind, lim, u, v, ok))
    eca_results["aire"] = items
with tabs[1]:
    st.caption("Norma: D.S. N° 004-2017-MINAM")
    cat = st.selectbox("Categoría del cuerpo de agua", list(ECA_AGUA))
    items = []
    for pid, nm, u, kind, lim, ex in ECA_AGUA[cat]:
        cc1, cc2, cc3 = st.columns([2, 1.3, 1])
        use_ex = ex if cat.startswith("Cat. 1") else None
        v = cc2.number_input(f"{nm} [{u}]", value=use_ex, format="%.5f", key=f"agua_{cat[:6]}_{pid}", label_visibility="collapsed",
                             placeholder=f"Tu valor ({u})")
        ok = eca_check(kind, lim, v)
        cc1.markdown(f"**{nm}**  \nLímite: {lim_text(kind, lim, u)}")
        cc3.markdown("—" if ok is None else ("✅ CUMPLE" if ok else "❌ NO CUMPLE"))
        items.append((nm, kind, lim, u, v, ok))
    eca_results["agua"] = items
with tabs[2]:
    st.caption("Norma: D.S. N° 085-2003-PCM")
    zc, pc = st.columns(2)
    zona = zc.selectbox("Zona", list(ECA_RUIDO), index=1)
    per = pc.selectbox("Horario", ["Diurno (7:01 a 22:00)", "Nocturno (22:01 a 7:00)"])
    lim = ECA_RUIDO[zona][0 if per.startswith("Diurno") else 1]
    cc1, cc2, cc3 = st.columns([2, 1.3, 1])
    v = cc2.number_input("Nivel de ruido [dB]", value=68.0, min_value=0.0, format="%.1f", key="ruido_v", label_visibility="collapsed")
    ok = eca_check("max", lim, v)
    cc1.markdown(f"**Nivel de ruido**  \nLímite: ≤ {lim} dB")
    cc3.markdown("—" if ok is None else ("✅ CUMPLE" if ok else "❌ NO CUMPLE"))
    eca_results["ruido"] = [("Nivel de ruido", "max", lim, "dB", v, ok)]

ECAN = {"aire": "ECA Aire", "agua": "ECA Agua", "ruido": "ECA Ruido"}
st.markdown("**Cruce con tu matriz**")
for t in ("aire", "agua", "ruido"):
    imp = factor_impact(t)
    its = eca_results[t]
    viol = [i for i in its if i[5] is False]
    anyv = any(i[5] is not None for i in its)
    nm = FNAME[t].lower()
    if imp is None:
        cls, msg = "a-none", f"El factor <b>{nm}</b> no está en tu matriz, así que no se cruza con el {ECAN[t]}."
    elif viol:
        w = viol[0]
        extra = f" (y {len(viol) - 1} más)" if len(viol) > 1 else ""
        cls = "a-viol"
        msg = (f"Ojo, tu impacto en <b>{nm}</b> llega a <b>{sg(imp[0])}</b> (Σ {sg(imp[1])}) y el {ECAN[t]} fija {esc(w[0])} en "
               f"{esc(lim_text(w[1], w[2], w[3]))}. Tu valor es {w[4]:g} {esc(w[3])}: <b>NO CUMPLES</b>{extra}.")
    elif anyv:
        cls, msg = "a-ok", f"Con los valores ingresados <b>cumples el {ECAN[t]}</b>. Tu impacto en {nm} es {sg(imp[0])} (Σ {sg(imp[1])})."
    else:
        cls, msg = "a-none", f"Tu impacto en <b>{nm}</b> es {sg(imp[0])} (Σ {sg(imp[1])}), pero falta un valor para compararlo con el {ECAN[t]}."
    st.markdown(f'<div class="alertbox {cls}">{msg}</div>', unsafe_allow_html=True)

# ------------------------------------------------------------------ 6. REPORTE
st.subheader("6 · Reporte y exportación")


def report_html():
    def cell_style(p):
        bg, fg = color_for(p)
        return f"background:{bg};color:{fg}"
    mat = "<table class='m'><tr><th></th>" + "".join(f"<th>{esc(aname(a))}</th>" for a in acts) + "<th>Σ Factor</th></tr>"
    for f in facs:
        mat += f"<tr><th class='l'>{esc(FNAME[f])}</th>"
        for a in acts:
            m, i = st.session_state.cells[f"{a}|{f}"]
            mat += f"<td style='{cell_style(m * i)}'><small>{m} × {i}</small><br><b>{sg(m * i)}</b></td>"
        mat += f"<td style='{cell_style(rs[f] / len(acts))}'><b>{sg(rs[f])}</b></td></tr>"
    mat += "<tr><th class='l'>Σ Acción</th>" + "".join(f"<td style='{cell_style(cs[a] / len(facs))}'><b>{sg(cs[a])}</b></td>" for a in acts)
    mat += f"<td style='{cell_style(idx)}'><b>{sg(total)}</b></td></tr></table>"

    def bars(series, names):
        mx = max(1, series.abs().max())
        out = ""
        for k, v in series.items():
            w = abs(v) / mx * 50
            bg = color_for((-1 if v < 0 else 1) * max(8, abs(v) / mx * 85))[0]
            side = "right:50%" if v < 0 else "left:50%"
            out += f"<div class='br'><span>{esc(names(k))}</span><div class='tr'><i style='{side};width:{w}%;background:{bg}'></i></div><b>{sg(v)}</b></div>"
        return out

    mit = "".join(
        f"<div class='mc'><h4>{esc(FNAME[r.f])} · {esc(aname(r.a))} <span>{r.m} × {r.i} = {sg(r.p)} ({cat_of(r.p)})</span></h4><ul>"
        + "".join(f"<li>{esc(x)}</li>" for x in ms) + "</ul></div>" for r, ms in mit_all) or "<p>No hay casillas severas ni críticas.</p>"
    eca = ""
    for t in ("aire", "agua", "ruido"):
        imp = factor_impact(t)
        if imp is None:
            continue
        rowsx = [i for i in eca_results[t] if i[4] is not None]
        eca += f"<h4>{ECAN[t]}</h4><table class='e'><tr><th>Parámetro</th><th>Límite</th><th>Valor</th><th>Resultado</th></tr>"
        eca += "".join(f"<tr><td>{esc(i[0])}</td><td>{esc(lim_text(i[1], i[2], i[3]))}</td><td>{i[4]:g}</td>"
                       f"<td class='{'ok' if i[5] else 'no'}'>{'CUMPLE' if i[5] else 'NO CUMPLE'}</td></tr>" for i in rowsx)
        eca += f"</table><p>Impacto en la matriz: {sg(imp[0])} (Σ {sg(imp[1])}).</p>"
    css = ("body{font-family:Segoe UI,Arial,sans-serif;color:#10302c;max-width:960px;margin:0 auto;padding:28px 20px;line-height:1.5}"
           "h1{font-size:30px;margin:0}h2{margin:30px 0 10px;border-bottom:2px solid #0f766e;padding-bottom:4px;font-size:20px}"
           f".sub{{color:#4f6b66}}.v{{background:{vcolor};padding:18px 20px;border-radius:12px;margin-top:18px}}.v h3{{margin:2px 0 6px;font-size:22px}}"
           "table{border-collapse:separate;border-spacing:3px;width:100%}table.m td,table.m th{text-align:center;padding:6px 4px;font-size:12px;border-radius:6px}"
           "table.m th{background:#e5eee9}table.m th.l{text-align:left}table.e td,table.e th{padding:6px 8px;text-align:left;font-size:13px;background:#f1f6f4}"
           "td.ok{color:#1f7a45;font-weight:700}td.no{color:#b3261e;font-weight:700}.br{display:grid;grid-template-columns:150px 1fr 46px;gap:8px;align-items:center;margin:4px 0;font-size:13px}"
           ".tr{position:relative;height:18px;background:#e5eee9;border-radius:6px}.tr i{position:absolute;top:0;bottom:0}"
           ".tr::after{content:'';position:absolute;left:50%;top:-2px;bottom:-2px;width:2px;background:#b9ccc6}"
           ".mc{border-left:5px solid #e4572e;background:#f7faf9;padding:8px 12px;margin:8px 0;border-radius:6px}.mc h4{margin:0 0 4px;font-size:14px}"
           ".mc h4 span{font-weight:400;color:#4f6b66;font-size:12px}.mc ul{margin:0;padding-left:18px;font-size:13px}.note{font-size:12px;color:#4f6b66;margin-top:24px}")
    return (
        f"<!doctype html><html lang='es'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>Reporte EcoLeopold</title><style>{css}</style></head><body><h1>Reporte EcoLeopold</h1>"
        f"<p class='sub'>Proyecto: <b>{esc(proj)}</b> · {date.today().strftime('%d/%m/%Y')}</p>"
        f"<div class='v'><small>CONCLUSIÓN DE VIABILIDAD</small><h3>{esc(vtitle)}</h3><p>{esc(vdesc)}</p>"
        f"<p>La acción más dañina es <b>{esc(aname(wa))}</b> (Σ {sg(cs[wa])}) y el factor más afectado es <b>{esc(FNAME[wf])}</b> (Σ {sg(rs[wf])}). "
        f"Impacto total {sg(total)}, índice {sg1(idx)} sobre 100, {crit} casilla(s) crítica(s).</p></div>"
        f"<h2>1. Matriz de Leopold</h2>{mat}<h2>2. Impacto por acción</h2>{bars(cs, aname)}"
        f"<h2>3. Impacto por factor ambiental</h2>{bars(rs, lambda f: FNAME[f])}<h2>4. Medidas de mitigación</h2>{mit}"
        f"<h2>5. Cumplimiento de ECA</h2>{eca or '<p>Aire, agua y ruido no están en la matriz.</p>'}"
        "<p class='note'>Método: valor de casilla = Magnitud × Importancia; Σ fila = factor, Σ columna = acción; índice = Σ total ÷ número de casillas. "
        "Criterio: índice ≥ 0 viable, 0 a −15 viable con mitigación, −15 a −30 viable condicionado, menor a −30 no viable. "
        "Límites ECA de referencia; confirmar con la norma vigente. Generado con EcoLeopold.</p></body></html>"
    )


long_df = cells.assign(
    Factor=cells.f.map(FNAME), Accion=cells.a.map(aname), Magnitud=cells.m, Importancia=cells.i,
    Producto=cells.p, Nivel=cells.p.map(cat_of))[["Factor", "Accion", "Magnitud", "Importancia", "Producto", "Nivel"]]
b1, b2, b3 = st.columns(3)
b1.download_button("Descargar reporte (HTML)", report_html(), file_name="EcoLeopold-reporte.html", mime="text/html", type="primary")
b2.download_button("Descargar matriz (CSV)", "﻿" + long_df.to_csv(index=False), file_name="EcoLeopold-matriz.csv", mime="text/csv")
b3.download_button("Guardar proyecto (JSON)", json.dumps({"proyecto": proj, "acciones": acts, "factores": facs, "celdas": st.session_state.cells,
                                                           "acciones_propias": st.session_state.custom}, ensure_ascii=False),
                   file_name="EcoLeopold-proyecto.json", mime="application/json")
st.caption("Método: cada casilla vale Magnitud × Importancia (−100 a +100). Índice = Σ total ÷ número de casillas. "
           "Criterio didáctico: ≥ 0 viable · 0 a −15 con mitigación · −15 a −30 condicionado · menor a −30 no viable.")
