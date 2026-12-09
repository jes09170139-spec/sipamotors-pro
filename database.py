import os
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./sipamotors_agency.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    nombre_completo = Column(String)
    especialidad = Column(String)
    username = Column(String, unique=True, index=True)
    password = Column(String)
    rol = Column(String)

class Vehiculo(Base):
    __tablename__ = "vehiculos"
    id = Column(Integer, primary_key=True, index=True)
    modelo = Column(String)
    placas = Column(String)
    kilometraje = Column(String)
    cliente = Column(String)
    falla_reportada = Column(Text)
    estatus = Column(String, default="En Revisión")
    tecnico_id = Column(Integer, ForeignKey("usuarios.id"))
    
    tecnico = relationship("Usuario")
    checklist = relationship("Checklist", back_populates="vehiculo", uselist=False)

class Checklist(Base):
    __tablename__ = "checklists"
    id = Column(Integer, primary_key=True, index=True)
    vehiculo_id = Column(Integer, ForeignKey("vehiculos.id"))
    
    carroceria_golpes = Column(String, default="Pendiente")
    cristales_espejos = Column(String, default="Pendiente")
    luces_exteriores = Column(String, default="Pendiente")
    limpiaparabrisas = Column(String, default="Pendiente")
    testigos_tablero = Column(String, default="Pendiente")
    
    aceite_motor = Column(String, default="Pendiente")
    liquido_anticongelante = Column(String, default="Pendiente")
    liquido_frenos = Column(String, default="Pendiente")
    aceite_direccion_transmision = Column(String, default="Pendiente")
    bandas_mangueras = Column(String, default="Pendiente")
    
    balatas_delanteras_traseras = Column(String, default="Pendiente")
    discos_rotores = Column(String, default="Pendiente")
    amortiguadores_bases = Column(String, default="Pendiente")
    rotulas_terminales = Column(String, default="Pendiente")
    desgaste_presion_llantas = Column(String, default="Pendiente")
    
    bateria_voltaje = Column(String, default="Pendiente")
    alternador_carga = Column(String, default="Pendiente")
    sistema_escape = Column(String, default="Pendiente")
    aire_acondicionado = Column(String, default="Pendiente")
    escaneo_obd2 = Column(String, default="Pendiente")

    diagnostico_encontrado = Column(Text, default="")
    reparacion_realizada = Column(Text, default="")

    solicitud_extra = Column(Text, default="")
    estado_autorizacion = Column(String, default="Sin Solicitud")

    vehiculo = relationship("Vehiculo", back_populates="checklist")

Base.metadata.create_all(bind=engine)