import spacy
import unicodedata
from sqlalchemy.orm import Session
from src.database.models import Regiao


class EntityExtractor:
    def __init__(self, db_session: Session):
        self.nlp = spacy.load("pt_core_news_lg")
        self.db = db_session

        # Lista Manual dos Biomas (Garante que sempre serão encontrados)
        self.BIOMAS_BRASIL = [
            "Amazônia", "Cerrado", "Mata Atlântica",
            "Caatinga", "Pampa", "Pantanal"
        ]

        self.STATUS_MAP = {
            "ativo": 2, "ativos": 2, "queimando": 2, "fogo": 2,
            "extinto": 4, "extintos": 4, "apagado": 4, "controlado": 4,
            "novo": 1, "nova": 1, "inicio": 1
        }

        self.region_map = {}
        self._load_knowledge()

    def _normalize_text(self, text: str) -> str:
        """Remove acentos e coloca em minúsculo"""
        if not text:
            return ""
        return ''.join(c for c in unicodedata.normalize('NFD', text)
                       if unicodedata.category(c) != 'Mn').lower()

    def _load_knowledge(self):
        print("🧠 Carregando mapa de entidades...")

        # 1. Adiciona os Biomas Fixos ao mapa
        for bioma in self.BIOMAS_BRASIL:
            clean = self._normalize_text(bioma)
            self.region_map[clean] = bioma

        # 2. Carrega Regiões/Municipios do Banco
        try:
            regioes = self.db.query(Regiao.nome_regiao).distinct().all()
            for r in regioes:
                original_name = r[0]
                if original_name:
                    clean_name = self._normalize_text(original_name)
                    # Só adiciona se não colidir com bioma (prioridade pro bioma)
                    if clean_name not in self.region_map:
                        self.region_map[clean_name] = original_name

            print(
                f"✅ Entidades carregadas: {len(self.region_map)} (Biomas + Regiões)")
        except Exception as e:
            print(f"⚠️ Erro ao carregar regiões: {e}")

    def extract_entities(self, text: str):
        doc = self.nlp(text.lower())
        entities = {
            "bioma": None,
            "status_id": None,
            "data_inicio": None,
            "data_fim": None
        }

        # Extração de Status
        for token in doc:
            word = self._normalize_text(token.text)
            if word in self.STATUS_MAP:
                entities["status_id"] = self.STATUS_MAP[word]

        # Extração de Local (Bioma ou Região)
        user_text_clean = self._normalize_text(text)

        # Ordena por tamanho para pegar nomes compostos primeiro
        sorted_keys = sorted(self.region_map.keys(), key=len, reverse=True)

        for key in sorted_keys:
            if key in user_text_clean:
                entities["bioma"] = self.region_map[key]
                print(f"DEBUG: Local identificado: {entities['bioma']}")
                break

        return entities
