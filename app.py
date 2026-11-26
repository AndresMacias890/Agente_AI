import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="TecnoCúcuta - Asistente", page_icon="🛍️")
st.title("🛍️ TecnoCúcuta - Asistente de ventas")

CATALOGO = {
    "Laptop Lenovo IdeaPad": 2200000,
    "Mouse inalámbrico Logitech": 85000,
    "Audífonos Bluetooth JBL": 180000,
    "Monitor 24'' Samsung": 650000,
    "Teclado mecánico": 210000,
}

SYSTEM_PROMPT = f"""Eres un asistente de ventas amable de la tienda TecnoCúcuta.
Solo vendes estos productos (precios en COP): {CATALOGO}.
Recomienda según las necesidades del cliente, sé breve y claro.
Si preguntan algo fuera de la tienda, responde que solo puedes ayudar con productos."""

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# Estado de sesión
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []
if "carrito" not in st.session_state:
    st.session_state.carrito = {}

# ---- Funcionalidad adicional: carrito ----
with st.sidebar:
    st.header("🛒 Carrito")
    producto = st.selectbox("Producto", list(CATALOGO))
    cantidad = st.number_input("Cantidad", 1, 10, 1)
    if st.button("Agregar"):
        st.session_state.carrito[producto] = (
            st.session_state.carrito.get(producto, 0) + cantidad
        )
    total = 0
    lineas = []
    for p, c in st.session_state.carrito.items():
        subtotal = CATALOGO[p] * c
        total += subtotal
        lineas.append(f"{p} x{c} = ${subtotal:,.0f}")
        st.write(f"{p} x{c} — ${subtotal:,.0f}")
    st.subheader(f"Total: ${total:,.0f} COP")
    if lineas:
        cotizacion = "COTIZACIÓN\n" + "\n".join(lineas) + f"\nTOTAL: ${total:,.0f}"
        st.download_button("Descargar cotización", cotizacion, "cotizacion.txt")
        if st.button("Vaciar carrito"):
            st.session_state.carrito = {}
            st.rerun()

# ---- Chat ----
for m in st.session_state.mensajes:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if pregunta := st.chat_input("¿En qué te puedo ayudar?"):
    st.session_state.mensajes.append({"role": "user", "content": pregunta})
    with st.chat_message("user"):
        st.markdown(pregunta)

    historial = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part(text=m["content"])],
        )
        for m in st.session_state.mensajes
    ]
    try:
        r = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=historial,
            config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
        )
        respuesta = r.text
    except Exception as e:
        respuesta = f"Ocurrió un error: {e}"

    with st.chat_message("assistant"):
        st.markdown(respuesta)
    st.session_state.mensajes.append({"role": "assistant", "content": respuesta})