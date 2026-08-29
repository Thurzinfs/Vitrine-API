class UserNotFoundException(Exception):

    message: str = 'User not found'

    def __str__(self) -> str:
        return UserNotFoundException.message
