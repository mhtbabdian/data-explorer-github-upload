import logging
from pathlib import Path

from data_pipeline.config import LOG_DIR


def configure_logging(name: str = "etl") -> logging.Logger:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    file_handler = logging.FileHandler(Path(LOG_DIR) / "etl.log")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger

