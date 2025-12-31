from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from geoalchemy2 import Geometry

Base = declarative_base()

# --- 1. TABELAS AUXILIARES (Definidas antes para as FKs funcionarem) ---


class Regiao(Base):
    __tablename__ = 'regiao'
    __table_args__ = {"schema": "evento_fogo"}

    # Estamos assumindo id_regiao baseados no erro anterior.
    # Se der erro de coluna, pode ser que o nome seja 'id' ou 'gid'.
    id_regiao = Column(Integer, primary_key=True)
    nome_regiao = Column(String)
    geom = Column(Geometry('MULTIPOLYGON', srid=4326))


class Satelite(Base):
    __tablename__ = 'satelite'
    __table_args__ = {"schema": "evento_fogo"}
    sat_nome = Column(String, primary_key=True)


# --- 2. TABELAS DE EVENTOS (Monitoramento Ativo) ---

class EventoFogo(Base):
    __tablename__ = 'evento_fogo'
    __table_args__ = {"schema": "evento_fogo"}

    id_evento = Column(Integer, primary_key=True)
    id_status = Column(Integer)  # 1=Novo, 2=Ativo, 4=Extinto
    data_min = Column(DateTime)
    data_max = Column(DateTime)
    area_acm = Column(Float)
    geom = Column(Geometry('MULTIPOLYGON', srid=4326))


class EventoRegiao(Base):
    """Tabela de ligação: Evento <-> Região"""
    __tablename__ = 'evento_regiao'
    __table_args__ = {"schema": "evento_fogo"}

    # Chaves estrangeiras apontando para as tabelas acima
    id_evento = Column(Integer, ForeignKey(
        "evento_fogo.evento_fogo.id_evento"), primary_key=True)
    id_regiao = Column(Integer, ForeignKey(
        "evento_fogo.regiao.id_regiao"), primary_key=True)


# --- 3. DADOS BRUTOS (Histórico de Pontos) ---

class FocosBDQ(Base):
    __tablename__ = 'focos_bdq_c2'
    __table_args__ = {"schema": "evento_fogo"}

    id = Column("id_foco_bdq", Integer, primary_key=True)
    data_hora_gmt = Column(DateTime)
    satelite = Column(String)
    estado = Column(String)
    municipio = Column(String)
    bioma = Column(String)
    risco_fogo = Column(Float)
    geometria = Column(Geometry('POINT', srid=4326))
