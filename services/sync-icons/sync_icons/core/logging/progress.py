import logging
import threading


logger = logging.getLogger("sync_icons")

LOG_PERCENT_STEP = 5


class ProgressBar:
    """
    Thread-safe progress tracker that logs at every 5% increment.
    """

    def __init__(self) -> None:
        self.__lock = threading.Lock()
        self.__total = 0
        self.__count = 0
        self.__last_logged_pct = -1

    def add_total(self, total: int) -> None:
        with self.__lock:
            self.__total += total

    def update(self) -> None:
        with self.__lock:
            self.__count += 1
            count = self.__count
            total = self.__total

            if total <= 0:
                return

            pct = count * 100 // total
            # Shows immediate feedback
            if count > 5 and pct < self.__last_logged_pct + LOG_PERCENT_STEP:
                return

            self.__last_logged_pct = pct

        logger.info("Processing icons... %d%% (%d/%d)", pct, count, total)
