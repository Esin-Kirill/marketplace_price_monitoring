import logging
import os
from modules.configuration import GLOBAL_ENV


class Logger:
    def __init__(self):
        # Logging
        logging.getLogger('sqlalchemy.engine.Engine').setLevel(logging.ERROR)

        for logger_name in logging.root.manager.loggerDict:
            if logger_name.startswith('sqlalchemy'):
                logging.getLogger(logger_name).setLevel(logging.ERROR)
            else:
                if GLOBAL_ENV["LOGGING_LEVEL"] == 'info':
                    logging.getLogger(logger_name).setLevel(logging.INFO)
                else:
                    logging.getLogger(logger_name).setLevel(logging.DEBUG)

        file_log = os.path.join(os.getcwd(), 'logs', 'logs.log')
        file_handler = logging.FileHandler(file_log, 'a', encoding='utf-8')
        stream_handler = logging.StreamHandler()
        logging.basicConfig(
            handlers=[stream_handler, file_handler],
            level=logging.DEBUG,
            format='[%(asctime)s: %(levelname)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

    def info(self, text, message=None):
        if message:
            logging.info(f"Id {message['from']['id']} nickname {message['from']['username']} {text}")
        else:
            logging.info(f"{text}")

    def error(self, text, message=None):
        if message:
            logging.error(f"Id {message['from']['id']} nickname {message['from']['username']} {text}")
        else:
            logging.error(text)

    def debug(self, text, message=None):
        if message:
            logging.debug(f"Id {message['from']['id']} nickname {message['from']['username']} {text}")
        else:
            logging.debug(text)
