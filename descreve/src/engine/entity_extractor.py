import spacy
import unicodedata
import re
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from src.database.connection import SessionLocal
from src.database.models import Regiao
from src.pipeline.preprocessor import Preprocessor


class EntityExtractor:
    def __init__(self):

        # 1. Reusa o NLP do Preprocessor (economiza RAM não carregando Spacy 2x)
        self.preprocessor = Preprocessor()
        self.nlp = self.preprocessor.nlp

        # 2. Abre conexão temporária
        self.db = SessionLocal()

        self.BIOMAS_BRASIL = [
            "Amazônia", "Cerrado", "Mata Atlântica",
            "Caatinga", "Pampa", "Pantanal"
        ]
        self.region_map = {}

        self.STATUS_MAP = {
            "ativo": 2, "ativos": 2, "queimando": 2, "fogo": 2,
            "extinto": 4, "extintos": 4, "apagado": 4, "controlado": 4,
            "novo": 1, "nova": 1, "inicio": 1
        }

        self.NUMBERS_MAP = {
            "um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4,
            "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10,
            "onze": 11, "doze": 12
        }

        # Carrega dados e fecha a conexão
        try:
            self._load_knowledge()
        finally:
            self.db.close()

    def _normalize_text(self, text: str) -> str:
        if not text:
            return ""
        return ''.join(c for c in unicodedata.normalize('NFD', text)
                       if unicodedata.category(c) != 'Mn').lower()

    def _load_knowledge(self):

        # Carrega Biomas
        for bioma in self.BIOMAS_BRASIL:
            clean = self._normalize_text(bioma)
            self.region_map[clean] = bioma

        # Carrega do Banco de Dados
        try:
            regioes = self.db.query(Regiao.nome_regiao).distinct().all()
            count = 0
            for r in regioes:
                original_name = r[0]
                if original_name:
                    clean_name = self._normalize_text(original_name)
                    # Só adiciona se não existir
                    if clean_name not in self.region_map:
                        self.region_map[clean_name] = original_name
                        count += 1
            print(f"  {count} regiões carregadas do banco.")
        except Exception as e:
            print(f" Erro ao carregar regiões: {e}")

    def extract_entities(self, text: str):
        doc = self.nlp(text.lower())
        user_text_clean = self._normalize_text(text)

        entities = {
            "bioma": None,
            "local": None,
            "municipio": None,
            "status_id": None,
            "data_inicio": None,
            "data_fim": None,
            "order": "DESC",
            "limit": 1
        }

        # --- 1. DETECÇÃO DE ORDEM ---
        if any(w in user_text_clean for w in ["menor", "minimo", "pequeno", "menos", "baixa"]):
            entities["order"] = "ASC"
        elif any(w in user_text_clean for w in ["maior", "maximo", "grande", "mais", "pior", "alta", "top", "ranking"]):
            entities["order"] = "DESC"

        # --- 2. STATUS ---
        # Prioriza status explícito no texto
        found_status = False
        for token in doc:
            word = self._normalize_text(token.text)
            if word in self.STATUS_MAP:
                entities["status_id"] = self.STATUS_MAP[word]
                found_status = True
        if not found_status:
            pass

        # --- 3. LOCAL / BIOMA ---
        sorted_keys = sorted(self.region_map.keys(), key=len, reverse=True)
        for key in sorted_keys:
            if key in user_text_clean:
                real_name = self.region_map[key]
                entities["bioma"] = real_name
                # Duplicado para garantir compatibilidade
                entities["local"] = real_name
                break

        # --- 4. DATAS E LIMITES ---
        now = datetime.now()

        # Regex para datas relativas ("2 meses", "3 dias")
        regex_time = r'(?:ultim[oa]s?)\s+(\w+)\s+(dia|dias|mes|meses|semana|semanas|ano|anos)'
        match_time = re.search(regex_time, user_text_clean)

        if match_time:
            qtd_str = match_time.group(1)
            unit = match_time.group(2)

            if qtd_str.isdigit():
                qtd = int(qtd_str)
            else:
                qtd = self.NUMBERS_MAP.get(qtd_str, 1)

            days_to_subtract = 0
            if "dia" in unit:
                days_to_subtract = qtd
            elif "semana" in unit:
                days_to_subtract = qtd * 7
            elif "mes" in unit:
                days_to_subtract = qtd * 30
            elif "ano" in unit:
                days_to_subtract = qtd * 365

            entities["data_inicio"] = now - timedelta(days=days_to_subtract)

        else:
            # Se não achou padrão de data vai procura por números soltos para definir o LIMIT
            for token in doc:
                word = self._normalize_text(token.text)

                # Verifica se é um número por extenso ou dígito
                val = None
                if word in self.NUMBERS_MAP:
                    val = self.NUMBERS_MAP[word]
                elif token.like_num and token.text.isdigit():
                    val = int(token.text)

                # Se achou um número e ele é razoável (ex: < 50), assume que é o limite
                # Ignora se o número for ano
                if val and 1 < val <= 50:
                    entities["limit"] = val
                    print(f"   DEBUG: Limit identificado -> {val}")
                    break

        # Fallback de datas fixas e ano específico
        if not entities["data_inicio"]:
            if "ontem" in user_text_clean:
                entities["data_inicio"] = now - timedelta(days=1)
            elif "hoje" in user_text_clean:
                entities["data_inicio"] = now - timedelta(hours=24)
            elif "ultima semana" in user_text_clean:
                entities["data_inicio"] = now - timedelta(days=7)
            elif "ultimo mes" in user_text_clean:
                entities["data_inicio"] = now - timedelta(days=30)

            year_match = re.search(r'\b(20[12][0-9])\b', text)
            if year_match:
                year = int(year_match.group(1))
                entities["data_inicio"] = datetime(year, 1, 1)
                entities["data_fim"] = datetime(year, 12, 31, 23, 59, 59)

        return entities
