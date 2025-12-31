import streamlit as st
import requests
import json

# Configuração da Página
st.set_page_config(
    page_title="DescrEVE - Monitoramento de Focos", page_icon="🔥", layout="wide")

st.title("🔥 DescrEVE: Monitoramento de Focos de Incêndio")
st.markdown("Monitoramento Inteligente com NLP e PostGIS")

# Inicializa o histórico do chat se não existir
if "messages" not in st.session_state:
    st.session_state.messages = []

# Exibe as mensagens anteriores
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Caixa de entrada do usuário
if prompt := st.chat_input("Pergunte sobre focos de incêndio (ex: 'Quantos focos na Amazônia?')"):
    # 1. Mostra a pergunta do usuário na tela
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 2. Chama a API (O cérebro que criamos)
    try:
        with st.spinner('Consultando base de 29 milhões de dados...'):
            response = requests.post(
                "http://localhost:8000/api/v1/chat",
                json={"text": prompt}
            )

            if response.status_code == 200:
                data = response.json()
                bot_reply = data.get("response", "Não entendi.")
                intent = data.get("intent", "Desconhecido")

                # Formata a resposta
                full_reply = f"**Resposta:** {bot_reply}\n\n*Intenção identificada: `{intent}`*"
            else:
                full_reply = f"Erro na API: {response.status_code}"

    except Exception as e:
        full_reply = f"Erro de conexão: {e}"

    # 3. Mostra a resposta do Robô
    with st.chat_message("assistant"):
        st.markdown(full_reply)
    st.session_state.messages.append(
        {"role": "assistant", "content": full_reply})
