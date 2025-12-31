from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from src.database.connection import get_db
from src.engine.bot_manager import BotManager

router = APIRouter()

# Modelos de Entrada/Saída (Pydantic)


class ChatRequest(BaseModel):
    text: str


class ChatResponse(BaseModel):
    response: str
    intent: str
    confidence: float


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(msg: ChatRequest, db: Session = Depends(get_db)):
    """
    Endpoint principal do Chatbot.
    Recebe texto -> Processa NLP/SQL -> Retorna resposta natural.
    """
    try:
        # Inicializa o Gerente com a sessão do banco
        manager = BotManager(db)

        # Processa a mensagem
        result = manager.process_message(msg.text)

        # Retorna no formato validado
        # CORREÇÃO AQUI: Usamos result['response'] em vez de result['text']
        return ChatResponse(
            response=result['response'],
            intent=result['intent'],
            confidence=result['confidence']
        )

    except Exception as e:
        print(f"ERRO API: {e}")
        raise HTTPException(status_code=500, detail=str(e))
