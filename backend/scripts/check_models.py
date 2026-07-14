import sys
from pathlib import Path

# Garante que a pasta backend/ (pai de scripts/) esteja no caminho de import
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy.orm import configure_mappers

from app.models import *  # noqa: F401,F403

configure_mappers()
print("✅ Todos os 12 models e seus relacionamentos foram configurados com sucesso.")