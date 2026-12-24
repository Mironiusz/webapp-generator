from rest_framework.exceptions import APIException


class ApplicationError(APIException):
    """
    Bazowa klasa błędów aplikacji.
    Klasa pochodna podaje status_code i default_detail, z których powstaje odpowiedź API.
    """
