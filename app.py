# app.py
import streamlit as st
import pandas as pd
import sqlite3
from io import StringIO
import datetime
import os
import numpy as np

st.set_page_config(page_title="Kite for Life - Avaliação de Desempenho", layout="wide")
st.title("Kite for Life — Avaliação de Desempenho")

DB_PATH = "evaluations.db"

# Inicializa DB
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
c = conn.cursor()
c.execute(
    """
    CREATE TABLE IF NOT EXISTS evaluations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        projeto TEXT,
        nome TEXT,
        cargo TEXT,
        data TEXT,
        forca REAL,
        velocidade REAL,
        flexibilidade REAL,
        comando REAL,
        controle REAL,
        contra_vento REAL,
        nota_media REAL,
        comentarios TEXT
    )
    """
)
conn.commit()

# Helper: map possible column names in uploaded CSV to DB columns
def map_row_to_criteria(row):
    def pick(*names):
        for n in names:
            if n in row and pd.notna(row[n]):
                return row[n]
        return None

    projeto = pick("projeto", "PROJETO", "Projeto") or "KITE FOR LIFE"
    nome = pick("nome", "Nome", "NOME") or ""
    cargo = pick("cargo", "Cargo", "CARGO") or ""
    data = pick("data", "Data", "DATA") or ""
    comentarios = pick("comentarios", "Comentários", "Comentarios", "COMENTARIOS") or ""

    # criteria: try variants with/without accent and different capitalizations
    forca = pick("força", "forca", "Força", "Forca", "FORÇA", "FORCA")
    velocidade = pick("velocidade", "Velocidade", "VELOCIDADE")
    flexibilidade = pick("flexibilidade", "Flexibilidade", "FLEXIBILIDADE")
    comando = pick("comando", "Comando", "COMANDO")
    controle = pick("controle", "Controle", "CONTROLE", "conrole", "Conrole")  # include common typo
    contra_vento = pick("contra vento", "contra_vento", "contra-vento", "Contra vento", "Contra_Vento", "CONTRA_VENTO")

    # try to coerce to float, else None
    def to_float(x):
        try:
            return float(x)
        except:
            return None

    return {
        "projeto": projeto,
        "nome": nome,
        "cargo": cargo,
        "data": data,
        "forca": to_float(forca),
        "velocidade": to_float(velocidade),
        "flexibilidade": to_float(flexibilidade),
        "comando": to_float(comando),
        "controle": to_float(controle),
        "contra_vento": to_float(contra_vento),
        "comentarios": comentarios,
    }

# Sidebar: Upload CSV
st.sidebar.header("Importar / Exportar")
uploaded_file = st.sidebar.file_uploader("Faça upload de um arquivo CSV", type=["csv"])

if uploaded_file:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.sidebar.error(f"Erro ao ler CSV: {e}")
        df = None

    if df is not None:
        st.sidebar.markdown("Visualizar e editar CSV")
        edited = st.experimental_data_editor(df, num_rows="dynamic")
        if st.sidebar.button("Salvar CSV editado (local)"):
            edited.to_csv("uploaded_saved.csv", index=False)
            st.sidebar.success("CSV salvo como uploaded_saved.csv")
        if st.sidebar.button("Importar linhas do CSV para o banco de avaliações"):
            count = 0
            for _, row in edited.iterrows():
                mapped = map_row_to_criteria(row)
                # compute nota_media if at least one criterion present
                criteria_vals = [
                    mapped["forca"], mapped["velocidade"], mapped["flexibilidade"],
                    mapped["comando"], mapped["controle"], mapped["contra_vento"]
                ]
                # consider only non-None values for mean; if none, set nota_media None
                valid = [v for v in criteria_vals if v is not None]
                nota_media = float(np.mean(valid)) if len(valid) > 0 else None
                try:
                    c.execute(
                        """
                        INSERT INTO evaluations
                        (projeto, nome, cargo, data, forca, velocidade, flexibilidade, comando, controle, contra_vento, nota_media, comentarios)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            mapped["projeto"], mapped["nome"], mapped["cargo"], mapped["data"],
                            mapped["forca"], mapped["velocidade"], mapped["flexibilidade"],
                            mapped["comando"], mapped["controle"], mapped["contra_vento"],
                            nota_media, mapped["comentarios"]
                        ),
                    )
                    count += 1
                except Exception as e:
                    st.warning(f"Não foi possível importar linha: {e}")
            conn.commit()
            st.sidebar.success(f"{count} linhas importadas para o banco de avaliações.")

# Formulário para adicionar nova avaliação com critérios
st.header("Adicionar nova avaliação")
with st.form("add_eval"):
    col1, col2, col3 = st.columns(3)
    projeto = col1.text_input("Projeto", value="KITE FOR LIFE")
    nome = col2.text_input("Nome do avaliado")
    cargo = col3.text_input("Cargo")
    col4, col5 = st.columns(2)
    data_av = col4.date_input("Data", value=datetime.date.today())

    st.markdown("### Notas por critério (0-100)")
    c1, c2, c3 = st.columns(3)
    forca = c1.slider("Força", min_value=0.0, max_value=100.0, value=50.0, step=0.5)
    velocidade = c2.slider("Velocidade", min_value=0.0, max_value=100.0, value=50.0, step=0.5)
    flexibilidade = c3.slider("Flexibilidade", min_value=0.0, max_value=100.0, value=50.0, step=0.5)
    c4, c5, c6 = st.columns(3)
    comando = c4.slider("Comando", min_value=0.0, max_value=100.0, value=50.0, step=0.5)
    controle = c5.slider("Controle", min_value=0.0, max_value=100.0, value=50.0, step=0.5)
    contra_vento = c6.slider("Contra vento", min_value=0.0, max_value=100.0, value=50.0, step=0.5)

    comentarios = st.text_area("Comentários", height=100)
    submitted = st.form_submit_button("Salvar avaliação")

if submitted:
    nota_media = float(np.mean([forca, velocidade, flexibilidade, comando, controle, contra_vento]))
    c.execute(
        """
        INSERT INTO evaluations
        (projeto, nome, cargo, data, forca, velocidade, flexibilidade, comando, controle, contra_vento, nota_media, comentarios)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (projeto, nome, cargo, data_av.isoformat(), float(forca), float(velocidade), float(flexibilidade),
         float(comando), float(controle), float(contra_vento), nota_media, comentarios),
    )
    conn.commit()
    st.success("Avaliação salva com sucesso.")

# Mostrar avaliações existentes
st.header("Avaliações registradas")
df_db = pd.read_sql_query("SELECT * FROM evaluations ORDER BY id DESC", conn)
st.dataframe(df_db)

# Estatísticas básicas
st.header("Resumo")
if not df_db.empty:
    # global metrics
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("Número de avaliações", len(df_db))
        st.metric("Média das notas (nota_media)", round(df_db["nota_media"].astype(float).mean(), 2))
        st.write("Média por critério (global)")
        criteria = ["forca", "velocidade", "flexibilidade", "comando", "controle", "contra_vento"]
        mean_criteria = {c: round(df_db[c].astype(float).mean(), 2) for c in criteria}
        st.table(pd.DataFrame.from_dict(mean_criteria, orient="index", columns=["média"]).reset_index().rename(columns={"index":"critério"}))
    with col_b:
        st.write("Média por cargo (nota_media)")
        mean_by_cargo = df_db.groupby("cargo")["nota_media"].mean().reset_index().sort_values("nota_media", ascending=False)
        st.table(mean_by_cargo)

    st.write("Médias por cargo e por critério")
    by_cargo = df_db.groupby("cargo")[["forca","velocidade","flexibilidade","comando","controle","contra_vento","nota_media"]].mean().reset_index()
    st.dataframe(by_cargo)
else:
    st.info("Nenhuma avaliação registrada ainda.")

# Exportar banco para CSV
st.header("Exportar dados")
csv_export = df_db.to_csv(index=False)
st.download_button("Baixar todas as avaliações (CSV)", data=csv_export, file_name="avaliacoes_kite_for_life.csv", mime="text/csv")

# Botão para resetar DB (cuidado)
if st.button("Resetar banco (apagar todas avaliações)"):
    c.execute("DROP TABLE IF EXISTS evaluations")
    conn.commit()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            projeto TEXT,
            nome TEXT,
            cargo TEXT,
            data TEXT,
            forca REAL,
            velocidade REAL,
            flexibilidade REAL,
            comando REAL,
            controle REAL,
            contra_vento REAL,
            nota_media REAL,
            comentarios TEXT
        )
        """
    )
    conn.commit()
    st.warning("Banco reiniciado. Todas as avaliações apagadas.")