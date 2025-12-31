import os
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import dendrogram, linkage
from gensim.models import Word2Vec
from src.config import settings


def generate_dendrogram():
    # Caminhos
    model_dir = settings.nlp.get('model_path', 'data/models/')
    model_path = os.path.join(model_dir, "descrEVE_w2v.model")
    output_img = os.path.join(model_dir, "dendrograma_vocabulario.png")

    if not os.path.exists(model_path):
        print(f"❌ Modelo não encontrado em: {model_path}")
        print("Execute o treinamento primeiro.")
        return

    print("🔄 Carregando modelo Word2Vec...")
    model = Word2Vec.load(model_path)

    # Extraindo o vocabulário e os vetores
    # O modelo gensim 4.0+ usa key_to_index
    vocab = list(model.wv.key_to_index.keys())
    vectors = model.wv[vocab]

    print(f"📊 Gerando dendrograma para {len(vocab)} palavras...")

    # Cálculo da clusterização hierárquica usando o método de Ward
    # O método 'ward' minimiza a variância dos clusters sendo fundidos
    linked = linkage(vectors, method='ward')

    # Configuração do Gráfico
    plt.figure(figsize=(15, 10))
    dendrogram(
        linked,
        orientation='top',
        labels=vocab,
        distance_sort='descending',
        show_leaf_counts=True,
        leaf_font_size=10,
        leaf_rotation=90
    )

    plt.title('Dendrograma de Similaridade Semântica (Word2Vec + Ward)')
    plt.xlabel('Palavras')
    plt.ylabel('Distância Euclidiana (Ward)')
    plt.tight_layout()

    # Salva o arquivo
    plt.savefig(output_img)
    print(f"✅ Gráfico salvo com sucesso em: {output_img}")
    print("Abra a imagem para visualizar os agrupamentos semânticos.")


if __name__ == "__main__":
    generate_dendrogram()
