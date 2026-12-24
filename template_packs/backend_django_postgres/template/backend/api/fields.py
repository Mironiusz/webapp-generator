from typing import Any, override

from rest_framework import serializers


class StrictCharField(serializers.CharField):
    """Pole tekstowe, które przyjmuje tylko tekst i zostawia spacje na brzegach."""

    def __init__(self, **kwargs: Any) -> None:
        """Wyłącza obcinanie spacji, które DRF robi domyślnie."""
        super().__init__(trim_whitespace=False, **kwargs)

    @override
    def to_internal_value(self, data: object) -> str:
        """Odrzuca wartość innego typu, bo DRF zamieniłby liczbę na tekst."""
        if not isinstance(data, str):
            self.fail("invalid")
        return super().to_internal_value(data)


class StrictEmailField(StrictCharField, serializers.EmailField):
    """Pole z adresem email, z tymi samymi zasadami co StrictCharField."""
