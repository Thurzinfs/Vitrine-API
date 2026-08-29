class FieldRequiredException(Exception):

    message: str = 'field required exception'

    def __str__(self) -> str:
        return FieldRequiredException.message
