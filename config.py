
import os
import time
import logging



def init_log(path_file = "report", file_name = "log.txt"):
    if not os.path.exists(path_file):
        os.makedirs(path_file)
    logging.basicConfig(
        level=logging.getLevelName(level='INFO'),
        format="[%(asctime)s] #%(levelname)-8s %(filename)s:%(lineno)d - %(name)s - %(message)s",
        filename=os.path.join(path_file, file_name),
        filemode='w')
    



def setup_logger(path_file = "report", file_name = "log"):
    # Уникальное имя файла на основе PID и времени
    log_filename = f"{os.path.join(path_file, file_name)}_{time.strftime('%Y%m%d_%H%M%S')}_{os.getpid()}.log"
    logger = logging.getLogger(f"logger_{os.getpid()}")
    logger.setLevel(logging.INFO)
    
    # Настройка FileHandler
    file_handler = logging.FileHandler(log_filename)
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(process)s - %(levelname)s - %(message)s'))
    logger.addHandler(file_handler)
    return logger