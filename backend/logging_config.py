"""
Logging Configuration for SENTRIX Backend
"""

import logging
import logging.handlers
import os
from pathlib import Path
from backend.config import settings

# Create logs directory
logs_dir = Path(settings.LOGS_DIR)
logs_dir.mkdir(parents=True, exist_ok=True)

# Log file paths
general_log = logs_dir / "sentrix.log"
error_log = logs_dir / "error.log"
api_log = logs_dir / "api.log"

# Create formatters
detailed_formatter = logging.Formatter(
    '[%(asctime)s] %(levelname)-8s [%(name)s:%(lineno)d] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

simple_formatter = logging.Formatter(
    '%(levelname)s - %(name)s - %(message)s'
)

# Configure root logger
root_logger = logging.getLogger()
root_logger.setLevel(logging.DEBUG)

# Console Handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(simple_formatter)
root_logger.addHandler(console_handler)

# File Handler - General Logs
file_handler = logging.handlers.RotatingFileHandler(
    general_log,
    maxBytes=10485760,  # 10MB
    backupCount=10
)
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(detailed_formatter)
root_logger.addHandler(file_handler)

# File Handler - Error Logs
error_handler = logging.handlers.RotatingFileHandler(
    error_log,
    maxBytes=10485760,  # 10MB
    backupCount=10
)
error_handler.setLevel(logging.ERROR)
error_handler.setFormatter(detailed_formatter)
root_logger.addHandler(error_handler)

# Logger for API requests
api_logger = logging.getLogger("api_requests")
api_logger.setLevel(logging.DEBUG)
api_file_handler = logging.handlers.RotatingFileHandler(
    api_log,
    maxBytes=10485760,  # 10MB
    backupCount=10
)
api_file_handler.setFormatter(detailed_formatter)
api_logger.addHandler(api_file_handler)

# Suppress verbose loggers
logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
logging.getLogger("transformers").setLevel(logging.WARNING)

def get_logger(name: str):
    """Get a configured logger"""
    return logging.getLogger(name)
