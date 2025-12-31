# test_db.py
from src.database.connection import SessionLocal
from src.database.models import Satelite, Regiao
from sqlalchemy import text


def testar_conexao():
    db = SessionLocal()
    try:
        # 1. Teste simples de SELECT 1
        db.execute(text("SELECT 1"))
        print("✅ Conexão com o banco bem-sucedida!")

        # 2. Teste de leitura de tabelas (Se tiver dados)
        qtd_satelites = db.query(Satelite).count()
        print(f"📡 Satélites cadastrados: {qtd_satelites}")

        qtd_regioes = db.query(Regiao).count()
        print(f"🗺️ Regiões cadastradas: {qtd_regioes}")

    except Exception as e:
        print(f"❌ Erro ao conectar: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    testar_conexao()
