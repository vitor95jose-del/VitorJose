import streamlit as st
import json
import os
from datetime import datetime, date

# --- CONFIGURACAO ---
st.set_page_config(page_title="Sistema de Gestao Pessoal", layout="wide")

# Forca um estilo minimalista ocultando botoes extras do Streamlit
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

DB_FILE = "dados_sistema_v5.json"

def carregar_dados():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "trabalho": [], 
        "faculdade": [], 
        "academia": [],
        "casa": {"compras": [], "marmitas": [], "tarefas": [], "gata": []}, 
        "financas": {"movimentacoes": [], "meta_poupanca": 0.0}, 
        "amor": {"pedidos": [], "ideias": []}
    }

def salvar_dados(dados):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)

if 'db' not in st.session_state:
    st.session_state.db = carregar_dados()

agora = datetime.now()

# --- CABECALHO ---
st.title("SISTEMA DE GESTAO PESSOAL")
st.write(f"Data atual: {agora.strftime('%d/%m/%Y')}")
st.divider()

# --- ABAS DO SISTEMA ---
tabs = st.tabs(["TRABALHO", "FACULDADE", "ACADEMIA", "CASA", "FINANCAS", "RELACIONAMENTO"])

# ==========================================
# 1. TRABALHO
# ==========================================
with tabs[0]:
    st.subheader("Registros e Eventos Corporativos")
    
    with st.form("form_trab", clear_on_submit=True):
        col1, col2, col3 = st.columns([2, 1, 1])
        desc_trab = col1.text_input("Descricao do Lembrete/Evento:")
        tipo_trab = col2.selectbox("Categoria:", ["Entrada/Saida", "Reuniao", "Prazo", "Outro"])
        data_trab = col3.date_input("Data:", value=date.today())
        if st.form_submit_button("Registrar"):
            if desc_trab:
                st.session_state.db["trabalho"].append({"desc": desc_trab, "tipo": tipo_trab, "data": str(data_trab), "feito": False})
                salvar_dados(st.session_state.db)
                st.rerun()

    for i, item in enumerate(st.session_state.db["trabalho"]):
        if not item.get("feito", False):
            c1, c2, c3 = st.columns([0.05, 0.8, 0.15])
            if c1.checkbox("", key=f"trab_{i}"):
                st.session_state.db["trabalho"][i]["feito"] = True
                salvar_dados(st.session_state.db)
                st.rerun()
            c2.write(f"[{item['data']}] | {item['tipo']} | {item['desc']}")
            if c3.button("Excluir", key=f"del_trab_{i}"):
                st.session_state.db["trabalho"].pop(i)
                salvar_dados(st.session_state.db)
                st.rerun()

# ==========================================
# 2. FACULDADE
# ==========================================
with tabs[1]:
    st.subheader("Gestao Academica")
    st.caption("Dica de Estudo: Utilize a tecnica Pomodoro (25min foco / 5min descanso) para os trabalhos complexos.")
    
    with st.form("form_facul", clear_on_submit=True):
        col1, col2, col3 = st.columns([2, 1, 1])
        desc_facul = col1.text_input("Licao / Trabalho:")
        materia = col2.text_input("Materia:")
        prazo_facul = col3.date_input("Prazo de Entrega:", value=date.today())
        if st.form_submit_button("Adicionar Pendencia"):
            if desc_facul:
                st.session_state.db["faculdade"].append({"desc": desc_facul, "materia": materia, "prazo": str(prazo_facul), "feito": False})
                salvar_dados(st.session_state.db)
                st.rerun()

    st.write("Pendencias:")
    for i, item in enumerate(st.session_state.db["faculdade"]):
        if not item.get("feito", False):
            c1, c2, c3 = st.columns([0.05, 0.8, 0.15])
            if c1.checkbox("", key=f"facul_{i}"):
                st.session_state.db["faculdade"][i]["feito"] = True
                salvar_dados(st.session_state.db)
                st.rerun()
            c2.write(f"PRAZO: {item['prazo']} | {item['materia'].upper()} | {item['desc']}")
            if c3.button("Excluir", key=f"del_facul_{i}"):
                st.session_state.db["faculdade"].pop(i)
                salvar_dados(st.session_state.db)
                st.rerun()

# ==========================================
# 3. ACADEMIA
# ==========================================
with tabs[2]:
    st.subheader("Registro de Treinos")
    st.caption("Frequencia Alvo: Segunda, Quarta, Sexta e Sabado.")
    
    with st.form("form_acad", clear_on_submit=True):
        col1, col2, col3, col4 = st.columns([1, 2, 1, 1])
        data_treino = col1.date_input("Data do Treino:", value=date.today())
        treino_feito = col2.text_input("Treino Realizado (Ex: Peito e Triceps):")
        cardio_km = col3.number_input("Cardio (Km):", min_value=0.0, step=0.1)
        if col4.form_submit_button("Salvar Treino"):
            if treino_feito:
                st.session_state.db["academia"].append({"data": str(data_treino), "treino": treino_feito, "cardio": cardio_km})
                salvar_dados(st.session_state.db)
                st.rerun()

    if st.session_state.db["academia"]:
        st.dataframe(st.session_state.db["academia"], use_container_width=True)

# ==========================================
# 4. CASA
# ==========================================
with tabs[3]:
    st.subheader("Logistica Domestica")
    
    col_comp, col_tarefas = st.columns(2)
    
    with col_comp:
        st.write("Lista de Compras & Marmitas")
        nova_compra = st.text_input("Adicionar item a lista de compras:", key="in_compra")
        if st.button("Adicionar Compra") and nova_compra:
            st.session_state.db["casa"]["compras"].append({"item": nova_compra, "feito": False})
            salvar_dados(st.session_state.db)
            st.rerun()
            
        for i, item in enumerate(st.session_state.db["casa"]["compras"]):
            if not item["feito"]:
                if st.checkbox(item["item"], key=f"compra_{i}"):
                    st.session_state.db["casa"]["compras"][i]["feito"] = True
                    salvar_dados(st.session_state.db)
                    st.rerun()

    with col_tarefas:
        st.write("Tarefas (Casa, Moto, Carro, Gata)")
        nova_tarefa = st.text_input("Adicionar manutencao ou cuidado:", key="in_tarefa")
        cat_tarefa = st.selectbox("Area:", ["Casa", "Moto/Carro", "Gata (Racao/Areia)"])
        if st.button("Adicionar Tarefa") and nova_tarefa:
            st.session_state.db["casa"]["tarefas"].append({"item": f"[{cat_tarefa}] {nova_tarefa}", "feito": False})
            salvar_dados(st.session_state.db)
            st.rerun()
            
        for i, item in enumerate(st.session_state.db["casa"]["tarefas"]):
            if not item["feito"]:
                if st.checkbox(item["item"], key=f"tar_{i}"):
                    st.session_state.db["casa"]["tarefas"][i]["feito"] = True
                    salvar_dados(st.session_state.db)
                    st.rerun()

# ==========================================
# 5. FINANCAS
# ==========================================
with tabs[4]:
    st.subheader("Controle Financeiro Rigoroso")
    
    # Sistema de Meta para juntar dinheiro
    meta_atual = st.session_state.db["financas"].get("meta_poupanca", 0.0)
    nova_meta = st.number_input("Definir Meta de Poupanca Mensal (R$):", value=meta_atual, step=50.0)
    if nova_meta != meta_atual:
        st.session_state.db["financas"]["meta_poupanca"] = nova_meta
        salvar_dados(st.session_state.db)
    
    with st.form("form_fin", clear_on_submit=True):
        col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
        desc_fin = col1.text_input("Descricao:")
        cat_fin = col2.selectbox("Categoria:", ["Salario", "Alimentacao", "Transporte/Combustivel", "Casa/Contas", "Lazer", "Poupanca"])
        tipo_fin = col3.selectbox("Tipo:", ["Saida", "Entrada"])
        valor_fin = col4.number_input("Valor R$:", min_value=0.0, step=10.0)
        
        if st.form_submit_button("Registrar Fluxo"):
            if desc_fin and valor_fin > 0:
                val_real = valor_fin if tipo_fin == "Entrada" else -valor_fin
                st.session_state.db["financas"]["movimentacoes"].append({
                    "data": agora.strftime("%d/%m/%Y"),
                    "descricao": desc_fin,
                    "categoria": cat_fin,
                    "valor": val_real
                })
                salvar_dados(st.session_state.db)
                st.rerun()

    movimentacoes = st.session_state.db["financas"]["movimentacoes"]
    if movimentacoes:
        entradas = sum(m["valor"] for m in movimentacoes if m["valor"] > 0)
        saidas = sum(abs(m["valor"]) for m in movimentacoes if m["valor"] < 0)
        saldo = entradas - saidas
        guardado = sum(m["valor"] for m in movimentacoes if m["categoria"] == "Poupanca")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Entradas", f"R$ {entradas:.2f}")
        c2.metric("Saidas", f"R$ {saidas:.2f}")
        c3.metric("Saldo Atual", f"R$ {saldo:.2f}")
        c4.metric("Poupado", f"R$ {abs(guardado):.2f}", f"Meta: R$ {nova_meta:.2f}")

        st.dataframe(movimentacoes, use_container_width=True)

# ==========================================
# 6. RELACIONAMENTO
# ==========================================
with tabs[5]:
    st.subheader("Gestao de Relacionamento e Tempo de Qualidade")
    st.caption("Anotar o que ela pede evita conflitos. Planejar tempo de qualidade mantem a conexao viva.")
    
    col_pedidos, col_ideias = st.columns(2)
    
    with col_pedidos:
        st.write("Pedidos e Lembretes (O que ela pediu)")
        novo_pedido = st.text_input("Anotar pedido:", key="in_pedido")
        if st.button("Salvar Pedido") and novo_pedido:
            st.session_state.db["amor"]["pedidos"].append({"item": novo_pedido, "feito": False})
            salvar_dados(st.session_state.db)
            st.rerun()
            
        for i, item in enumerate(st.session_state.db["amor"]["pedidos"]):
            if not item["feito"]:
                if st.checkbox(item["item"], key=f"ped_{i}"):
                    st.session_state.db["amor"]["pedidos"][i]["feito"] = True
                    salvar_dados(st.session_state.db)
                    st.rerun()

    with col_ideias:
        st.write("Ideias de Tempo de Qualidade")
        st.caption("Sugestoes: Cozinhar juntos sem celular, passeio no parque no sabado, assistir um filme que ELA escolheu.")
        nova_ideia = st.text_input("Sua ideia para essa semana:", key="in_ideia")
        if st.button("Salvar Ideia") and nova_ideia:
            st.session_state.db["amor"]["ideias"].append({"item": nova_ideia, "feito": False})
            salvar_dados(st.session_state.db)
            st.rerun()
            
        for i, item in enumerate(st.session_state.db["amor"]["ideias"]):
            if not item["feito"]:
                if st.checkbox(item["item"], key=f"ideia_{i}"):
                    st.session_state.db["amor"]["ideias"][i]["feito"] = True
                    salvar_dados(st.session_state.db)
                    st.rerun()
