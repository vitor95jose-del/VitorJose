import streamlit as st
import json
from datetime import datetime, date, timedelta
import os
from streamlit_calendar import calendar

# --- CONFIGURAÇÃO ---
st.set_page_config(page_title="Gêmeo Digital - Rotina", layout="wide")

DB_FILE = "dados_vida_v4.json"

def carregar_dados():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "trabalho": [], "faculdade": [], "academia": [],
        "casa": [], "financas": [], "amor_lazer": [],
        "eventos": []
    }

def salvar_dados(dados):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)

if 'meus_dados' not in st.session_state:
    st.session_state.meus_dados = carregar_dados()

# --- LÓGICA DE TEMPO E COLABORAÇÃO ---
agora = datetime.now()
hora_min = agora.strftime("%H:%M")
dia_semana = agora.weekday()

st.title("🧬 Assistente de Rotina Inteligente")

# --- 1. PAINEL COLABORATIVO DE SAÍDA ---
with st.sidebar:
    st.header("⚡ Ações Rápidas")
    
    # Check de Saída (Manhã)
    if "07:00" <= hora_min <= "08:00":
        st.warning("🚀 **Checklist de Saída:**")
        st.checkbox("Pegou a Marmita?")
        st.checkbox("Carregador do Notebook?")
        st.checkbox("Roupa da Academia?")

    # Lembrete Especial Sábado (Busca Esposa)
    if dia_semana == 5 and "12:50" <= hora_min <= "13:25":
        st.error("🚗 **HORA DE BUSCAR A ESPOSA!**")
        st.write("Saia agora para chegar às 13:20 com tranquilidade.")

    st.divider()
    st.info(f"📅 Hoje: {agora.strftime('%d/%m/%Y')}")

# --- 2. PAINEL DE PENDÊNCIAS (O que ficou para trás) ---
st.subheader("⚠️ Pendências Urgentes")
col_pend, col_prog = st.columns([2, 1])

with col_pend:
    for cat in ["trabalho", "faculdade", "casa"]:
        for item in st.session_state.meus_dados[cat]:
            # Se a tarefa foi criada há mais de 1 dia e não está feita
            data_item = datetime.strptime(item["data_criacao"], "%d/%m/%Y")
            if not item["feita"] and (datetime.now() - data_item).days >= 1:
                st.write(f"🔔 **{cat.upper()}:** {item['tarefa']} (Atrasada!)")

# --- 3. CALENDÁRIO E ABAS ---
with st.expander("📅 VER MINHA AGENDA"):
    eventos_formatados = [{"title": ev["tarefa"], "start": ev["data_evento"], "origem": ev["origem"]} for ev in st.session_state.meus_dados["eventos"]]
    calendar(events=eventos_formatados, options={"initialView": "dayGridMonth"})

tabs = st.tabs(["💼 Trabalho", "🎓 Faculdade", "🏋️ Academia", "🏠 Casa", "💰 Finanças", "❤️ Amor"])
categorias = {"💼 Trabalho": "trabalho", "🎓 Faculdade": "faculdade", "🏋️ Academia": "academia", "🏠 Casa": "casa", "💰 Finanças": "financas", "❤️ Amor": "amor_lazer"}

for tab_nome, chave in categorias.items():
    with tabs[list(categorias.keys()).index(tab_nome)]:
        # Área de Input Simplificada
        with st.form(key=f"form_{chave}", clear_on_submit=True):
            col_t, col_d, col_b = st.columns([3, 1, 1])
            txt = col_t.text_input("Nova nota/tarefa:")
            dt = col_d.date_input("Para quando?", value=date.today())
            enviar = col_b.form_submit_state = st.form_submit_button("Salvar")
            
            if enviar and txt:
                item = {
                    "tarefa": txt, "feita": False, 
                    "data_criacao": agora.strftime("%d/%m/%Y"),
                    "data_evento": str(dt), "origem": tab_nome
                }
                st.session_state.meus_dados[chave].append(item)
                # Se a data for diferente de hoje, vai pro calendário automaticamente
                if dt != date.today():
                    st.session_state.meus_dados["eventos"].append(item)
                salvar_dados(st.session_state.meus_dados)
                st.rerun()

        # Lista de Itens
        for i, item in enumerate(st.session_state.meus_dados[chave]):
            c1, c2, c3 = st.columns([0.1, 0.7, 0.2])
            if c1.checkbox("", value=item["feita"], key=f"ck_{chave}_{i}"):
                st.session_state.meus_dados[chave][i]["feita"] = True
                salvar_dados(st.session_state.meus_dados)
            c2.write(f"{'~~' if item['feita'] else ''}{item['tarefa']}")
            if c3.button("🗑️", key=f"del_{chave}_{i}"):
                st.session_state.meus_dados[chave].pop(i)
                salvar_dados(st.session_state.meus_dados)
                st.rerun()
