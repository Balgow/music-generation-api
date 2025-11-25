import os
import logging
from logging.handlers import TimedRotatingFileHandler
from datetime import datetime

def setup_logger() -> logging.Logger:
    logger = logging.getLogger("musicapi")
    logger.setLevel(logging.INFO)
    
    # Only add handlers if they haven't been added yet.
    if not logger.handlers:
        log_dir = '../logs'
        os.makedirs(log_dir, exist_ok=True)
        current_date = datetime.now().strftime("%Y_%m_%d")
        log_filename = os.path.join(log_dir, f'{current_date}.log')
        handler = TimedRotatingFileHandler(
            log_filename,
            when='midnight',
            interval=1,
            backupCount=14
        )
        # This lambda may force every rotated file to be named the same; adjust if needed
        handler.namer = lambda name: log_filename
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logging.getLogger('apscheduler.executors.default').propagate = False

    return logger
