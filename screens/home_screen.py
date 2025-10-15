import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import altair as alt


def show_home_screen():
        
    # --- CONFIGURACIÓN BÁSICA ---
    st.set_page_config(page_title="Evolución de Developer Fees", layout="wide")
    st.title("📈 Evolución de Developer Fees")

    # --- CONEXIÓN A LA BASE DE DATOS ---
    db_url = "postgresql://postgres:rXEEYSzJWhtNSnlGxOFfiFTqsKJixqTs@switchback.proxy.rlwy.net:21276/railway"
    table_name = "bridge_transactions_report"

    @st.cache_data(ttl=36000)
    def load_data():
        engine = create_engine(db_url)
        query = f"""
            SELECT updated_at, developer_fee, destination_amount
            FROM {table_name}
            WHERE developer_fee IS NOT NULL
            AND destination_amount IS NOT NULL
        """
        df = pd.read_sql(query, engine)
        df["updated_at"] = pd.to_datetime(df["updated_at"])
        return df

    df = load_data()
    total_fee = df["developer_fee"].sum()
    total_destination = df["destination_amount"].sum()

    if df.empty:
        st.warning("No se encontraron datos en la tabla especificada.")
        st.stop()

    # --- SELECCIONADOR DE PERIODO ---
    period = st.radio("Periodo de visualización:", ["Diario", "Semanal"], horizontal=True)

    # --- AGRUPACIÓN POR PERIODO PARA developer_fee ---
    if period == "Diario":
        df_fee = df.groupby(df["updated_at"].dt.date)["developer_fee"].sum().reset_index()
        df_fee.rename(columns={"updated_at": "date", "developer_fee": "total_fee"}, inplace=True)

        df_dest = df.groupby(df["updated_at"].dt.date)["destination_amount"].sum().reset_index()
        df_dest.rename(columns={"updated_at": "date", "destination_amount": "total_dest"}, inplace=True)
    else:
        df["week"] = df["updated_at"].dt.to_period("W").apply(lambda r: r.start_time)
        df_fee = df.groupby("week")["developer_fee"].sum().reset_index()
        df_fee.rename(columns={"week": "date", "developer_fee": "total_fee"}, inplace=True)

        df_dest = df.groupby("week")["destination_amount"].sum().reset_index()
        df_dest.rename(columns={"week": "date", "destination_amount": "total_dest"}, inplace=True)

    # --- LAYOUT EN DOS COLUMNAS ---
    col1, col2 = st.columns([3, 1], gap="large")

    # --- GRÁFICO DE DEVELOPER FEE ---
    with col1:
        chart_fee = (
            alt.Chart(df_fee)
            .mark_bar()
            .encode(
                x=alt.X("date:T", title="Fecha"),
                y=alt.Y("total_fee:Q", title="Suma de Developer Fee"),
                tooltip=[
                    alt.Tooltip("date:T", title="Fecha"),
                    alt.Tooltip("total_fee:Q", title="Total Fee", format=".2f")
                ]
            )
            .properties(width=900, height=450)
        )
        st.altair_chart(chart_fee)

        # --- NUEVO GRÁFICO: DESTINATION AMOUNT ---
        st.markdown("### 💸 Evolución de Destination Amount")
        chart_dest = (
            alt.Chart(df_dest)
            .mark_bar(color="#2E86DE")
            .encode(
                x=alt.X("date:T", title="Fecha"),
                y=alt.Y("total_dest:Q", title="Suma de Destination Amount"),
                tooltip=[
                    alt.Tooltip("date:T", title="Fecha"),
                    alt.Tooltip("total_dest:Q", title="Total Destination", format=".2f")
                ]
            )
            .properties(width=900, height=450)
        )
        st.altair_chart(chart_dest)

    # --- PANEL DE RESUMEN ---
    with col2:
        st.markdown("### 💰 Total Developer Fees")
        st.metric(label="Suma total del período", value=f"${total_fee:,.2f}")
        st.markdown("---")
        st.markdown("### 💵 Total Destination Amount")
        st.metric(label="Suma total del período", value=f"${total_destination:,.2f}")
        st.markdown("---")
        st.markdown(f"**Periodo actual:** {period}")
