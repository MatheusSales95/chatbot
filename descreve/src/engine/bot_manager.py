from src.engine.intent_classifier import IntentClassifier
from src.engine.entity_extractor import EntityExtractor
from src.engine.sql_generator import SQLGenerator


class BotManager:
    def __init__(self):

        self.classifier = IntentClassifier()
        self.extractor = EntityExtractor()
        self.sql_gen = SQLGenerator()

    def process_message(self, message: str) -> dict:
        try:
            print(f"\n Processando mensagem: '{message}'")

            # 1. Classificação de Intenção
            intent_data = self.classifier.classify(message)
            intent = intent_data["intent"]
            confidence = intent_data["confidence"]

            print(
                f"Intenção detectada: {intent.upper()} ({confidence:.2f})")

            # 2. Fallback (Se a confiança for baixa)
            if intent == "fallback":
                return {
                    "response": "Desculpe, não entendi muito bem.",
                    "intent": "fallback",
                    "confidence": confidence
                }

            # 3. Extração de Entidades
            entities = self.extractor.extract_entities(message)
            entities["intent"] = intent
            entities["confidence"] = confidence

            # 4. Execução da Ação (SQL)
            response_text = self._execute_action(intent_data, entities)

            # 5. Retorno Estruturado
            return {
                "response": response_text,
                "intent": intent,
                "confidence": confidence
            }

        except Exception as e:
            print(f"ERRO CRÍTICO NO BOT MANAGER: {e}")
            return {
                "response": "Ocorreu um erro interno ao processar sua solicitação.",
                "intent": "error",
                "confidence": 0.0
            }

    def _execute_action(self, intent_data: dict, entities: dict) -> str:
        intent = intent_data.get("intent")

        # Mapeamento: Intenção -> Método do SQLGenerator
        actions = {
            "count_events": self.sql_gen._count_events,
            "calculate_area": self.sql_gen._calculate_area,
            "ranking_eventos": self.sql_gen._ranking_eventos
        }

        action_func = actions.get(intent)

        if action_func:
            return action_func(entities)
        else:
            return f"Não sei como buscar isso."
