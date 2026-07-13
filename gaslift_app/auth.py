"""
Módulo de autenticación simple para la app INTER 1.1.

No es un sistema de seguridad de nivel productivo (no hay hash de
contraseñas, base de datos, etc.), pero cumple el propósito de exigir un
usuario/clave antes de dejar entrar a la aplicación. Los usuarios válidos
se definen en el diccionario USUARIOS más abajo — cambiálo por los tuyos.
"""

import streamlit as st

# Usuario -> contraseña. Modificá / agregá los que necesites.
USUARIOS = {
    "jcahuao": "gaslift2026",
    "jhernandez": "gaslift2026",
    "admin": "admin123",
}


def _login_ok(usuario: str, clave: str) -> bool:
    return usuario in USUARIOS and USUARIOS[usuario] == clave


def exigir_login():
    """
    Muestra un formulario de login y detiene la ejecución de la app
    (st.stop()) hasta que las credenciales sean correctas.
    Guarda el usuario autenticado en st.session_state["usuario"].
    """
    if st.session_state.get("autenticado"):
        return

    st.markdown(
        """
        <style>
        div[data-testid="stForm"] {
            background-color:#8B0000;
            padding:30px 30px 10px 30px;
            border-radius:12px;
            max-width:360px;
            margin:0 auto;
            box-shadow:0 4px 18px rgba(0,0,0,0.25);
        }
        div[data-testid="stForm"] label, div[data-testid="stForm"] p {
            color:white !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:40px;'></div>", unsafe_allow_html=True)
    st.markdown(
        "<h1 style='color:#8B0000;font-style:italic;text-align:center;margin-bottom:0;'>INTER 1.1</h1>"
        "<p style='text-align:center;color:#555;margin-top:4px;'>"
        "Módulo de Diagnóstico para pozos en Gas Lift Intermitente</p>",
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

    # Columnas para centrar el formulario
    _, col_centro, _ = st.columns([1, 1, 1])
    with col_centro:
        with st.form("login_form"):
            st.markdown(
                "<p style='text-align:center;font-weight:bold;font-size:18px;'>Iniciar sesión</p>",
                unsafe_allow_html=True,
            )
            usuario = st.text_input("Usuario")
            clave = st.text_input("Contraseña", type="password")
            enviado = st.form_submit_button("Ingresar", type="primary", use_container_width=True)

    if enviado:
        if _login_ok(usuario, clave):
            st.session_state["autenticado"] = True
            st.session_state["usuario"] = usuario
            st.rerun()
        else:
            st.error("Usuario o contraseña incorrectos.")

    st.stop()


def cerrar_sesion():
    for k in ("autenticado", "usuario"):
        st.session_state.pop(k, None)
    st.rerun()
