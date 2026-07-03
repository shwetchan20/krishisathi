from datetime import datetime


class Logger:
    @staticmethod
    def info(stage: str, message: str):
        print(
            f"[{datetime.now().strftime('%H:%M:%S')}] "
            f"[INFO] [{stage}] {message}"
        )

    @staticmethod
    def warning(stage: str, message: str):
        print(
            f"[{datetime.now().strftime('%H:%M:%S')}] "
            f"[WARNING] [{stage}] {message}"
        )

    @staticmethod
    def error(stage: str, message: str):
        print(
            f"[{datetime.now().strftime('%H:%M:%S')}] "
            f"[ERROR] [{stage}] {message}"
        )


# Backward compatibility
def log(stage: str, message: str):
    Logger.info(stage, message)