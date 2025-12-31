import re
from datetime import datetime, timedelta


class DateExtractor:
    def extract_date_range(self, text: str):
        """
        Retorna uma tupla (data_inicio, data_fim) baseada no texto.
        Se não achar nada, retorna None.
        """
        text = text.lower()
        now = datetime.now()

        # 1. "Hoje" ou "Agora"
        if 'hoje' in text or 'agora' in text:
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            return (start, now)

        # 2. "Ontem" (Dia inteiro de ontem)
        if 'ontem' in text:
            start = (now - timedelta(days=1)
                     ).replace(hour=0, minute=0, second=0)
            end = (now - timedelta(days=1)
                   ).replace(hour=23, minute=59, second=59)
            return (start, end)

        # 3. "Últimas 24 horas"
        if '24 horas' in text or '24h' in text:
            start = now - timedelta(hours=24)
            return (start, now)

        # 4. "Última semana" ou "Semana passada" (7 dias)
        if 'semana' in text:
            start = now - timedelta(days=7)
            return (start, now)

        # 5. "Último mês" (30 dias)
        if 'mes' in text or 'mês' in text:
            start = now - timedelta(days=30)
            return (start, now)

        # 6. Ano específico (ex: "em 2024")
        year_match = re.search(r'\b(20\d{2})\b', text)
        if year_match:
            year = int(year_match.group(1))
            start = datetime(year, 1, 1)
            end = datetime(year, 12, 31, 23, 59, 59)
            return (start, end)

        # Padrão: Se não especificou, retorna None (para pegar o histórico total ou definir um padrão depois)
        return None
