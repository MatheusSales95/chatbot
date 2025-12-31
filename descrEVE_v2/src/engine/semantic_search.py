import json
import os
import numpy as np
from gensim.models import Word2Vec
from scipy.spatial.distance import cosine
from src.config import settings
from src.pipeline.preprocessor import preprocessor


class SemanticSearchEngine:
    def __init__(self):
        self.model = None
        self.intents = []
        self.intent_vectors = []
        self.is_ready = False

        # Caminhos
        self.model_path = os.path.join(settings.nlp.get(
            'model_path', 'data/models/'), "descrEVE_w2v.model")
        self.intents_path = "data/raw/intents_list.json"

        self._load_resources()

    def _load_resources(self):
        """Carrega o modelo Word2Vec e as Intenções do JSON."""
        if not os.path.exists(self.model_path):
            print(
                f"⚠️ Modelo não encontrado: {self.model_path}. Treine-o primeiro.")
            return

        if not os.path.exists(self.intents_path):
            print(
                f"⚠️ Arquivo de intenções não encontrado: {self.intents_path}")
            return

        print("🔄 Carregando Engine Semântica...")

        # 1. Carrega Modelo
        self.model = Word2Vec.load(self.model_path)

        # 2. Carrega Intenções e pré-calcula os vetores
        with open(self.intents_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        for item in data:
            intent_name = item['intent']
            for example in item['examples']:
                vec = self._vectorize_sentence(example)
                if vec is not None:
                    self.intents.append(
                        {"intent": intent_name, "text": example})
                    self.intent_vectors.append(vec)

        self.is_ready = True
        print(
            f"✅ Engine pronta! {len(self.intents)} frases de referência carregadas.")

    def _vectorize_sentence(self, text: str):
        """
        Converte uma frase em vetor calculando a MÉDIA dos vetores das palavras.
        """
        tokens = preprocessor.tokenize(text)
        vectors = []

        for token in tokens:
            # Verifica se a palavra existe no vocabulário do modelo
            if token in self.model.wv:
                vectors.append(self.model.wv[token])

        if not vectors:
            return None

        # Retorna a média dos vetores (centróide da frase)
        return np.mean(vectors, axis=0)

    def search_intent(self, user_text: str):
        """
        Recebe o texto do usuário e retorna a intenção mais provável.
        """
        if not self.is_ready:
            return {"intent": None, "confidence": 0.0, "error": "Model not loaded"}

        user_vec = self._vectorize_sentence(user_text)

        if user_vec is None:
            return {"intent": None, "confidence": 0.0, "detail": "Palavras desconhecidas"}

        # Calcula similaridade de cosseno contra todas as frases de exemplo
        # Distância Cosseno vai de 0 (igual) a 2 (oposto). Similaridade = 1 - distância.
        similarities = []
        for ref_vec in self.intent_vectors:
            dist = cosine(user_vec, ref_vec)
            sim = 1.0 - dist
            similarities.append(sim)

        # Pega o melhor match
        best_idx = np.argmax(similarities)
        best_score = similarities[best_idx]
        best_match = self.intents[best_idx]

        return {
            "intent": best_match['intent'],
            "confidence": float(best_score),
            "matched_phrase": best_match['text']
        }


# Instância global
search_engine = SemanticSearchEngine()
