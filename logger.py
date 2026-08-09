
import logging
import os

LOG_DIRECTORY = "logs"
LOG_FILE = "pipeline.log"

os.makedirs(LOG_DIRECTORY, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s ",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(
            os.path.join(LOG_DIRECTORY, LOG_FILE)
        ),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("ETL")
extract_logger = logging.getLogger("ETL - Extract")
load_logger = logging.getLogger("ETL - Load")
transform_logger = logging.getLogger("ETL - Transform")