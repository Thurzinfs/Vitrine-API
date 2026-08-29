class EmailAlreadyExistsException(Exception):

    message: str = 'Email already register'

    def __str__(self) -> str:
        return EmailAlreadyExistsException.message
