import streamlit as st
import json
from datetime import datetime, date
import os
from streamlit_calendar import calendar

# --- CONFIGURAÇÃO ---
st.set_page_config(page_title="Minha Extensão Pessoal", layout="wide")

DB_FILE = "dados_vida_v3.json"

def carregar_dados():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "trabalho": [], "faculdade": [], "academia": [],
        "casa": [], "financas": [], "amor_lazer": [],
        "eventos": [] # Nova lista para o calendário
    }

def salvar_dados(dados):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)

if 'meus_dados' not in st.session_state:
    st.session_state.meus_dados = carregar_dados()

# --- INTERFACE ---
st.title("🧬 Inteligência Pessoal + Agenda")

# --- CALENDÁRIO (VISÃO GERAL) ---
with st.expander("📅 MINHA AGENDA COMPLETA", expanded=False):
    eventos_formatados = []
    for ev in st.session_state.meus_dados["eventos"]:
        eventos_formatados.append({
            "title": ev["tarefa"],
            "start": ev["data_evento"],
            "end": ev["data_evento"],
            "resourceId": ev["origem"]
        })
    
    calendar_options = {
        "headerToolbar": {
            "left": "prev,next today",
            "center": "title",
            "right": "dayGridMonth,timeGridWeek"
        },
        "initialView": "dayGridMonth",
    }
    calendar(events=eventos_formatados, options=calendar_options)

st.divider()

# --- ABAS DE VIDA ---
abas_nomes = ["💼 Trabalho", "🎓 Faculdade", "🏋️ Academia", "🏠 Casa", "💰 Finanças", "❤️ Amor & Lazer"]
tabs = st.tabs(abas_nomes)
categorias = {
    "💼 Trabalho": "trabalho", "🎓 Faculdade": "faculdade", "🏋️ Academia": "academia",
    "🏠 Casa": "casa", "💰 Finanças": "financas", "❤️ Amor & Lazer": "amor_lazer"
}

for tab_nome, chave in categorias.items():
    with tabs[list(categorias.keys()).index(tab_nome)]:
        st.subheader(f"Notas de {tab_nome}")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        nova_nota = col1.text_input(f"O que anotar?", key=f"in_{chave}")
        data_sel = col2.date_input("Agendar para:", value=date.today(), key=f"dt_{chave}")
        e_evento = col2.checkbox("Enviar para o Calendário?", key=f"ev_{chave}")
        
        if col3.button("Salvar Registro", key=f"btn_{chave}"):
            if nova_nota:
                item = {
                    "tarefa": nova_nota, 
                    "feita": False, 
                    "data_criacao": datetime.now().strftime("%d/%m/%Y"),
                    "data_evento": str(data_sel),
                    "origem": tab_nome
                }
                st.session_state.meus_dados[chave].append(item)
                if e_evento:
                    st.session_state.meus_dados["eventos"].append(item)
                
                salvar_dados(st.session_state.meus_dados)
                st.rerun()

        # Listagem
        st.write("---")
        for i, item in enumerate(st.session_state.meus_dados[chave]):
            c1, c2, c3 = st.columns([0.1, 0.7, 0.2])
            check = c1.checkbox("", value=item["feita"], key=f"ck_{chave}_{i}")
            if check != item["feita"]:
                st.session_state.meus_dados[chave][i]["feita"] = check
                salvar_dados(st.session_state.meus_dados)
                st.rerun()
            
            data_str = datetime.strptime(item["data_evento"], "%Y-%m-%d").strftime("%d/%m")
            c2.write(f"{'~~' if item['feita'] else ''}**[{data_str}]** {item['tarefa']}")
            
            if c3.button("🗑️", key=f"del_{chave}_{i}"):
                st.session_state.meus_dados[chave].pop(i)
                # Remover também do calendário se for um evento
                st.session_state.meus_dados["eventos"] = [e for e in st.session_state.meus_dados["eventos"] if e["tarefa"] != item["tarefa"]]
                salvar_dados(st.session_state.meus_dados)
                st.rerun()