from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import sys
from pathlib import Path

# Detecta si es ejecutable o desarrollo para ubicar database.db
if getattr(sys, 'frozen', False):
    _base_dir = Path(sys.executable).resolve().parent
else:
    _base_dir = Path(__file__).resolve().parents[2]

DB_FILE_PATH = (_base_dir / 'database.db').resolve()

# Definir el motor y la base de datos
engine = create_engine(f'sqlite:///{DB_FILE_PATH.as_posix()}', echo=False)
Base = declarative_base()
Session = sessionmaker(bind=engine)