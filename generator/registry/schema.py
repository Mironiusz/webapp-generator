from enum import StrEnum
from pathlib import Path

from generator.common.schema import EnvName, Port, ProjectPart, StrictModel


class TemplatePackType(StrEnum):
    """Typ template packa, określający, które części projektu generuje."""

    BACKEND_DB = "backend-db"
    FRONTEND = "frontend"


TYPE_REQUIRED_PORTS = {TemplatePackType.FRONTEND: [ProjectPart.FRONTEND], TemplatePackType.BACKEND_DB: [ProjectPart.BACKEND]}
TYPE_ALLOWED_PORTS = {TemplatePackType.FRONTEND: [ProjectPart.FRONTEND], TemplatePackType.BACKEND_DB: [ProjectPart.BACKEND, ProjectPart.DATABASE]}


class ManifestStability(StrEnum):
    """Możliwe poziomy stabilności template packa."""

    ALPHA = "alpha"
    BETA = "beta"
    STABLE = "stable"


class ManifestFramework(StrictModel):
    """Framework, jaki implementuje template pack z tym manifestem."""

    name: str
    version: str


class ManifestLanguage(StrictModel):
    """Język programowania, w jakim napisany jest template pack z tym manifestem."""

    name: str
    version: str


class ManifestDatabase(StrictModel):
    """Baza danych, jaką ma template pack z tym manifestem."""

    engine: str
    version: str


class Manifest(StrictModel):
    """
    Manifest template packa.
    Pack identyfikuje nazwa jego katalogu, a name służy tylko do wyświetlania.
    database jest opcjonalne, bo nie każdy pack ma bazę danych.
    ports to domyślne porty, gdy konfiguracja ich nie podaje.
    """

    name: str
    type: TemplatePackType
    version: str
    framework: ManifestFramework
    language: ManifestLanguage
    database: ManifestDatabase | None = None
    stability: ManifestStability
    ports: dict[ProjectPart, Port]
    required_envs: dict[ProjectPart, list[EnvName]]


class TemplatePack(StrictModel):
    """
    Nazwa, ścieżka i manifest, czyli wszystko o template packu.
    path to katalog template, a nie katalog packa.
    """

    name: str
    path: Path
    manifest: Manifest
