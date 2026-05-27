import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

st.set_page_config(
    page_title="Mi FinanzApp",
    page_icon="💸",
    layout="wide"
)

# ---------- ESTILOS ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #eef7f1, #f8fbff);
}
.card {
    background: white;
    padding: 22px;
    border-radius: 18px;
    box-shadow: 0 6px 18px rgba(0,0,0,0.06);
    text-align: center;
}
.card h3 {
    margin: 0;
    color: #666;
    font-size: 15px;
}
.card h2 {
    margin-top: 8px;
    font-size: 28px;
}
.title-box {
    background: linear-gradient(135deg, #0f5132, #198754);
    color: white;
    padding: 28px;
    border-radius: 22px;
    margin-bottom: 25px;
}
</style>
""", unsafe_allow_html=True)

# ---------- DATOS ----------
categorias = ["Comida", "Transporte", "Hogar", "Ingresos", "Ocio", "Otros"]

if "movimientos" not in st.session_state:
    st.session_state.movimientos = [
        {"Descripción": "Sueldo", "Monto": 2500, "Fecha": date(2026, 5, 1), "Categoría": "Ingresos", "Tipo": "Ingreso"},
        {"Descripción": "Arriendo", "Monto": 800, "Fecha": date(2026, 5, 3), "Categoría": "Hogar", "Tipo": "Gasto"},
        {"Descripción": "Mercado", "Monto": 180, "Fecha": date(2026, 5, 5), "Categoría": "Comida", "Tipo": "Gasto"},
        {"Descripción": "Transporte", "Monto": 60, "Fecha": date(2026, 5, 7), "Categoría": "Transporte", "Tipo": "Gasto"},
    ]

# ---------- SIDEBAR ----------
with st.sidebar:
    st.header("➕ Nuevo movimiento")

    with st.form("form_movimiento"):
        descripcion = st.text_input("Descripción", placeholder="Ej: Almuerzo, sueldo, arriendo...")
        monto = st.number_input("Monto", min_value=0.0, step=1000.0)
        fecha = st.date_input("Fecha", value=date.today())
        categoria = st.selectbox("Categoría", categorias)
        tipo = st.radio("Tipo", ["Ingreso", "Gasto"], horizontal=True)

        guardar = st.form_submit_button("Guardar movimiento", use_container_width=True)

    if guardar:
        if descripcion.strip() == "":
            st.warning("Escribe una descripción.")
        elif monto <= 0:
            st.warning("El monto debe ser mayor a cero.")
        else:
            st.session_state.movimientos.append({
                "Descripción": descripcion,
                "Monto": monto,
                "Fecha": fecha,
                "Categoría": categoria,
                "Tipo": tipo
            })
            st.success("Movimiento guardado.")
            st.rerun()

    st.divider()

    if st.button("🧹 Borrar todo", use_container_width=True):
        st.session_state.movimientos = []
        st.rerun()

# ---------- HEADER ----------
st.markdown("""
<div class="title-box">
    <h1>💸 Mi FinanzApp</h1>
    <p>Controla tus ingresos, gastos y hábitos financieros de forma simple y visual.</p>
</div>
""", unsafe_allow_html=True)

df = pd.DataFrame(st.session_state.movimientos)

if df.empty:
    st.info("Aún no tienes movimientos. Agrega el primero desde el panel lateral.")
    st.stop()

# ---------- RESUMEN ----------
ingresos = df[df["Tipo"] == "Ingreso"]["Monto"].sum()
gastos = df[df["Tipo"] == "Gasto"]["Monto"].sum()
balance = ingresos - gastos
ahorro = (balance / ingresos * 100) if ingresos > 0 else 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"<div class='card'><h3>Ingresos</h3><h2 style='color:#198754'>${ingresos:,.0f}</h2></div>", unsafe_allow_html=True)

with col2:
    st.markdown(f"<div class='card'><h3>Gastos</h3><h2 style='color:#dc3545'>${gastos:,.0f}</h2></div>", unsafe_allow_html=True)

with col3:
    color = "#198754" if balance >= 0 else "#dc3545"
    st.markdown(f"<div class='card'><h3>Balance</h3><h2 style='color:{color}'>${balance:,.0f}</h2></div>", unsafe_allow_html=True)

with col4:
    st.markdown(f"<div class='card'><h3>Ahorro</h3><h2 style='color:#0d6efd'>{ahorro:.1f}%</h2></div>", unsafe_allow_html=True)

st.write("")

# ---------- MENSAJE HUMANO ----------
if balance < 0:
    st.error("⚠️ Estás gastando más de lo que ingresas. Revisa tus gastos principales.")
elif ahorro < 10:
    st.warning("🟡 Vas bien, pero podrías ahorrar un poco más.")
elif ahorro < 25:
    st.info("🔵 Buen trabajo. Tus finanzas van por buen camino.")
else:
    st.success("🟢 Excelente. Tienes una muy buena tasa de ahorro.")

# ---------- PESTAÑAS ----------
tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "📋 Movimientos", "🔎 Filtros"])

with tab1:
    col_g1, col_g2 = st.columns(2)

    gastos_df = df[df["Tipo"] == "Gasto"]

    with col_g1:
        st.subheader("Gastos por categoría")

        if not gastos_df.empty:
            gastos_cat = gastos_df.groupby("Categoría")["Monto"].sum().reset_index()

            fig = px.pie(
                gastos_cat,
                names="Categoría",
                values="Monto",
                hole=0.45,
                title="Distribución de gastos"
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay gastos registrados.")

    with col_g2:
        st.subheader("Ingresos vs Gastos")

        resumen = pd.DataFrame({
            "Tipo": ["Ingresos", "Gastos"],
            "Monto": [ingresos, gastos]
        })

        fig = px.bar(
            resumen,
            x="Tipo",
            y="Monto",
            text="Monto",
            title="Comparación general"
        )

        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Tus movimientos")

    df_mostrar = df.copy()
    df_mostrar["Fecha"] = pd.to_datetime(df_mostrar["Fecha"]).dt.strftime("%d/%m/%Y")
    df_mostrar["Monto"] = df_mostrar["Monto"].apply(lambda x: f"${x:,.0f}")

    st.dataframe(df_mostrar, use_container_width=True, hide_index=True)

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Descargar movimientos",
        data=csv,
        file_name="mis_finanzas.csv",
        mime="text/csv",
        use_container_width=True
    )

with tab3:
    st.subheader("Filtrar movimientos")

    colf1, colf2 = st.columns(2)

    with colf1:
        filtro_tipo = st.selectbox("Tipo", ["Todos", "Ingreso", "Gasto"])

    with colf2:
        filtro_categoria = st.selectbox("Categoría", ["Todas"] + categorias)

    filtrado = df.copy()

    if filtro_tipo != "Todos":
        filtrado = filtrado[filtrado["Tipo"] == filtro_tipo]

    if filtro_categoria != "Todas":
        filtrado = filtrado[filtrado["Categoría"] == filtro_categoria]

    st.write(f"Resultados encontrados: **{len(filtrado)}**")
    st.dataframe(filtrado, use_container_width=True, hide_index=True)