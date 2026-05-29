# AGENTS.md

## Run

```bash
streamlit run app.py
```

No install step — dependencies (`streamlit`, `pandas`, `plotly`) are pre-installed globally.

## App structure

Single-file Streamlit app at `app.py`. No tests, no build, no CI, no config files.

- State is kept in `st.session_state.movimientos` (list of dicts). Lost on page reload.
- External styling via `st.markdown` with inline CSS (no CSS files).
- Charts: `plotly.express` — `px.pie` and `px.bar`.

## Key conventions

- Spanish UI (labels, messages, categories).
- Data fields: `Descripción`, `Monto` (float), `Fecha` (date), `Categoría`, `Tipo` (Ingreso/Gasto).
- Income sum check uses `df["Tipo"] == "Ingreso"` (not "Ingresos").
- Export CSV encoding: `utf-8`.
