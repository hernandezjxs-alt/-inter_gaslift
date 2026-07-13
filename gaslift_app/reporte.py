"""
Módulo de reporte: acumula los resultados de los cálculos realizados
durante la sesión y genera un reporte en PDF descargable.

Usa la fuente DejaVu Sans (incluida en fonts/) en vez de la fuente básica
Helvetica, porque Helvetica sólo soporta el set de caracteres Latin-1 y
falla con acentos "raros", comillas curvas, guiones largos (—), etc. que
son comunes al escribir diagnósticos técnicos en español.
"""

from datetime import date
from pathlib import Path

from fpdf import FPDF

FONTS_DIR = Path(__file__).parent / "fonts"


def inicializar_reporte(st):
    if "reporte_items" not in st.session_state:
        st.session_state["reporte_items"] = []


def agregar_item(st, modulo: str, entradas: dict, resultados: dict):
    inicializar_reporte(st)
    st.session_state["reporte_items"].append(
        {"modulo": modulo, "entradas": entradas, "resultados": resultados}
    )


def eliminar_item(st, indice: int):
    if 0 <= indice < len(st.session_state.get("reporte_items", [])):
        st.session_state["reporte_items"].pop(indice)


class ReportePDF(FPDF):
    """PDF con fuente Unicode DejaVu registrada, o Helvetica como respaldo
    si por algún motivo los archivos .ttf no están disponibles."""

    FUENTE = "helvetica"  # se sobreescribe a "DejaVu" si logra cargar la TTF

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._cargar_fuente_unicode()

    def _cargar_fuente_unicode(self):
        regular = FONTS_DIR / "DejaVuSans.ttf"
        bold = FONTS_DIR / "DejaVuSans-Bold.ttf"
        italic = FONTS_DIR / "DejaVuSans-Oblique.ttf"
        try:
            if regular.exists():
                self.add_font("DejaVu", "", str(regular))
                if bold.exists():
                    self.add_font("DejaVu", "B", str(bold))
                else:
                    self.add_font("DejaVu", "B", str(regular))
                if italic.exists():
                    self.add_font("DejaVu", "I", str(italic))
                else:
                    self.add_font("DejaVu", "I", str(regular))
                self.add_font("DejaVu", "BI", str(bold if bold.exists() else regular))
                ReportePDF.FUENTE = "DejaVu"
        except Exception:
            # Si algo falla al registrar la fuente, seguimos con helvetica
            # (funciona para texto sin caracteres especiales).
            ReportePDF.FUENTE = "helvetica"

    def header(self):
        self.set_fill_color(139, 0, 0)  # rojo oscuro, como la portada
        self.rect(0, 0, self.w, 22, style="F")
        self.set_text_color(255, 255, 255)
        self.set_font(self.FUENTE, "B", 16)
        self.set_xy(10, 4)
        self.cell(0, 10, "INTER 1.1 - Reporte de Diagnostico Gas Lift", ln=1)
        self.set_text_color(0, 0, 0)
        self.ln(6)

    def footer(self):
        self.set_y(-15)
        self.set_font(self.FUENTE, "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f"Pagina {self.page_no()}", align="C")


def _texto_seguro(valor) -> str:
    """Convierte cualquier valor a string, sin romper si viene None."""
    if valor is None:
        return "-"
    texto = str(valor).strip()
    return texto if texto else "-"


def generar_pdf(pozo: str, ingeniero: str, fecha: date,
                 items: list, imagenes: list = None,
                 datos_basicos: dict = None, diagnostico_nuevo: str = "") -> bytes:
    """El parámetro 'imagenes' se mantiene por compatibilidad de firma
    (para no romper llamadas viejas) pero ya no se usa: el reporte no
    incluye imágenes."""
    datos_basicos = datos_basicos or {}

    pdf = ReportePDF(format="A4")
    fuente = pdf.FUENTE
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    # --- Encabezado: Pozo / Fecha / Ingeniero ---------------------------
    pdf.set_font(fuente, "B", 11)
    pdf.cell(0, 7, f"POZO: {_texto_seguro(pozo)}", ln=1)
    pdf.cell(0, 7, f"FECHA: {fecha.strftime('%d/%m/%Y')}", ln=1)
    pdf.cell(0, 7, f"Ingeniero responsable: {_texto_seguro(ingeniero)}", ln=1)
    pdf.ln(3)

    # --- Datos básicos (igual a la hoja REPORTE del Excel original) ----
    pdf.set_font(fuente, "B", 12)
    pdf.set_fill_color(139, 0, 0)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 7, "DATOS BASICOS", ln=1, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(1)

    filas_datos_basicos = [
        ("Qb (MBND)", "PYac", "LONG LG"),
        ("DIAM. CSG", "THP", "ID LG"),
        ("DIAM. TUB.", "Pcso", "ID CSG"),
        ("%AYS", "Pcsc", "OD TUBERIA"),
        ("°API", "Tciclo", None),
        ("PROF DE LA VLAG", "QGL", None),
        ("PROF DEL TOPE", "Gg", None),
    ]
    pdf.set_font(fuente, "", 10)
    col_w = pdf.epw / 3
    for izq, medio, der in filas_datos_basicos:
        pdf.cell(col_w, 6, f"{izq}: {_texto_seguro(datos_basicos.get(izq))}")
        pdf.cell(col_w, 6, f"{medio}: {_texto_seguro(datos_basicos.get(medio))}")
        if der:
            pdf.cell(col_w, 6, f"{der}: {_texto_seguro(datos_basicos.get(der))}")
        pdf.ln(6)
    pdf.ln(3)

    # --- Resultados de cálculos ------------------------------------------
    pdf.set_font(fuente, "B", 12)
    pdf.set_fill_color(139, 0, 0)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 7, "RESULTADOS", ln=1, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(1)

    if items:
        for i, item in enumerate(items, start=1):
            pdf.set_font(fuente, "B", 11)
            pdf.set_fill_color(230, 230, 230)
            pdf.cell(0, 7, _texto_seguro(f"{i}. {item['modulo']}"), ln=1, fill=True)

            pdf.set_font(fuente, "I", 10)
            pdf.cell(0, 6, "Datos de entrada:", ln=1)
            pdf.set_font(fuente, "", 10)
            entradas_txt = "   ".join(
                f"{k}={v}" for k, v in item["entradas"].items()
            )
            pdf.multi_cell(0, 5, _texto_seguro(entradas_txt))

            pdf.set_font(fuente, "I", 10)
            pdf.cell(0, 6, "Resultados:", ln=1)
            pdf.set_font(fuente, "", 10)
            for k, v in item["resultados"].items():
                valor = f"{v:,.4f}" if isinstance(v, float) else str(v)
                pdf.cell(0, 5, _texto_seguro(f"   {k} = {valor}"), ln=1)
            pdf.ln(3)
    else:
        pdf.set_font(fuente, "I", 11)
        pdf.cell(0, 7, "No se agregaron resultados de calculos a este reporte.", ln=1)
        pdf.ln(3)

    # --- Diagnóstico nuevo -------------------------------------------------
    pdf.set_font(fuente, "B", 12)
    pdf.set_fill_color(139, 0, 0)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 7, "DIAGNOSTICO NUEVO", ln=1, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(1)
    pdf.set_font(fuente, "", 10)
    pdf.multi_cell(0, 5, _texto_seguro(diagnostico_nuevo))
    pdf.ln(3)

    return bytes(pdf.output())
