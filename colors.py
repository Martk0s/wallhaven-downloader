YELLOW = "\033[33m"
RED = "\033[31m"
CYAN = "\033[36m"
GREEN = "\033[32m"
RESET = "\033[0m"


def colorize(text: str, code: str) -> str:
    return f"{code}{text}{RESET}"
