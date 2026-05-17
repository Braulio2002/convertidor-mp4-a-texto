import sys
import os
import traceback

os.environ["PGCLIENTENCODING"] = "UTF8"

# Asegura que encuentre la carpeta src
sys.path.append(os.getcwd())

from src.infrastructure.database import Base, engine
from src.infrastructure.models import TranscriptionModel, SegmentModel

print("Conectando a PostgreSQL para crear tablas...")
try:
    Base.metadata.create_all(bind=engine)
    print("¡Tablas creadas con éxito en PostgreSQL!")
except Exception as e:
    print(f"Error: {e}")
    traceback.print_exc()
