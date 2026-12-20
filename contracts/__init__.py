"""Testy kontraktu HTTP API. Rejestracja włącza pełne komunikaty asercji w helpers, bo pytest sam robi to tylko w plikach testów i conftest."""

import pytest

pytest.register_assert_rewrite("contracts.helpers")
