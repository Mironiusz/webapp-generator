from collections.abc import Mapping
from typing import IO, Any, override

from rest_framework.exceptions import ParseError
from rest_framework.parsers import JSONParser


class SafeJSONParser(JSONParser):
    """Parser JSON-a, który zbyt zagnieżdżone body traktuje jak każde inne niepoprawne."""

    @override
    def parse(self, stream: IO[Any], media_type: str | None = None, parser_context: Mapping[str, Any] | None = None) -> Any:
        """Zwraca dane z body. Bez tej klasy przekroczony limit rekursji kończyłby się odpowiedzią 500."""
        try:
            return super().parse(stream, media_type, parser_context)
        except RecursionError as error:
            raise ParseError from error
