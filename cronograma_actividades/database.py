import os
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from dotenv import load_dotenv
import datetime

# Cargar variables de entorno
load_dotenv()

# Configuración de la base de datos
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost:5432/cronograma_db")

# Crear engine y session
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para modelos
Base = declarative_base()

class ActivityDB(Base):
    """Modelo de base de datos para Activity usando SQLAlchemy."""
    __tablename__ = "activities"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    fecha = Column(String(10), nullable=False, index=True)
    hora = Column(String(5), nullable=False)
    hora_fin = Column(String(5), nullable=False)
    planificadas = Column(Text, nullable=False)
    realizadas = Column(Text, nullable=True)
    resultados = Column(Text, nullable=True)
    observaciones = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    def to_dict(self):
        """Convierte el objeto a diccionario para compatibilidad con Reflex."""
        return {
            "id": self.id,
            "fecha": self.fecha,
            "hora": self.hora,
            "hora_fin": self.hora_fin,
            "planificadas": self.planificadas,
            "realizadas": self.realizadas or "",
            "resultados": self.resultados or "",
            "observaciones": self.observaciones or ""
        }

def get_db() -> Session:
    """Obtiene una sesión de base de datos."""
    db = SessionLocal()
    try:
        return db
    finally:
        pass  # La sesión se cierra en el código que la usa

def init_database():
    """Inicializa la base de datos creando las tablas."""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Base de datos inicializada correctamente")
        return True
    except Exception as e:
        print(f"❌ Error inicializando base de datos: {e}")
        return False

def test_connection():
    """Prueba la conexión a la base de datos."""
    try:
        db = SessionLocal()
        # Hacer una consulta simple
        result = db.execute("SELECT 1")
        db.close()
        print("✅ Conexión a PostgreSQL exitosa")
        return True
    except Exception as e:
        print(f"❌ Error conectando a PostgreSQL: {e}")
        return False