class InactiveUserException(Exception):

    message: str = 'User inactive'

    def __str__(self) -> str:
        return InactiveUserException.message
