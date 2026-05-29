import re
from io import StringIO
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st


# =========================
# CONFIGURACIÓN GENERAL
# =========================

PAGE_TITLE = "FinanzApp"
PAGE_ICON = "💸"

CATEGORIES = ["Comida", "Transporte", "Hogar", "Ingresos", "Ocio", "Salud", "Educación", "Otros"]
TYPES = ["Ingreso", "Gasto"]

REQUIRED_COLUMNS = {"Descripción", "Monto", "Fecha", "Categoría", "Tipo"}

DEFAULT_MOVIMIENTOS = [
    {"Descripción": "Sueldo", "Monto": 2500.0, "Fecha": date(2026, 5, 1), "Categoría": "Ingresos", "Tipo": "Ingreso"},
    {"Descripción": "Arriendo", "Monto": 800.0, "Fecha": date(2026, 5, 3), "Categoría": "Hogar", "Tipo": "Gasto"},
    {"Descripción": "Mercado", "Monto": 180.0, "Fecha": date(2026, 5, 5), "Categoría": "Comida", "Tipo": "Gasto"},
]


# =========================
# FUNCIONES
# =========================

def init_state():
    if "movimientos" not in st.session_state:
        st.session_state.movimientos = DEFAULT_MOVIMIENTOS.copy()


def format_money(value):
    return f"${value:,.2f}"


def normalize_header(value):
    return re.sub(r"\s+", " ", str(value).strip().lower()).replace("\ufeff", "")


def validate_movement(data):
    descripcion = str(data.get("Descripción", "")).strip()
    monto = float(data.get("Monto", 0))
    fecha = data.get("Fecha")
    categoria = str(data.get("Categoría", "")).strip()
    tipo = str(data.get("Tipo", "")).strip()

    if not descripcion:
        raise ValueError("La descripción no puede estar vacía.")

    if monto <= 0:
        raise ValueError("El monto debe ser mayor a 0.")

    if categoria not in CATEGORIES:
        raise ValueError("La categoría no es válida.")

    if tipo not in TYPES:
        raise ValueError("El tipo debe ser Ingreso o Gasto.")

    fecha = pd.to_datetime(fecha, errors="coerce")
    if pd.isna(fecha):
        raise ValueError("La fecha no es válida.")

    return {
        "Descripción": descripcion,
        "Monto": monto,
        "Fecha": fecha.date(),
        "Categoría": categoria,
        "Tipo": tipo,
    }


def load_csv(file):
    content = file.getvalue().decode("utf-8-sig", errors="replace")

    try:
        df = pd.read_csv(StringIO(content), sep=None, engine="python")
    except Exception:
        df = pd.read_csv(StringIO(content))

    headers = {normalize_header(col): col for col in df.columns}
    required = {normalize_header(col): col for col in REQUIRED_COLUMNS}

    missing = [required[col] for col in required if col not in headers]

    if missing:
        return [], f"Faltan columnas: {', '.join(missing)}"

    rename_cols = {headers[col]: required[col] for col in required}
    df = df.rename(columns=rename_cols)

    valid_rows = []
    invalid_rows = 0

    for _, row in df.iterrows():
        try:
            valid_rows.append(validate_movement(row.to_dict()))
        except Exception:
            invalid_rows += 1

    return valid_rows, invalid_rows


def get_dataframe():
    df = pd.DataFrame(st.session_state.movimientos)

    if df.empty:
        return df

    df["Fecha"] = pd.to_datetime(df["Fecha"], errors="coerce")
    df["Monto"] = pd.to_numeric(df["Monto"], errors="coerce").fillna(0)

    return df


def financial_summary(df):
    ingresos = df.loc[df["Tipo"] == "Ingreso", "Monto"].sum()
    gastos = df.loc[df["Tipo"] == "Gasto", "Monto"].sum()
    balance = ingresos - gastos
    ahorro = (balance / ingresos * 100) if ingresos > 0 else 0

    return ingresos, gastos, balance, ahorro


# =========================
# INTERFAZ
# =========================

def sidebar():
    with st.sidebar:
        st.title("💸 FinanzApp")
        st.caption("Control simple de ingresos y gastos")

        st.divider()
        st.subheader("➕ Nuevo movimiento")

        with st.form("movement_form", clear_on_submit=True):
            descripcion = st.text_input("Descripción", placeholder="Ej: Almuerzo, sueldo, arriendo")
            monto = st.number_input("Monto", min_value=0.0, step=1000.0, format="%.2f")
            fecha = st.date_input("Fecha", value=date.today())
            categoria = st.selectbox("Categoría", CATEGORIES)
            tipo = st.radio("Tipo", TYPES, horizontal=True)

            submitted = st.form_submit_button("Guardar", use_container_width=True)

        if submitted:
            try:
                movement = validate_movement({
                    "Descripción": descripcion,
                    "Monto": monto,
                    "Fecha": fecha,
                    "Categoría": categoria,
                    "Tipo": tipo,
                })

                st.session_state.movimientos.append(movement)
                st.success("Movimiento guardado correctamente.")
                st.rerun()

            except ValueError as error:
                st.warning(str(error))

        st.divider()
        st.subheader("📂 Importar CSV")

        file = st.file_uploader("Sube tu archivo CSV", type="csv")

        if file:
            result, info = load_csv(file)

            if isinstance(info, str):
                st.error(info)
            elif result:
                st.success(f"{len(result)} movimientos válidos encontrados.")

                if info > 0:
                    st.warning(f"{info} filas fueron omitidas por errores.")

                if st.button("Importar movimientos", use_container_width=True):
                    st.session_state.movimientos.extend(result)
                    st.rerun()
            else:
                st.warning("No se encontraron movimientos válidos.")

        st.divider()

        if st.button("🧹 Borrar todo", use_container_width=True):
            st.session_state.movimientos = []
            st.rerun()


def header():
    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #111827, #16a34a);
            padding: 30px;
            border-radius: 24px;
            color: white;
            margin-bottom: 25px;
        ">
            <h1 style="margin:0;">💸 Finanzas Personales</h1>
            <p style="font-size:18px; margin-top:10px;">
                Controla tus ingresos, gastos, balance y hábitos financieros en un solo lugar.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


def metrics_section(ingresos, gastos, balance, ahorro):
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Ingresos", format_money(ingresos))
    col2.metric("Gastos", format_money(gastos))
    col3.metric("Balance", format_money(balance))
    col4.metric("Ahorro", f"{ahorro:.1f}%")

    if balance < 0:
        st.error("⚠️ Estás gastando más de lo que ingresas.")
    elif ahorro < 10:
        st.warning("🟡 Tu ahorro es bajo. Revisa tus gastos principales.")
    elif ahorro < 25:
        st.info("🔵 Buen manejo financiero. Puedes seguir mejorando.")
    else:
        st.success("🟢 Excelente. Tienes una buena tasa de ahorro.")


def dashboard_tab(df, ingresos, gastos):
    gastos_df = df[df["Tipo"] == "Gasto"]

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Gastos por categoría")

        if gastos_df.empty:
            st.info("No hay gastos registrados.")
        else:
            gastos_cat = gastos_df.groupby("Categoría", as_index=False)["Monto"].sum()
            fig = px.pie(
                gastos_cat,
                names="Categoría",
                values="Monto",
                hole=0.45,
                title="Distribución de gastos"
            )
            st.plotly_chart(fig, use_container_width=True)

    with col2:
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
            title="Comparación financiera"
        )
        fig.update_traces(texttemplate="$%{text:,.2f}", textposition="outside")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Evolución en el tiempo")

    timeline = df.groupby(["Fecha", "Tipo"], as_index=False)["Monto"].sum()

    fig = px.line(
        timeline,
        x="Fecha",
        y="Monto",
        color="Tipo",
        markers=True,
        title="Movimientos por fecha"
    )
    st.plotly_chart(fig, use_container_width=True)


def movements_tab(df):
    st.subheader("📋 Lista de movimientos")

    view_df = df.copy()
    view_df["Fecha"] = view_df["Fecha"].dt.strftime("%d/%m/%Y")
    view_df["Monto"] = view_df["Monto"].apply(format_money)

    st.dataframe(view_df, use_container_width=True, hide_index=True)

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Descargar CSV",
        data=csv,
        file_name="mis_finanzas.csv",
        mime="text/csv",
        use_container_width=True
    )


def filters_tab(df):
    st.subheader("🔎 Filtrar movimientos")

    col1, col2 = st.columns(2)

    with col1:
        selected_type = st.selectbox("Tipo", ["Todos"] + TYPES)

    with col2:
        selected_category = st.selectbox("Categoría", ["Todas"] + CATEGORIES)

    filtered = df.copy()

    if selected_type != "Todos":
        filtered = filtered[filtered["Tipo"] == selected_type]

    if selected_category != "Todas":
        filtered = filtered[filtered["Categoría"] == selected_category]

    st.write(f"Resultados encontrados: **{len(filtered)}**")

    if filtered.empty:
        st.info("No hay movimientos con esos filtros.")
    else:
        st.dataframe(filtered, use_container_width=True, hide_index=True)


def main():
    st.set_page_config(
        page_title=PAGE_TITLE,
        page_icon=PAGE_ICON,
        layout="wide"
    )

    init_state()
    sidebar()
    header()

    df = get_dataframe()

    if df.empty:
        st.info("Aún no tienes movimientos. Agrega el primero desde el panel lateral.")
        return

    ingresos, gastos, balance, ahorro = financial_summary(df)

    metrics_section(ingresos, gastos, balance, ahorro)

    tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "📋 Movimientos", "🔎 Filtros"])

    with tab1:
        dashboard_tab(df, ingresos, gastos)

    with tab2:
        movements_tab(df)

    with tab3:
        filters_tab(df)


if __name__ == "__main__":
    main()