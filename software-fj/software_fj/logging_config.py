"""Configuración central del registro de eventos y errores."""

import logging
from pathlib import Path


def get_logger() -> logging.Logger:
    """Configura una sola vez el logger y crea el archivo de log."""
    logger = logging.getLogger("software_fj")
    if logger.handlers:
        return logger

    log_dir = Path(__file__).resolve().parent.parent / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_dir / "software_fj.log", encoding="utf-8")
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    logger.addHandler(file_handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger
