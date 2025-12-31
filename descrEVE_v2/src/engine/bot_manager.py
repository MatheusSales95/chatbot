from src.engine.intent_classifier import IntentClassifier
from src.engine.entity_extractor import EntityExtractor
from src.engine.sql_generator import SQLGenerator
from sqlalchemy.orm import Session


class BotManager:
    def __init__(self, db_session: Session):
        self.classifier = IntentClassifier()
        self.extractor = EntityExtractor(db_session)
        self.generator = SQLGenerator(db_session)

    def process_message(self, text: str):
        # 1. Identificar Intenção (O que o usuário quer?)
        intent, confidence = self.classifier.predict(text)

        # 2. Extrair Entidades (Biomas, Datas, Status)
        # CORREÇÃO: O método agora se chama extract_entities
        entities = self.extractor.extract_entities(text)

        # 3. Gerar Resposta SQL/Texto
        # Passamos as 'entities' para o gerador de SQL
        response_text = self.generator.generate_response(intent, entities)

        return {
            "response": response_text,
            "intent": intent,
            "confidence": float(confidence)
        }
