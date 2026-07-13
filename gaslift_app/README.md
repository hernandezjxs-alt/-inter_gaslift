# Calculadora de Gas Lift (Python + Streamlit)

Conversión de la aplicación Excel/VBA `INTER_1_1_def.xls` a una app web en
Python, lista para publicarse en **Google Cloud Run**.

## Contenido

- `calculos.py` — toda la lógica de cálculo, traducida 1:1 de las macros VBA
  originales (Hojas, Módulos y UserForms).
- `auth.py` — módulo de login (usuario/contraseña) que se exige antes de
  entrar a la app. La pantalla de login muestra imágenes de referencia a
  los costados del formulario.
- `reporte.py` — acumula los resultados de los cálculos y las imágenes
  adjuntas durante la sesión, y genera un reporte en PDF. Usa la fuente
  Unicode DejaVu Sans (carpeta `fonts/`) en vez de la fuente básica del
  PDF, para que tildes, "ñ", "°", comillas curvas y guiones largos no
  rompan la generación del PDF.
- `app.py` — interfaz web en Streamlit con:
  - **Login** (usuario/contraseña), con imágenes a los costados.
  - **Portada** con el mismo estilo del Excel original ("INTER 1.1",
    fondo rojo, créditos, botones "MODULO POZO" / "CALCULOS ESPECIFICOS"),
    más imágenes de referencia y un botón a la Galería técnica.
  - 7 módulos de cálculo:
    1. Tiempo de Ciclo Óptimo (TC)
    2. Índice de Productividad (IP) por ciclo
    3. Presiones de válvula (PCVC / PCVO)
    4. Volumen de gas de compresión requerido (VGC)
    5. Volumen total de gas (VGS)
    6. Presión de prueba (PT) y diagnóstico rápido de válvula
    7. Calibración de válvula (resorte / fuelle / verificación de R de diseño)
  - **Galería técnica**: todas las fotos y diagramas de válvulas juntos.
  - **Reporte**: sigue el mismo formato que la hoja "REPORTE" del libro
    Excel original, con 7 secciones:
    1. Encabezado (Pozo, Fecha, Ingeniero)
    2. Datos básicos (Qb, PYac, diámetros de csg/tubería, %AyS, API,
       presiones Pcso/Pcsc, Tciclo, profundidades de válvula/perforaciones, Gg, etc.)
    3. Resultados (cada cálculo agregado con el botón "➕ Agregar este
       resultado al reporte")
    4. Diagnóstico nuevo (campo de texto libre para que el ingeniero
       escriba su conclusión/diagnóstico, igual que en la hoja original)
    5. Imágenes (fotos del pozo, diagramas, etc.)
    6. **Vista previa del reporte**: se muestra formateado en pantalla,
       igual a como va a salir en el PDF, para que el ingeniero revise
       todo antes de exportar
    7. Botón para generar y descargar el PDF final
- `assets/` — imágenes usadas en toda la app (portada, galería, PDF).
- `fonts/` — fuente DejaVu Sans usada por el generador de PDF.
- `Dockerfile` — imagen lista para Cloud Run.
- `requirements.txt` — dependencias (Streamlit, fpdf2, Pillow).

**Importante**: descargá la carpeta completa, incluidas `assets/` y
`fonts/`, y mantené la misma estructura junto a los archivos `.py` — el
código las referencia con rutas relativas a la ubicación real de
`app.py`, así que funciona sin importar desde qué carpeta ejecutes
`streamlit run`.

## Usuarios de acceso

Los usuarios están definidos en `auth.py` (diccionario `USUARIOS`). Por
defecto:

| Usuario     | Contraseña     |
|-------------|----------------|
| jcahuao     | gaslift2026    |
| jhernandez  | gaslift2026    |
| admin       | admin123       |

**Importante**: cambiá estas contraseñas antes de publicar la app (editá
`auth.py`). Es un login básico pensado para controlar el acceso, no un
sistema de seguridad de nivel productivo (no hay hash de contraseñas ni
base de datos de usuarios).

## Probarla en tu computadora

```bash
pip install -r requirements.txt
streamlit run app.py
```

Se abre en `http://localhost:8501`.

## Publicarla en Google Cloud Run

Requisitos: cuenta de Google Cloud con facturación habilitada y `gcloud`
CLI instalado (o usar Cloud Shell desde el navegador, que ya lo trae).

1. **Crear/seleccionar un proyecto** en Google Cloud Console.

2. **Subir el código y desplegar** (desde la carpeta del proyecto):

```bash
gcloud auth login
gcloud config set project TU_PROYECTO_ID

gcloud run deploy calculadora-gaslift \
  --source . \
  --region southamerica-east1 \
  --allow-unauthenticated
```

Este comando construye la imagen Docker automáticamente (usando el
`Dockerfile` incluido) y la despliega. Al finalizar te da una URL pública
tipo `https://calculadora-gaslift-xxxxx.a.run.app`.

3. **Costos**: Cloud Run cobra solo por uso real (con capa gratuita
   mensual generosa). Para una app de uso ocasional como esta, el costo
   suele ser prácticamente cero.

### Alternativa gratuita más simple: Streamlit Community Cloud

Si no necesitás que sea específicamente Google Cloud, podés subir este
mismo código a un repositorio de GitHub y publicarlo gratis en
[share.streamlit.io](https://share.streamlit.io) en un par de clics, sin
tarjeta de crédito ni configuración de Docker.

## Estructura de cada cálculo

Cada función en `calculos.py` tiene un docstring explicando qué variables
de entrada espera (mismas unidades que el Excel original: LPC para
presión, MPIE para profundidades en miles de pies, pulgadas para
diámetros, etc.) y devuelve un diccionario con todos los resultados
intermedios, igual que los `MsgBox` del VBA original, para poder auditar
el cálculo paso a paso.
