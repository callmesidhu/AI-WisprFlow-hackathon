class Problem(Exception):
    def __init__(self, status: int, code: str, message: str):
        self.status = status
        self.code = code
        self.message = message


def missing():
    return Problem(404, "NOT_FOUND", "This item is unavailable in your field notebook.")


def stale():
    return Problem(
        409,
        "STALE_REVISION",
        "The draft changed. Review the current version before continuing.",
    )
