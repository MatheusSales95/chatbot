from sqlalchemy.orm import Session
from sqlalchemy import func, or_  # <--- Importamos o OR
from src.database.models import FocosBDQ, EventoFogo, EventoRegiao, Regiao


class SQLGenerator:
    def __init__(self, db_session: Session):
        self.db = db_session

    def generate_response(self, intent: str, entities: dict) -> str:
        if intent == "count_focos":
            return self._count_focos(entities)
        return "Desculpe, ainda não sei responder a isso."

    def _count_focos(self, entities: dict) -> str:
        # Nota: Chamamos de 'bioma' no extrator, mas semanticamente é um 'local'
        local_nome = entities.get("bioma")
        status_id = entities.get("status_id")

        # --- CENÁRIO 1: COM STATUS (TABELA DE EVENTOS) ---
        if status_id:
            try:
                query = self.db.query(func.count(EventoFogo.id_evento))
                query = query.filter(EventoFogo.id_status == status_id)

                # Para eventos, continuamos filtrando pela tabela Região
                if local_nome:
                    query = query.join(EventoRegiao, EventoRegiao.id_evento == EventoFogo.id_evento)\
                                 .join(Regiao, Regiao.id_regiao == EventoRegiao.id_regiao)\
                                 .filter(Regiao.nome_regiao == local_nome)

                count = query.scalar()
                status_txt = "ativos" if status_id == 2 else "extintos"
                local_msg = f"em {local_nome}" if local_nome else "no país"
                return f"Encontrei {count} eventos de fogo {status_txt} {local_msg}."
            except Exception as e:
                return f"Erro ao consultar eventos: {str(e)}"

        # --- CENÁRIO 2: DADOS BRUTOS (TABELA FOCOS_BDQ) ---
        else:
            try:
                query = self.db.query(func.count(FocosBDQ.id))

                if local_nome:
                    # ESTRATÉGIA DE BUSCA ABRANGENTE:
                    # Procura o nome no Bioma OU no Estado OU no Município
                    query = query.filter(
                        or_(
                            FocosBDQ.bioma == local_nome,
                            FocosBDQ.estado == local_nome,
                            FocosBDQ.municipio == local_nome
                        )
                    )

                if entities.get("data_inicio"):
                    query = query.filter(
                        FocosBDQ.data_hora_gmt >= entities["data_inicio"])

                count = query.scalar()
                local_msg = f"em {local_nome}" if local_nome else "em todo o país"

                return f"Encontrei {count} focos {local_msg} no histórico."

            except Exception as e:
                return f"Erro ao processar focos brutos: {str(e)}"
