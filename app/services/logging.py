# 16/12/2025 AAT review by APN

import logging


def get_logger(name: str = "quikesg") -> logging.Logger:
    """Get or create a logger with the specified name."""
    logger = logging.getLogger(name)
    
    # Only configure if not already configured
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Console handler with formatting
        stream_handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        stream_handler.setFormatter(formatter)
        
        logger.addHandler(stream_handler)
    
    return logger