import streamlit as st
import requests

# Configuração da Página
st.set_page_config(page_title="DescrEVE - Monitoramento", layout="wide")
st.title("DescrEVE: Monitoramento de Focos de Incêndio")

# Inicializa o histórico
if "messages" not in st.session_state:
    st.session_state.messages = []

# EXIBIÇÃO DO HISTÓRICO
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Recupera os dados salvos no dicionário para exibir as legendas
        if message["role"] == "assistant":
            # Verifica se existem as chaves antes de tentar ler
            intent = message.get("intent")
            confidence = message.get("confidence")

            if intent and confidence is not None:
                st.caption(f"Intenção identificada: {intent}")
                st.caption(f"Cálculo de certeza: {confidence:.2f}")

# NOVA MENSAGEM
if prompt := st.chat_input("Pergunte sobre focos (ex: 'Quantos focos em SP?')"):
    # Mostra a pergunta do usuário
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Chama a API
    try:
        with st.spinner('Pensando...'):
            response = requests.post(
                "http://localhost:8000/api/v1/chat",
                json={"text": prompt}
            )

            if response.status_code == 200:
                data = response.json()

                # Extrai os dados separados
                bot_text = data.get("response", "Não entendi.")
                intent = data.get("intent", "Desconhecido")
                confidence = data.get("confidence", 0.0)

                # Mostra a resposta IMEDIATA (logo após o Enter)
                with st.chat_message("assistant"):
                    st.markdown(bot_text)
                    st.caption(f"Intenção identificada: {intent}")
                    st.caption(f"Cálculo de certeza: {confidence:.2f}")

                # Salvamos o objeto COMPLETO no histórico, não apenas o texto string.
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": bot_text,
                    "intent": intent,       # Salvando a intenção separada
                    "confidence": confidence  # Salvando a confiança separada
                })

            else:
                st.error(f"Erro na API: {response.status_code}")

    except Exception as e:
        st.error(f"Erro de conexão: {e}")
