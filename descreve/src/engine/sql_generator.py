from sqlalchemy.orm import Session
from sqlalchemy import func, or_, desc, asc
from src.database.connection import SessionLocal
from src.database.models import FocosBDQ, EventoFogo, EventoRegiao, Regiao, FrenteFogo


class SQLGenerator:
    def __init__(self):
        self.db: Session = SessionLocal()

    def generate_response(self, intent: str, entities: dict) -> str:
        print(
            f"DEBUG FLOW: Gerando SQL para '{intent}' com filtros {entities}")

        if intent == "count_events" or intent == "count_focos":
            return self._count_events(entities)
        elif intent == "calculate_area":
            return self._calculate_area(entities)
        elif intent == "ranking_eventos":
            return self._ranking_eventos(entities)
        elif intent == "list_regions":
            return self._list_regions(entities)

        return "Desculpe, não entendi qual dado você precisa do banco."

    def _log_query(self, title: str, query):
        """Método auxiliar para imprimir o SQL no terminal."""
        print("\n" + "="*60)
        print(f" [DEBUG SQL] {title}:")
        print("-" * 60)

        try:
            print(query)
        except Exception as e:
            print(f"Erro ao renderizar SQL: {e}")
        print("="*60 + "\n")

    def _ranking_eventos(self, entities: dict) -> str:
        """
        Busca os N maiores/menores eventos.
        """
        try:
            # 1. Query Base
            query = self.db.query(
                EventoFogo,
                func.min(Regiao.nome_regiao).label("nome_regiao")
            )\
                .join(EventoRegiao, EventoRegiao.id_evento == EventoFogo.id_evento)\
                .join(Regiao, Regiao.id_regiao == EventoRegiao.id_regiao)\
                .group_by(EventoFogo.id_evento)

            # 2. Ordenação
            direction = entities.get("order", "DESC")
            if direction == "ASC":
                query = query.filter(EventoFogo.area_acm > 0).order_by(
                    asc(EventoFogo.area_acm))
                termo = "menores"
            else:
                query = query.order_by(desc(EventoFogo.area_acm))
                termo = "maiores"

            # 3. Filtros
            local_nome = entities.get("bioma") or entities.get("local")
            if local_nome:
                query = query.filter(func.lower(
                    Regiao.nome_regiao) == local_nome.lower())

            if entities.get("data_inicio"):
                query = query.filter(EventoFogo.data_max >=
                                     entities["data_inicio"])

            # 4. Log do SQL (Antes do Limit)
            self._log_query("RANKING QUERY", query)

            # 5. Execução
            limit_val = entities.get("limit", 1)
            results = query.limit(limit_val).all()

            if not results:
                return f"Não encontrei eventos registrados com esses critérios."

            # 6. Formatação
            def format_line(idx, evt, local):
                area_str = f"{evt.area_acm:.2f}"
                data_str = evt.data_max.strftime(
                    '%d/%m') if evt.data_max else "-"
                return f"{idx}. **{local}**: {area_str} km² ({data_str}) [ID: {evt.id_evento}]"

            if len(results) == 1:
                evento, nome_regiao = results[0]
                area_fmt = f"{evento.area_acm:.2f}"
                data_fmt = evento.data_max.strftime(
                    '%d/%m/%Y') if evento.data_max else "-"
                return (
                    f"O evento de destaque ({termo.rstrip('s')}) ocorreu em **{nome_regiao}**.\n"
                    f" Data: {data_fmt}\n"
                    f" Área Total: **{area_fmt} km²**\n"
                    f" ID: {evento.id_evento}"
                )

            response_lines = [
                f"Aqui estão os **{len(results)} {termo} eventos** (IDs únicos):"]
            for i, (evento, nome_regiao) in enumerate(results, 1):
                response_lines.append(format_line(i, evento, nome_regiao))

            return "\n".join(response_lines)

        except Exception as e:
            print(f"ERRO SQL RANKING: {e}")
            return "Erro ao buscar o ranking de eventos no banco de dados."

    def _calculate_area(self, entities: dict) -> str:
        try:
            # 1. Query Base
            query = self.db.query(func.sum(EventoFogo.area_acm))

            # 2. Joins
            if entities.get("local") or entities.get("bioma"):
                query = query.join(
                    EventoRegiao, EventoRegiao.id_evento == EventoFogo.id_evento
                ).join(
                    Regiao, Regiao.id_regiao == EventoRegiao.id_regiao
                )

            # 3. Filtros
            status_id = entities.get("status_id")
            if status_id:
                query = query.filter(EventoFogo.id_status == status_id)

            local_nome = entities.get("bioma") or entities.get("local")
            if local_nome:
                query = query.filter(func.lower(
                    Regiao.nome_regiao) == local_nome.lower())

            if entities.get("data_inicio"):
                query = query.filter(EventoFogo.data_max >=
                                     entities["data_inicio"])

            # 4. Log do SQL
            self._log_query("CALCULATE AREA", query)

            # Execução
            total_area = query.scalar() or 0.0

            status_txt = "ativos " if status_id == 2 else (
                "extintos " if status_id == 4 else "")
            local_msg = f"em {local_nome}" if local_nome else "monitorada"

            return f"A área total de eventos {status_txt}{local_msg} é de aproximadamente **{total_area:,.2f} km²**."

        except Exception as e:
            print(f"ERRO SQL AREA: {e}")
            return "Erro ao calcular a área."

    def _count_events(self, entities: dict) -> str:
        try:
            # 1. Query Base
            query = self.db.query(func.count(EventoFogo.id_evento))

            # 2. Joins (Apenas se tiver filtro de local)
            local_nome = entities.get("bioma") or entities.get("local")
            if local_nome:
                query = query.join(EventoRegiao, EventoRegiao.id_evento == EventoFogo.id_evento)\
                             .join(Regiao, Regiao.id_regiao == EventoRegiao.id_regiao)

            # 3. Filtros
            status_id = entities.get("status_id")
            if status_id:
                query = query.filter(EventoFogo.id_status == status_id)

            if local_nome:
                query = query.filter(func.lower(
                    Regiao.nome_regiao) == local_nome.lower())

            if entities.get("data_inicio"):
                query = query.filter(EventoFogo.data_max >=
                                     entities["data_inicio"])

            # 4. Log do SQL
            self._log_query("COUNT EVENTS", query)

            # Execução
            count = query.scalar() or 0

            status_txt = "ativos " if status_id == 2 else (
                "extintos " if status_id == 4 else "")
            local_msg = f"em {local_nome}" if local_nome else "em todo o monitoramento"

            return f"Encontrei **{count}** eventos de fogo {status_txt}{local_msg} no período solicitado."

        except Exception as e:
            print(f"ERRO SQL COUNT: {e}")
            return f"Erro ao contar eventos: {str(e)}"
