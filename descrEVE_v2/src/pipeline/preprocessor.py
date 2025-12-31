import re
import spacy
from unidecode import unidecode
from src.config import settings


class TextPreprocessor:
    def __init__(self):
        # Carrega o modelo Spacy definido no settings.yaml
        model_name = settings.nlp.get('spacy_base', 'pt_core_news_lg')
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            print(f"⚠️ Modelo {model_name} não encontrado. Baixando...")
            from spacy.cli import download
            download(model_name)
            self.nlp = spacy.load(model_name)

        # Carrega stopwords extras e sinônimos do settings
        self.domain_stopwords = set(settings.nlp.get('domain_stopwords', []))
        self.synonyms = settings.nlp.get('synonyms', {})

    def normalize(self, text: str) -> str:
        """Limpeza básica: lowercase, remove acentos e caracteres especiais."""
        if not text:
            return ""
        text = text.lower().strip()
        text = unidecode(text)  # Remove acentos
        # Mantém apenas letras e números
        text = re.sub(r'[^a-z0-9\s]', '', text)
        return text

    def tokenize(self, text: str) -> list[str]:
        """Transforma texto em lista de tokens úteis."""
        text = self.normalize(text)
        doc = self.nlp(text)

        tokens = []
        for token in doc:
            if token.is_punct or token.is_space:
                continue
            if token.is_stop or token.text in self.domain_stopwords:
                continue

            word = token.text

            # Normalização de sinônimos (ex: "incendio" -> "fogo")
            for key, values in self.synonyms.items():
                if word in values:
                    word = key
                    break

            tokens.append(word)
        return tokens


preprocessor = TextPreprocessor()
