class IntentClassifier:
    def __init__(self):
        # Palavras que indicam que o usuário quer CONTAGEM
        self.keywords = {
            "count_focos": ["quantos", "quantidade", "total", "focos", "incendios", "fogo", "queimadas", "ativos", "extintos"]
        }

    def predict(self, text: str):
        """
        Retorna a intenção (ex: 'count_focos') e a confiança (0.0 a 1.0)
        """
        text = text.lower()

        # Lógica simples: Se tiver palavras de contagem, retorna 'count_focos'
        score = 0
        for word in self.keywords["count_focos"]:
            if word in text:
                score += 1

        if score > 0:
            confidence = min(0.99, 0.5 + (score * 0.1))
            return "count_focos", confidence

        return "unknown", 0.0
