import os
from pathlib import Path

DATABASE_PATH = Path(os.getenv("CEREBRO_DB", "data/cerebro.db"))
MAX_UPLOAD_BYTES = 50 * 1024 * 1024
