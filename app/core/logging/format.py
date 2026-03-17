import logging

from colorama import Fore, Style


class Formatter(logging.Formatter):
    @staticmethod
    def formatSeparator(separator: str) -> str:
        return f"{Style.DIM}{separator}{Style.RESET_ALL}"

    def formatTime(self, record: logging.LogRecord, datefmt: str | None = None) -> str:
        formatted_time = super().formatTime(record, datefmt)
        return f"{Style.DIM}[{formatted_time}]{Style.RESET_ALL}"

    def format(self, record: logging.LogRecord) -> str:
        record.name = f"{Style.NORMAL}{record.name}{Style.RESET_ALL}"
        record.funcName = f"{Style.BRIGHT}{record.funcName}{Style.RESET_ALL}"

        record.sep_at = self.formatSeparator("@")
        record.sep_dot = self.formatSeparator(".")
        record.sep_colon = self.formatSeparator(":")

        # fmt: off
        match record.levelname:
            case "CRITICAL":
                record.levelname = (
                    f"{Fore.RED}{Style.BRIGHT}{record.levelname:5}{Style.RESET_ALL}"
                )
            case "ERROR":
                record.levelname = (
                    f"{Fore.RED}{Style.BRIGHT}{record.levelname:5}{Style.RESET_ALL}"
                )
            case "WARNING":
                record.levelname = (
                    f"{Fore.YELLOW}{Style.BRIGHT}{record.levelname:5}{Style.RESET_ALL}"
                )
            case "INFO":
                record.levelname = (
                    f"{Fore.CYAN}{Style.BRIGHT}{record.levelname:5}{Style.RESET_ALL}"
                )
            case _:
                record.levelname = (
                    f"{Style.BRIGHT}{record.levelname:5}{Style.RESET_ALL}"
                )
        # fmt: on
        return super().format(record)
