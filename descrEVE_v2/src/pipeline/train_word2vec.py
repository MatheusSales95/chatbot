import logging
import os
from gensim.models import Word2Vec
from src.config import settings
from src.pipeline.preprocessor import preprocessor

# Configura logs para acompanhar o treinamento do Gensim
logging.basicConfig(
    format='%(asctime)s : %(levelname)s : %(message)s', level=logging.INFO)


class Word2VecTrainer:
    def __init__(self):
        self.conf = settings.nlp.get('word2vec', {})
        self.model_dir = settings.nlp.get('model_path', 'data/models/')
        self.model_name = "descrEVE_w2v.model"
        os.makedirs(self.model_dir, exist_ok=True)

    def load_corpus(self, file_path: str):
        sentences = []
        if not os.path.exists(file_path):
            print(f"❌ Arquivo não encontrado: {file_path}")
            return []

        print(f"📖 Lendo corpus: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                tokens = preprocessor.tokenize(line)
                if tokens:
                    sentences.append(tokens)

        print(f"✅ {len(sentences)} frases processadas.")
        return sentences

    def train(self, corpus_path: str):
        sentences = self.load_corpus(corpus_path)

        if not sentences:
            print("⚠️ Sem dados para treinar.")
            return

        print("🚀 Iniciando treinamento Word2Vec...")
        # Parâmetros vindos do settings.yaml
        model = Word2Vec(
            sentences=sentences,
            vector_size=self.conf.get('vector_size', 100),
            window=self.conf.get('window', 5),
            min_count=self.conf.get('min_count', 1),
            workers=4,
            epochs=self.conf.get('epochs', 10)
        )

        output_path = os.path.join(self.model_dir, self.model_name)
        model.save(output_path)
        print(f"💾 Modelo salvo em: {output_path}")


if __name__ == "__main__":
    # Caminho padrão para o corpus
    trainer = Word2VecTrainer()
    trainer.train("data/raw/corpus.txt")
