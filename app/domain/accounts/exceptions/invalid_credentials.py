class InvalidCredentialsExeption(Exception):

    message: str = 'invalid credentials'

    def __str__(self) -> str:
        return InvalidCredentialsExeption.message
