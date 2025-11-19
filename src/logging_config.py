import logging

def setup_logging() -> None:
    """Centralized logging configuration - call once in each module"""
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler("debug.log")
        ]
    )
    # Silence noisy libraries if needed
    logging.getLogger("websockets").setLevel(logging.INFO)
