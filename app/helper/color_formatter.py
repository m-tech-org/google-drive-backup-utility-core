import logging

custom_fmt = "%(asctime)s|%(name)-27s|%(levelname)-8s|%(message)s"


class ColoredFormatter(logging.Formatter):
    GREY = "\x1b[38;20m"
    YELLOW = "\x1b[33;20m"
    RED = "\x1b[31;20m"
    BOLD_RED = "\x1b[31;1m"
    GREEN = "\x1b[32;20m"
    RESET = "\x1b[0m"


    FORMATS = {
        logging.DEBUG: GREY + custom_fmt + RESET,
        logging.INFO: GREEN + custom_fmt + RESET,
        logging.WARNING: YELLOW + custom_fmt + RESET,
        logging.ERROR: RED + custom_fmt + RESET,
        logging.CRITICAL: BOLD_RED + custom_fmt + RESET
    }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt)
        return formatter.format(record)
