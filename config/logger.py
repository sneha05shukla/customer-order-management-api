import logging
import os

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/application.log",
    level=logging.INFO,
    format="%(asctime)s-%(levelname)s-%(message)s",
    encoding="utf-8"
)

loggery = logging.getLogger(__name__)