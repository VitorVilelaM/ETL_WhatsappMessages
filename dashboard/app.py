import sqlite3 
import pandas as pd
import streamlit as st
import matplotlib as plt
import altair as alt


st.set_page_config(page_title="Pelada Analytics", layout="wide")
DB_PATH = '../db/pelada.db'

@st.cache_data
def load_data(query):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(query, conn)
    conn.close()
    return df

st.title("⚽ Dashboard da Pelada")


st.subheader("📅 Histórico de Jogos")
df_games = load_data(""" 
        SELECT data, gols_vermelho, gols_azul, vencedor
        FROM games 
        ORDER BY data DESC             
    """)
st.dataframe(df_games, width='stretch')


gols_tab1, gols_tab2, gols_tab3 = st.tabs(["Artilheiros", "Vitoriosos", "Frequentes"])

with gols_tab1:

    st.subheader("🔥 Top 5 - Artilheiros")

    df_gols= load_data("""
            SELECT nome, gols AS total_gols
            FROM vw_gols_por_jogador 
            LIMIT 5
    """)
    
    chart = alt.Chart(df_gols).mark_bar().encode(
    y=alt.Y("nome:N", sort='-x'),
    x=alt.X("total_gols:Q",axis=alt.Axis(tickMinStep=1))
)

    st.altair_chart(chart, width='stretch')

with gols_tab2:

    st.subheader("🏆 Top 5 - Vitoriosos")

    df_vitorias = load_data("""
                SELECT p.nome, COUNT(*) as vitorias
                from player_game pg
                JOIN games g on g.game_id = pg.game_id
                JOIN players p ON p.player_id  = pg.player_id
                WHERE pg.time = g.vencedor
                GROUP BY p.nome
                ORDER BY vitorias DESC
                LIMIT 5
    """)
    chart = alt.Chart(df_vitorias).mark_bar().encode(
    y=alt.Y("nome:N", sort='-x'),
    x=alt.X("vitorias:Q",axis=alt.Axis(tickMinStep=1))
)

    st.altair_chart(chart, width='stretch')


with gols_tab3:
    st.subheader("✅  Top 5 - Frequentes")

    df_partidas = load_data("""
            SELECT p.nome, COUNT(DISTINCT pg.game_id) AS partidas
            FROM player_game pg
            JOIN players p ON p.player_id = pg.player_id
            GROUP BY p.nome
            ORDER BY partidas DESC
            LIMIT 5
    """)
    chart = alt.Chart(df_partidas).mark_bar().encode(
    y=alt.Y("nome:N", sort='-x'),
    x=alt.X("partidas:Q", axis=alt.Axis(tickMinStep=1))
)

    st.altair_chart(chart, width='stretch')

st.subheader("📋 Estatísticas Completas")

tab1, tab2, tab3 = st.tabs(["Gols", "Partidas", "Vitórias"])

with tab1:
    st.dataframe(load_data(
        """SELECT p.nome, SUM(pg.gols) AS total_gols FROM player_game pg JOIN players p ON p.player_id = pg.player_id GROUP BY p.nome ORDER BY total_gols DESC"""
    ))

with tab2: 
    st.dataframe(load_data(
        """SELECT p.nome, COUNT(DISTINCT pg.game_id) AS partidas FROM player_game pg JOIN players p ON p.player_id = pg.player_id GROUP BY p.nome ORDER BY partidas DESC"""
    ))

with tab3: 
    st.dataframe(load_data(
        """SELECT p.nome, COUNT(*) as vitorias FROM player_game pg JOIN games g ON g.game_id = pg.game_id JOIN players p on p.player_id = pg.player_id WHERE pg.time = g.vencedor GROUP BY p.nome ORDER BY vitorias DESC"""
    ))