from datetime import date
from pathlib import Path

import streamlit as st

import auth
import calculos as calc
import reporte

st.set_page_config(page_title="INTER 1.1 - Gas Lift", page_icon="🛢️", layout="wide")

# Estilo global: en tema claro los campos de texto/número casi no se
# distinguen del fondo blanco. Les damos un gris más marcado y un borde
# para que se vean bien tanto en tema claro como oscuro.
st.markdown(
    """
    <style>
    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stDateInput"] input {
        background-color: #dcdfe3 !important;
        border: 1px solid #8a8f98 !important;
        color: #111111 !important;
    }
    div[data-testid="stTextInput"] input:focus,
    div[data-testid="stNumberInput"] input:focus,
    div[data-testid="stTextArea"] textarea:focus,
    div[data-testid="stDateInput"] input:focus {
        border: 1px solid #8B0000 !important;
        box-shadow: 0 0 0 1px #8B0000 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)



# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------
auth.exigir_login()
reporte.inicializar_reporte(st)

if "pagina" not in st.session_state:
    st.session_state["pagina"] = "portada"


# ---------------------------------------------------------------------------
# Portada (estilo del Excel original)
# ---------------------------------------------------------------------------
def mostrar_portada():
    st.markdown(
        """
        <style>
        .portada-bar {
            background-color:#8B0000;
            padding:20px 30px;
            border-radius:10px;
            position:relative;
        }
        .portada-bar h1 {
            color:white;
            font-style:italic;
            font-size:44px;
            margin:0;
        }
        .portada-bar h3 {
            color:white;
            font-weight:normal;
            margin:6px 0 0 0;
        }
        .creado-por {
            position:absolute;
            top:16px;
            right:20px;
        }
        .creado-por summary {
            list-style:none;
            cursor:pointer;
            color:white;
            font-size:13px;
            border:1px solid rgba(255,255,255,0.6);
            border-radius:6px;
            padding:4px 10px;
            display:inline-block;
        }
        .creado-por summary::-webkit-details-marker { display:none; }
        .creado-por[open] summary {
            background:rgba(255,255,255,0.15);
        }
        .creado-por .nombre {
            color:white;
            font-size:13px;
            text-align:right;
            margin-top:4px;
        }
        .creado-por .basado-en {
            color:rgba(255,255,255,0.75);
            font-size:10px;
            text-align:right;
            margin-top:2px;
            font-style:italic;
        }
        </style>

        <div class="portada-bar">
            <details class="creado-por">
                <summary>Creado por</summary>
                <div class="nombre">Ing. Jesús Hernández</div>
                <div class="basado-en">Julio 2026</div>
                <div class="basado-en">Basado en el GWBASIC de Alí Hernández</div>
            </details>
            <h1>INTER 1.1</h1>
            <h3>Módulo de Diagnóstico para pozos en Gas Lift Intermitente</h3>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
    with c1:
        if st.button("🛠️ MODULO POZO", use_container_width=True, type="primary"):
            st.session_state["pagina"] = "calculadora"
            st.rerun()
    with c2:
        if st.button("📐 CALCULOS ESPECIFICOS", use_container_width=True):
            st.session_state["pagina"] = "calculadora"
            st.rerun()
    with c3:
        if st.button("📄 VER / GENERAR REPORTE", use_container_width=True):
            st.session_state["pagina"] = "reporte"
            st.rerun()
    with c4:
        if st.button("🗂️ REPOSITORIO DE REPORTES", use_container_width=True):
            st.session_state["pagina"] = "repositorio"
            st.rerun()

    st.caption(f"Sesión iniciada como: **{st.session_state.get('usuario')}**")
    if st.button("Cerrar sesión"):
        auth.cerrar_sesion()


# ---------------------------------------------------------------------------
# Utilidad para mostrar resultados + botón "agregar al reporte"
# ---------------------------------------------------------------------------
def mostrar_resultados(modulo: str, entradas: dict, resultados: dict, destacar: str = None):
    st.subheader("Resultados")
    if destacar and destacar in resultados:
        st.metric(destacar, f"{resultados[destacar]:,.4f}")
    cols = st.columns(3)
    i = 0
    for k, v in resultados.items():
        if k == destacar:
            continue
        with cols[i % 3]:
            if isinstance(v, float):
                st.write(f"**{k}** = {v:,.5f}")
            else:
                st.write(f"**{k}** = {v}")
        i += 1

    if st.button("➕ Agregar este resultado al reporte", key=f"add_{modulo}"):
        reporte.agregar_item(st, modulo, entradas, resultados)
        st.success("Resultado agregado al reporte. Podés seguir calculando o ir a 'Ver / Generar reporte'.")


# ---------------------------------------------------------------------------
# Galería de imágenes técnicas
# ---------------------------------------------------------------------------
REPORTS_DIR = Path(__file__).parent / "reportes_generados"
REPORTS_DIR.mkdir(exist_ok=True)


def guardar_reporte_en_repositorio(pdf_bytes: bytes, pozo: str, fecha) -> str:
    """Guarda una copia del PDF generado en la carpeta reportes_generados/,
    para que quede disponible en el Repositorio de Reportes."""
    import re as _re
    from datetime import datetime as _datetime

    pozo_seguro = _re.sub(r"[^A-Za-z0-9_-]+", "_", pozo.strip()) if pozo else "pozo"
    timestamp = _datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"{pozo_seguro}_{fecha.strftime('%Y-%m-%d')}_{timestamp}.pdf"
    ruta = REPORTS_DIR / nombre_archivo
    ruta.write_bytes(pdf_bytes)
    return nombre_archivo


def mostrar_repositorio():
    if st.button("⬅️ Volver a la portada"):
        st.session_state["pagina"] = "portada"
        st.rerun()

    st.title("🗂️ Repositorio de Reportes")
    st.caption("Acá quedan guardados todos los reportes en PDF generados desde este equipo.")

    archivos = sorted(REPORTS_DIR.glob("*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True)

    if not archivos:
        st.info("Todavía no se generó ningún reporte. Andá a 'Ver / Generar Reporte' y generá uno "
                 "— quedará guardado acá automáticamente.")
        return

    for archivo in archivos:
        col1, col2, col3 = st.columns([4, 2, 1])
        with col1:
            st.write(f"📄 {archivo.name}")
        with col2:
            mod = archivo.stat().st_mtime
            from datetime import datetime as _datetime
            st.caption(_datetime.fromtimestamp(mod).strftime("%d/%m/%Y %H:%M"))
        with col3:
            st.download_button(
                "⬇️",
                data=archivo.read_bytes(),
                file_name=archivo.name,
                mime="application/pdf",
                key=f"descargar_{archivo.name}",
            )


# ---------------------------------------------------------------------------
# Página de calculadoras
# ---------------------------------------------------------------------------
def mostrar_calculadora():
    if st.button("⬅️ Volver a la portada"):
        st.session_state["pagina"] = "portada"
        st.rerun()

    st.title("🛢️ Calculadora de Gas Lift")
    st.caption(
        "Conversión a Python/Streamlit de la aplicación original en Excel/VBA "
        "(INTER_1_1_def.xls) para diseño, diagnóstico y calibración de válvulas de gas lift."
    )

    MODULOS = [
        "1. Tiempo de Ciclo Óptimo (TC)",
        "2. Índice de Productividad (IP) por ciclo",
        "3. Presiones de válvula (PCVC / PCVO)",
        "4. Volumen de gas de compresión requerido (VGC)",
        "5. Volumen total de gas (VGS)",
        "6. Presión de prueba (PT) y diagnóstico rápido",
        "7. Calibración de válvula (resorte / fuelle)",
    ]

    modulo = st.sidebar.radio("Selecciona un módulo:", MODULOS)
    st.sidebar.markdown("---")
    if st.sidebar.button("📄 Ver / generar reporte"):
        st.session_state["pagina"] = "reporte"
        st.rerun()
    st.sidebar.info(
        f"Ítems en el reporte actual: **{len(st.session_state.get('reporte_items', []))}**"
    )

    # -----------------------------------------------------------------
    if modulo == MODULOS[0]:
        st.header("Tiempo de Ciclo Óptimo (TC)")
        c1, c2 = st.columns(2)
        with c1:
            factor = st.number_input("Tiempo de desahogo (FACTOR)", value=5.0)
            ff = st.number_input("Factor de resbalamiento FF", value=0.05, format="%.4f")
            dt = st.number_input("Diámetro interno de la tubería (pulg)", value=1.995)
            w = st.number_input("Corte de agua (fracción 0-1)", value=0.2, min_value=0.0, max_value=1.0)
        with c2:
            api = st.number_input("API del crudo", value=30.0)
            ip = st.number_input("Índice de productividad (IP)", value=1.0)
            dov = st.number_input("Profundidad de la válvula (MPIE)", value=5.0)

        if st.button("Calcular TC óptimo", type="primary"):
            entradas = {"FACTOR": factor, "FF": ff, "DT": dt, "W": w, "API": api, "IP": ip, "DOV": dov}
            res = calc.calcular_tc_optimo(factor, ff, dt, w, api, ip, dov)
            st.session_state["_ultimo"] = (modulo, entradas, res, "TC_OPTIMO")

        if st.session_state.get("_ultimo") and st.session_state["_ultimo"][0] == modulo:
            _, entradas, res, destacar = st.session_state["_ultimo"]
            mostrar_resultados(modulo, entradas, res, destacar)

    # -----------------------------------------------------------------
    elif modulo == MODULOS[1]:
        st.header("Índice de Productividad (IP) por ciclo")
        c1, c2 = st.columns(2)
        with c1:
            qf = st.number_input("Producción QF (MBFD)", value=5.0)
            w = st.number_input("%AyS (fracción 0-1)", value=0.1, min_value=0.0, max_value=1.0)
            api = st.number_input("Grados API", value=30.0)
            pwh = st.number_input("Presión de cabezal PWH (LPC)", value=100.0)
            dt = st.number_input("Diámetro interno tubería (pulg)", value=1.995)
        with c2:
            ff = st.number_input("Factor de resbalamiento FF", value=0.05, format="%.4f")
            dn = st.number_input("Profundidad de la válvula (MPIE)", value=5.0)
            psbh = st.number_input("Presión de yacimiento (LPC)", value=1500.0)
            dpt = st.number_input("Profundidad tope de perforaciones (MPIE)", value=6.0)
            t = st.number_input("Tiempo de ciclo (min)", value=20.0)

        if st.button("Calcular IP", type="primary"):
            entradas = {"QF": qf, "W": w, "API": api, "PWH": pwh, "FF": ff, "DN": dn,
                        "DT": dt, "PSBH": psbh, "DPT": dpt, "T": t}
            res = calc.calcular_ip_ciclo(qf, w, api, pwh, ff, dn, dt, psbh, dpt, t)
            st.session_state["_ultimo"] = (modulo, entradas, res, "IP")

        if st.session_state.get("_ultimo") and st.session_state["_ultimo"][0] == modulo:
            _, entradas, res, destacar = st.session_state["_ultimo"]
            mostrar_resultados(modulo, entradas, res, destacar)

    # -----------------------------------------------------------------
    elif modulo == MODULOS[2]:
        st.header("Presiones de válvula: PCVC (cierre) y PCVO (apertura)")
        c1, c2 = st.columns(2)
        with c1:
            pcsoc = st.number_input("Presión de apertura de superficie PCSOC (LPC)", value=800.0)
            pcscc = st.number_input("Presión de cierre de superficie PCSCC (LPC)", value=750.0)
        with c2:
            dn = st.number_input("Profundidad de la columna de gas (MPIE)", value=5.0)
            gg = st.number_input("Gravedad específica del gas", value=0.65, format="%.3f")

        if st.button("Calcular PCVC / PCVO", type="primary"):
            entradas = {"PCSOC": pcsoc, "PCSCC": pcscc, "DN": dn, "GG": gg}
            res = calc.calcular_pcvc_pcvo(pcsoc, pcscc, dn, gg)
            st.session_state["_ultimo"] = (modulo, entradas, res, None)

        if st.session_state.get("_ultimo") and st.session_state["_ultimo"][0] == modulo:
            _, entradas, res, destacar = st.session_state["_ultimo"]
            mostrar_resultados(modulo, entradas, res, destacar)

    # -----------------------------------------------------------------
    elif modulo == MODULOS[3]:
        st.header("Volumen de gas de compresión requerido (VGC)")
        c1, c2 = st.columns(2)
        with c1:
            dt = st.selectbox("Diámetro externo de la tubería (pulg)", [2.375, 2.876, 3.5, 4.5])
            dn = st.number_input("Profundidad de la válvula (MPIE)", value=5.0)
        with c2:
            api = st.number_input("Grados API", value=30.0)
            ays = st.number_input("%AyS (0-100)", value=10.0)
        en_miles = st.checkbox("Expresar VGC en miles (÷1000)", value=True)

        if st.button("Calcular VGC", type="primary"):
            entradas = {"DT": dt, "DN": dn, "API": api, "AYS": ays, "en_miles": en_miles}
            res = calc.calcular_vgc_requerido(dt, dn, api, ays, en_miles)
            st.session_state["_ultimo"] = (modulo, entradas, res, "VGC")

        if st.session_state.get("_ultimo") and st.session_state["_ultimo"][0] == modulo:
            _, entradas, res, destacar = st.session_state["_ultimo"]
            mostrar_resultados(modulo, entradas, res, destacar)

    # -----------------------------------------------------------------
    elif modulo == MODULOS[4]:
        st.header("Volumen total de gas (VGS)")
        c1, c2, c3 = st.columns(3)
        with c1:
            pcsoc = st.number_input("PCSOC - presión apertura superficie (LPC)", value=800.0)
            pcscc = st.number_input("PCSCC - presión cierre superficie (LPC)", value=750.0)
            qgi = st.number_input("QGI - caudal de gas actual (MPCD)", value=200.0)
            toc = st.number_input("TOC - tiempo válvula abierta (min)", value=10.0)
        with c2:
            pcvo = st.number_input("PCVO - presión apertura en la válvula (LPC)", value=780.0)
            pcvc = st.number_input("PCVC - presión cierre en la válvula (LPC)", value=730.0)
            dn = st.number_input("DN - profundidad válvula (MPIE)", value=5.0)
            l = st.number_input("L - longitud línea de gas (MPIE)", value=1.0)
        with c3:
            dc = st.number_input("DC - diámetro interno csg (pulg)", value=6.276)
            dt = st.number_input("DT - diámetro externo tubería (pulg)", value=2.375)
            dl = st.number_input("DL - diámetro interno línea de gas (pulg)", value=2.0)
            gg = st.number_input("GG - gravedad del gas", value=0.65, format="%.3f")

        if st.button("Calcular VGS", type="primary"):
            entradas = {"PCSOC": pcsoc, "PCSCC": pcscc, "QGI": qgi, "TOC": toc, "PCVO": pcvo,
                        "PCVC": pcvc, "DN": dn, "L": l, "DC": dc, "DT": dt, "DL": dl, "GG": gg}
            res = calc.calcular_vgs(pcsoc, pcscc, qgi, toc, pcvo, pcvc, dn, l, dc, dt, dl, gg)
            st.session_state["_ultimo"] = (modulo, entradas, res, "VGS")

        if st.session_state.get("_ultimo") and st.session_state["_ultimo"][0] == modulo:
            _, entradas, res, destacar = st.session_state["_ultimo"]
            mostrar_resultados(modulo, entradas, res, destacar)

    # -----------------------------------------------------------------
    elif modulo == MODULOS[5]:
        st.header("Presión de prueba (PT) y diagnóstico rápido de válvula")
        c1, c2 = st.columns(2)
        with c1:
            qf = st.number_input("QF - producción (MBFD)", value=5.0)
            w = st.number_input("W - corte de agua (fracción)", value=0.1, min_value=0.0, max_value=1.0)
            api = st.number_input("API", value=30.0)
            pwh = st.number_input("PWH - presión de cabezal (LPC)", value=100.0)
            ff = st.number_input("FF - factor resbalamiento", value=0.05, format="%.4f")
        with c2:
            dn = st.number_input("DN - profundidad válvula (MPIE)", value=5.0)
            dt = st.number_input("DT - diámetro interno tubería (pulg)", value=1.995)
            t = st.number_input("T - tiempo de ciclo (min)", value=20.0)
            gg = st.number_input("GG - gravedad del gas", value=0.65, format="%.3f")

        if st.button("Calcular PT", type="primary"):
            entradas = {"QF": qf, "W": w, "API": api, "PWH": pwh, "FF": ff, "DN": dn,
                        "DT": dt, "T": t, "GG": gg}
            res = calc.calcular_pt(qf, w, api, pwh, ff, dn, dt, t, gg)
            st.session_state["_ultimo"] = (modulo, entradas, res, "PT")
            st.session_state["pt_calculada"] = res["PT"]

        if st.session_state.get("_ultimo") and st.session_state["_ultimo"][0] == modulo:
            _, entradas, res, destacar = st.session_state["_ultimo"]
            mostrar_resultados(modulo, entradas, res, destacar)

        st.markdown("---")
        st.subheader("Diagnóstico rápido (comparar contra disco de presión)")
        pt_valor = st.number_input(
            "PT (usar el valor calculado arriba o ingresar uno)",
            value=st.session_state.get("pt_calculada", 0.0),
        )
        pcso_obs = st.number_input("PCSO observada en el disco (LPC)", value=100.0)
        if st.button("Diagnosticar válvula"):
            res_diag = calc.diagnostico_valvula_simple(pt_valor, gg, pwh, dn, pcso_obs)
            st.session_state["_ultimo_diag"] = (
                "6b. Diagnóstico rápido de válvula",
                {"PT": pt_valor, "GG": gg, "PWH": pwh, "DN": dn, "PCSO_observada": pcso_obs},
                res_diag,
            )

        if "_ultimo_diag" in st.session_state:
            nombre_diag, entradas_diag, res_diag = st.session_state["_ultimo_diag"]
            mostrar_resultados(nombre_diag, entradas_diag, res_diag)
            if "DAÑADA" in res_diag["diagnostico"]:
                st.error(res_diag["diagnostico"])
            else:
                st.success(res_diag["diagnostico"])

    # -----------------------------------------------------------------
    elif modulo == MODULOS[6]:
        st.header("Calibración de válvula")
        tipo = st.radio("Tipo de válvula", ["Resorte", "Fuelle", "Verificar R de diseño (resorte)"])

        if tipo == "Resorte":
            c1, c2 = st.columns(2)
            with c1:
                ptr = st.number_input("PTR - presión calibración cierre VLG (LPC)", value=700.0)
                r = st.number_input("R (Af/Ap)", value=0.1, format="%.4f")
                pcso_obs = st.number_input("PCSO observada en el disco (LPC)", value=800.0)
            with c2:
                pt = st.number_input("PT (presión de prueba)", value=100.0)
                gg = st.number_input("GG - gravedad del gas", value=0.65, format="%.3f")
                dn = st.number_input("DN - profundidad válvula (MPIE)", value=5.0)
            tolerancia = st.slider("Tolerancia de diagnóstico (LPC)", 0, 100, 30)

            if st.button("Verificar calibración", type="primary"):
                entradas = {"PTR": ptr, "R": r, "PCSO_obs": pcso_obs, "PT": pt, "GG": gg, "DN": dn}
                res = calc.calibracion_valvula_resorte(ptr, r, pcso_obs, pt, gg, dn, tolerancia)
                st.session_state["_ultimo"] = ("7. Calibración válvula (resorte)", entradas, res, None)

        elif tipo == "Fuelle":
            c1, c2 = st.columns(2)
            with c1:
                ptr = st.number_input("PTR - presión calibración cierre VLG (LPC)", value=700.0)
                r = st.number_input("R (Af/Ap)", value=0.1, format="%.4f")
                temp = st.number_input("Temperatura a nivel de la VLG", value=100.0)
                pcso_obs = st.number_input("PCSO observada en el disco (LPC)", value=800.0)
            with c2:
                pt = st.number_input("PT (presión de prueba)", value=100.0)
                gg = st.number_input("GG - gravedad del gas", value=0.65, format="%.3f")
                dn = st.number_input("DN - profundidad válvula (MPIE)", value=5.0)
            tolerancia = st.slider("Tolerancia de diagnóstico (LPC)", 0, 100, 30)

            if st.button("Verificar calibración", type="primary"):
                entradas = {"PTR": ptr, "R": r, "TEMP": temp, "PCSO_obs": pcso_obs, "PT": pt, "GG": gg, "DN": dn}
                res = calc.calibracion_valvula_fuelle(ptr, r, temp, pcso_obs, pt, gg, dn, tolerancia)
                st.session_state["_ultimo"] = ("7. Calibración válvula (fuelle)", entradas, res, None)

        else:
            c1, c2 = st.columns(2)
            with c1:
                ptr = st.number_input("PTR - presión calibración cierre VLG (LPC)", value=700.0)
                pcso = st.number_input("PCSO observada en el disco (LPC)", value=800.0)
            with c2:
                pt = st.number_input("PT (presión de prueba)", value=100.0)
                gg = st.number_input("GG - gravedad del gas", value=0.65, format="%.3f")
                dn = st.number_input("DN - profundidad válvula (MPIE)", value=5.0)
            rd = st.number_input("R de diseño", value=0.1, format="%.4f")

            if st.button("Verificar R", type="primary"):
                entradas = {"PTR": ptr, "PCSO": pcso, "PT": pt, "GG": gg, "DN": dn, "RD": rd}
                res = calc.verificar_r_disenio_resorte(ptr, pcso, pt, gg, dn, rd)
                st.session_state["_ultimo"] = ("7. Verificación R de diseño", entradas, res, None)

        if st.session_state.get("_ultimo") and st.session_state["_ultimo"][0].startswith("7."):
            nombre, entradas, res, destacar = st.session_state["_ultimo"]
            mostrar_resultados(nombre, entradas, res, destacar)
            if "OK" in res.get("diagnostico", ""):
                st.success(res["diagnostico"])
            elif "diagnostico" in res:
                st.error(res["diagnostico"])


# ---------------------------------------------------------------------------
# Página de reporte
# ---------------------------------------------------------------------------
def mostrar_reporte():
    if st.button("⬅️ Volver a la portada"):
        st.session_state["pagina"] = "portada"
        st.rerun()

    st.title("📄 Reporte de Diagnóstico")
    st.caption("Mismo formato de la hoja 'REPORTE' del libro original: Datos Básicos, Resultados y Diagnóstico Nuevo.")

    # -----------------------------------------------------------------
    # 1. Encabezado: Pozo / Fecha / Ingeniero
    # -----------------------------------------------------------------
    st.subheader("1. Encabezado")

    if "reporte_pozo" not in st.session_state:
        st.session_state["reporte_pozo"] = ""
    if "reporte_ingeniero" not in st.session_state:
        st.session_state["reporte_ingeniero"] = st.session_state.get("usuario", "")
    if "reporte_fecha" not in st.session_state:
        st.session_state["reporte_fecha"] = date.today()

    c1, c2, c3 = st.columns(3)
    with c1:
        pozo = st.text_input("POZO", key="reporte_pozo")
    with c2:
        fecha = st.date_input("FECHA", key="reporte_fecha")
    with c3:
        ingeniero = st.text_input("Ingeniero responsable", key="reporte_ingeniero")

    # -----------------------------------------------------------------
    # 2. Datos básicos (igual a la hoja REPORTE del Excel original)
    # -----------------------------------------------------------------
    st.markdown("---")
    st.subheader("2. Datos básicos")

    campos_datos_basicos = [
        "Qb (MBND)", "DIAM. CSG", "DIAM. TUB.", "%AYS", "°API",
        "PYac", "THP", "Pcso", "Pcsc", "Tciclo",
        "LONG LG", "ID LG", "ID CSG", "OD TUBERIA", "QGL",
        "PROF DE LA VLAG", "PROF DEL TOPE", "Gg",
    ]
    # Inicializar en session_state la primera vez (o si viene de una versión vieja)
    for campo in campos_datos_basicos:
        clave = f"db_{campo}"
        if clave not in st.session_state:
            st.session_state[clave] = st.session_state.get("datos_basicos", {}).get(campo, "")

    d1, d2, d3 = st.columns(3)
    with d1:
        qb = st.text_input("Qb (MBND)", key="db_Qb (MBND)")
        diam_csg = st.text_input("DIAM. CSG", key="db_DIAM. CSG")
        diam_tub = st.text_input("DIAM. TUB.", key="db_DIAM. TUB.")
        ays = st.text_input("%AYS", key="db_%AYS")
        api_ = st.text_input("°API", key="db_°API")
    with d2:
        pyac = st.text_input("PYac", key="db_PYac")
        thp = st.text_input("THP", key="db_THP")
        pcso = st.text_input("Pcso", key="db_Pcso")
        pcsc = st.text_input("Pcsc", key="db_Pcsc")
        tciclo = st.text_input("Tciclo", key="db_Tciclo")
    with d3:
        long_lg = st.text_input("LONG LG", key="db_LONG LG")
        id_lg = st.text_input("ID LG", key="db_ID LG")
        id_csg = st.text_input("ID CSG", key="db_ID CSG")
        od_tuberia = st.text_input("OD TUBERIA", key="db_OD TUBERIA")
        qgl = st.text_input("QGL", key="db_QGL")

    e1, e2 = st.columns(2)
    with e1:
        prof_vlag = st.text_input("PROF DE LA VLAG", key="db_PROF DE LA VLAG")
    with e2:
        prof_tope = st.text_input("PROF DEL TOPE", key="db_PROF DEL TOPE")
    gg_basico = st.text_input("Gg", key="db_Gg")

    datos_basicos = {campo: st.session_state[f"db_{campo}"] for campo in campos_datos_basicos}
    st.session_state["datos_basicos"] = datos_basicos

    if st.button("💾 Guardar datos básicos"):
        st.success("Datos básicos guardados. Quedan disponibles aunque cambies de página.")

    # -----------------------------------------------------------------
    # 3. Resultados (los agregados desde cada calculadora)
    # -----------------------------------------------------------------
    st.markdown("---")
    st.subheader("3. Resultados")
    items = st.session_state.get("reporte_items", [])
    if not items:
        st.info("Todavía no agregaste ningún resultado. Andá a un módulo de cálculo y usá el botón "
                 "'➕ Agregar este resultado al reporte'.")
    else:
        for i, item in enumerate(items):
            with st.expander(f"{i + 1}. {item['modulo']}", expanded=False):
                st.write("**Entradas:**", item["entradas"])
                st.write("**Resultados:**", item["resultados"])
                if st.button("🗑️ Quitar del reporte", key=f"del_item_{i}"):
                    reporte.eliminar_item(st, i)
                    st.rerun()

    # -----------------------------------------------------------------
    # 4. Diagnóstico nuevo (texto libre del ingeniero)
    # -----------------------------------------------------------------
    st.markdown("---")
    st.subheader("4. Diagnóstico nuevo")
    if "diagnostico_nuevo" not in st.session_state:
        st.session_state["diagnostico_nuevo"] = ""
    diagnostico_nuevo = st.text_area(
        "Escribí acá el diagnóstico / conclusión del ingeniero sobre estos resultados",
        key="diagnostico_nuevo",
        height=140,
        placeholder="Ej: Pozo horizontal G-X, CSG 7\" TUB 3-1/2\". Se observa Tciclo=1350 vs flujo estable (OK). "
                    "Válvula opera dentro de rango, se recomienda verificar calibración en próxima intervención...",
    )

    # -----------------------------------------------------------------
    # 5. Vista previa del reporte (antes de exportar a PDF)
    # -----------------------------------------------------------------
    st.markdown("---")
    st.subheader("5. Vista previa del reporte")
    st.caption("Así va a quedar el reporte. Revisalo y, si falta algo, volvé a las secciones de arriba antes de generar el PDF.")

    datos_basicos = st.session_state["datos_basicos"]

    preview_html = f"""
    <div style="border:2px solid #8B0000;border-radius:8px;padding:20px 25px;background:white;">
      <div style="background:#8B0000;color:white;padding:8px 16px;border-radius:4px;text-align:center;">
        <b style="font-size:18px;font-style:italic;">INTER 1.1</b>
      </div>
      <div style="display:flex;justify-content:space-between;margin-top:14px;">
        <span><b>POZO:</b> {pozo or '-'}</span>
        <span><b>FECHA:</b> {fecha.strftime('%d/%m/%Y')}</span>
        <span><b>Ingeniero:</b> {ingeniero or '-'}</span>
      </div>
      <hr>
      <b style="color:#8B0000;">DATOS BÁSICOS</b>
      <table style="width:100%;font-size:14px;margin-top:6px;">
        <tr>
          <td><b>Qb (MBND):</b> {qb or '-'}</td>
          <td><b>PYac:</b> {pyac or '-'}</td>
          <td><b>LONG LG:</b> {long_lg or '-'}</td>
        </tr>
        <tr>
          <td><b>DIAM. CSG:</b> {diam_csg or '-'}</td>
          <td><b>THP:</b> {thp or '-'}</td>
          <td><b>ID LG:</b> {id_lg or '-'}</td>
        </tr>
        <tr>
          <td><b>DIAM. TUB.:</b> {diam_tub or '-'}</td>
          <td><b>Pcso:</b> {pcso or '-'}</td>
          <td><b>ID CSG:</b> {id_csg or '-'}</td>
        </tr>
        <tr>
          <td><b>%AYS:</b> {ays or '-'}</td>
          <td><b>Pcsc:</b> {pcsc or '-'}</td>
          <td><b>OD TUBERIA:</b> {od_tuberia or '-'}</td>
        </tr>
        <tr>
          <td><b>°API:</b> {api_ or '-'}</td>
          <td><b>Tciclo:</b> {tciclo or '-'}</td>
          <td></td>
        </tr>
        <tr>
          <td><b>PROF DE LA VLAG:</b> {prof_vlag or '-'}</td>
          <td><b>QGL:</b> {qgl or '-'}</td>
          <td></td>
        </tr>
        <tr>
          <td><b>PROF DEL TOPE:</b> {prof_tope or '-'}</td>
          <td><b>Gg:</b> {gg_basico or '-'}</td>
          <td></td>
        </tr>
      </table>
      <hr>
      <b style="color:#8B0000;">RESULTADOS</b>
    """

    if items:
        for item in items:
            resultados_txt = "  |  ".join(
                f"{k}={v:,.4f}" if isinstance(v, float) else f"{k}={v}"
                for k, v in item["resultados"].items()
            )
            preview_html += (
                f"<div style='margin-top:8px;'><b>{item['modulo']}</b><br>"
                f"<span style='font-size:13px;color:#333;'>{resultados_txt}</span></div>"
            )
    else:
        preview_html += "<p style='color:#888;'><i>Sin resultados agregados todavía.</i></p>"

    diagnostico_html = (diagnostico_nuevo or "-").replace("\n", "<br>")
    preview_html += f"""
      <hr>
      <b style="color:#8B0000;">DIAGNÓSTICO NUEVO</b>
      <p style="margin-top:6px;">{diagnostico_html}</p>
    </div>
    """

    st.markdown(preview_html, unsafe_allow_html=True)

    # -----------------------------------------------------------------
    # 6. Generar / descargar PDF
    # -----------------------------------------------------------------
    st.markdown("---")
    if st.button("📥 Generar PDF del reporte", type="primary"):
        try:
            pdf_bytes = reporte.generar_pdf(
                pozo, ingeniero, fecha,
                st.session_state.get("reporte_items", []),
                [],
                datos_basicos=datos_basicos,
                diagnostico_nuevo=diagnostico_nuevo,
            )
            st.session_state["pdf_generado"] = pdf_bytes
            nombre_guardado = guardar_reporte_en_repositorio(pdf_bytes, pozo, fecha)
            st.success(
                f"¡PDF generado y guardado en el Repositorio de Reportes como '{nombre_guardado}'! "
                "Usá el botón de abajo para descargarlo también ahora."
            )
        except Exception as e:
            st.error(f"No se pudo generar el PDF: {e}")
            st.exception(e)

    if "pdf_generado" in st.session_state:
        st.download_button(
            "⬇️ Descargar reporte en PDF",
            data=st.session_state["pdf_generado"],
            file_name=f"reporte_gaslift_{pozo or 'pozo'}_{fecha}.pdf",
            mime="application/pdf",
        )


# ---------------------------------------------------------------------------
# Enrutamiento principal
# ---------------------------------------------------------------------------
pagina = st.session_state["pagina"]

if pagina == "portada":
    mostrar_portada()
elif pagina == "calculadora":
    mostrar_calculadora()
elif pagina == "reporte":
    mostrar_reporte()
elif pagina == "repositorio":
    mostrar_repositorio()
