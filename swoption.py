import streamlit as st
import subprocess
import re
import os

# ==============================
# Funções para chamar SWOptionIf.exe
# ==============================

def run_command(args):
    """Executa SWOptionIf.exe com os argumentos fornecidos"""
    try:
        # Ajuste o caminho se necessário
        cmd = ["SWOptionIf.exe"] + args
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', timeout=10)
        if result.returncode == 0:
            return {"success": True, "output": result.stdout}
        else:
            return {"success": False, "output": result.stderr or result.stdout}
    except FileNotFoundError:
        return {"success": False, "output": "Erro: SWOptionIf.exe não encontrado. Verifique o caminho."}
    except Exception as e:
        return {"success": False, "output": f"Erro inesperado: {str(e)}"}

def get_product_name():
    try:
        result = subprocess.run(["SystemStatus", "-productName"], capture_output=True, text=True, encoding='utf-8')
        return result.stdout.strip() or "Produto desconhecido"
    except:
        return "SystemStatus não disponível"

def get_hwid():
    res = run_command(["-HWNumber"])
    return res["output"].strip() if res["success"] else "Erro ao ler HWID"

def get_key_names():
    res = run_command(["-KeyNames"])
    if res["success"]:
        lines = res["output"].strip().split('\n')
        return [line.split(';')[0] for line in lines if line.strip()]
    return []

def get_option_details():
    res = run_command(["-OptionDetails"])
    if res["success"]:
        lines = res["output"].strip().split('\n')
        details = []
        for line in lines:
            if ';' in line:
                name, status = line.split(';', 1)
                details.append({"name": name, "status": status})
        return details
    return []

def get_key_details(index):
    res = run_command(["-KeyDetails", str(index)])
    if res["success"]:
        return res["output"]
    return res["output"]

def add_key(key_string):
    if ' ' in key_string:
        return {"success": False, "output": "A chave não pode conter espaços."}
    return run_command(["-Add", key_string])

def remove_key(index):
    return run_command(["-Remove", str(index)])

# ==============================
# Interface Streamlit
# ==============================

st.set_page_config(page_title="SWOptionIf Manager", layout="centered")
st.title("🔧 SWOptionIf Key Manager")

# Informações do sistema
col1, col2 = st.columns(2)
with col1:
    st.subheader("Produto")
    product = get_product_name()
    st.info(product)

with col2:
    st.subheader("Hardware ID")
    hwid = get_hwid()
    st.info(hwid)

st.markdown("---")

# === Abas ===
tab1, tab2, tab3 = st.tabs(["📋 Chaves", "➕ Adicionar", "⚙️ Debug"])

# ============ TAB 1: Listar e Gerenciar Chaves ============
with tab1:
    st.subheader("Chaves Instaladas")

    keys = get_key_names()
    if not keys:
        st.warning("Nenhuma chave instalada.")
    else:
        selected_idx = st.selectbox("Selecione uma chave", options=list(range(len(keys))), format_func=lambda i: f"{i}: {keys[i]}")

        colA, colB = st.columns(2)
        if colA.button("🗑️ Remover Chave", key="del_btn"):
            with st.spinner(f"Removendo chave {selected_idx}..."):
                result = remove_key(selected_idx)
            if result["success"]:
                st.success(f"Chave {selected_idx} removida com sucesso!")
                st.experimental_rerun()
            else:
                st.error(f"Erro ao remover: {result['output']}")

        if colB.button("📄 Ver Detalhes", key="det_btn"):
            with st.expander("Detalhes da Chave", expanded=True):
                details = get_key_details(selected_idx)
                st.code(details)

    # Status das opções
    st.subheader("Status das Opções")
    options = get_option_details()
    if options:
        status_data = []
        for opt in options:
            status_data.append({
                "Opção": opt["name"],
                "Status": opt["status"]
            })
        st.table(status_data)
    else:
        st.info("Nenhuma opção disponível ou erro ao carregar.")

# ============ TAB 2: Adicionar Chave ============
with tab2:
    st.subheader("Adicionar Nova Chave")
    new_key = st.text_input("Chave de Ativação", placeholder="Ex: ABC123XYZ")
    if st.button("➕ Adicionar Chave"):
        if not new_key.strip():
            st.warning("Por favor, insira uma chave.")
        elif ' ' in new_key:
            st.warning("A chave não pode conter espaços.")
        else:
            with st.spinner("Adicionando chave..."):
                result = add_key(new_key.strip())
            if result["success"]:
                st.success(f"✅ Chave '{new_key}' adicionada com sucesso!")
                st.balloons()
                st.experimental_rerun()
            else:
                st.error(f"❌ Falha ao adicionar chave:\n\n{result['output']}")

# ============ TAB 3: Debug / Comandos ============
with tab3:
    st.subheader("🛠️ Debug: Executar Comando Manualmente")
    cmd = st.text_input("Comando (sem SWOptionIf.exe)", placeholder="-Add ABC123 -Verbose")
    if st.button("Executar"):
        args = cmd.strip().split()
        if args:
            result = run_command(args)
            if result["success"]:
                st.success("Comando executado com sucesso")
                st.code(result["output"])
            else:
                st.error("Erro ao executar")
                st.code(result["output"])
        else:
            st.warning("Digite um comando.")

# Rodapé
st.markdown("<hr>", unsafe_allow_html=True)
st.caption("App Streamlit para gerenciamento de chaves SWOptionIf.exe | Executa localmente no Windows")