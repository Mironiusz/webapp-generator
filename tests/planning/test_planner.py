import shutil
from pathlib import Path

import pytest

from generator.common.errors import GeneratorError, InvalidTemplatePackError
from generator.configuration.schema import NormalizedConfig
from tests.planning.helpers import create_contribution_files, create_plan, get_contribution_files, get_full_files

FULL_FILES = {
    "frontend": ["frontend/app.vue", "frontend/pages/index.vue"],
    "backend": ["backend/.env.example", "backend/app/main.py"],
    "database": ["database/init.sql"],
}


def test_create_generation_plan_contains_data_from_config_and_packs(normalized_config_data, available_packs):
    """Sprawdza, czy plan ma katalog projektu jako katalog docelowy z nazwą projektu, wybrane packi oraz porty i sekrety ze znormalizowanej konfiguracji (arch 11.2, spec 5)."""
    config = NormalizedConfig.model_validate(normalized_config_data)

    plan = create_plan(normalized_config_data, available_packs)

    assert plan.project_dir == config.project.output_dir / config.project.name
    assert plan.frontend_template_pack == available_packs[config.frontend]
    assert plan.backend_template_pack == available_packs[config.backend]
    assert plan.ports == config.ports
    assert plan.envs == config.envs


def test_create_generation_plan_lists_full_files_with_project_paths(normalized_config_data, available_packs, pack_file_factory):
    """
    Sprawdza, czy pliki całościowe są pogrupowane po częściach, a ich ścieżki są względne od katalogu template, czyli od razu są ścieżkami w projekcie (arch 11.2, 13.2, 14.2).
    W teście są też pliki zagnieżdżone i ukryte, np. backend/app/main.py i backend/.env.example, bo template packi mają oba rodzaje.
    """
    pack_file_factory(available_packs[normalized_config_data["frontend"]], FULL_FILES["frontend"])
    pack_file_factory(available_packs[normalized_config_data["backend"]], FULL_FILES["backend"] + FULL_FILES["database"])

    plan = create_plan(normalized_config_data, available_packs)

    assert get_full_files(plan) == {part: set(paths) for part, paths in FULL_FILES.items()}


def test_create_generation_plan_takes_part_files_from_template_dir_of_part_owner(normalized_config_data, available_packs):
    """
    Sprawdza, czy źródłem plików całościowych każdej części jest katalog template packa, który jest jej właścicielem (arch 11.1, 11.2, 13.4).
    Pliki części database pochodzą więc z packa backend-db, tak samo jak pliki backendu.
    """
    frontend_pack = available_packs[normalized_config_data["frontend"]]
    backend_pack = available_packs[normalized_config_data["backend"]]

    plan = create_plan(normalized_config_data, available_packs)

    assert {part: source_files.source_dir for part, source_files in plan.full_files.items()} == {"frontend": frontend_pack.path, "backend": backend_pack.path, "database": backend_pack.path}


def test_create_generation_plan_takes_contributions_from_contributions_dir_of_each_pack(normalized_config_data, available_packs):
    """Sprawdza, czy źródłem contributions każdego wybranego template packa jest jego katalog contributions, leżący obok katalogu template (arch 11.1, 11.2, 13.2)."""
    frontend_pack = available_packs[normalized_config_data["frontend"]]
    backend_pack = available_packs[normalized_config_data["backend"]]

    plan = create_plan(normalized_config_data, available_packs)

    assert {pack_type: source_files.source_dir for pack_type, source_files in plan.contribution_files.items()} == {
        "frontend": frontend_pack.path.parent / "contributions",
        "backend-db": backend_pack.path.parent / "contributions",
    }


def test_create_generation_plan_lists_contribution_files(normalized_config_data, available_packs):
    """
    Sprawdza, czy contributions do docker-compose.yml i README.md z obu wybranych packów trafiają do planu (arch 11.2, 11.5).
    Porównuje zbiory, bo sortowanie Pathów na Windowsie nie zważa na wielkość liter.
    """
    for pack_name in [normalized_config_data["frontend"], normalized_config_data["backend"]]:
        create_contribution_files(available_packs[pack_name], ["docker-compose.yml", "README.md"])

    plan = create_plan(normalized_config_data, available_packs)

    assert get_contribution_files(plan) == {"frontend": {"docker-compose.yml", "README.md"}, "backend-db": {"docker-compose.yml", "README.md"}}


@pytest.mark.parametrize("file_name", ["readme.md", "docs/README.md"])
def test_create_generation_plan_raises_on_unknown_contribution_file(normalized_config_data, available_packs, file_name):
    """
    Sprawdza, czy plik w katalogu contributions, który nie jest żadnym z plików składanych, kończy planowanie błędem InvalidTemplatePackError z nazwą packa i pliku (arch 11.5).
    Parametryzacja: literówka w wielkości liter, plik w podkatalogu.
    """
    frontend_pack = available_packs[normalized_config_data["frontend"]]
    create_contribution_files(frontend_pack, [file_name])

    with pytest.raises(InvalidTemplatePackError) as exc_info:
        create_plan(normalized_config_data, available_packs)

    assert exc_info.value.pack_name == frontend_pack.name
    assert file_name in exc_info.value.reason


@pytest.mark.parametrize("ports", [{"frontend": 3000, "backend": 8000, "database": 5432}, {"frontend": 3000, "backend": 8000}])
def test_create_generation_plan_lists_database_files_only_when_database_exists(normalized_config_data, available_packs, pack_file_factory, ports):
    """
    Sprawdza, czy pliki części database z packa backend-db trafiają do planu tylko wtedy, gdy znormalizowana konfiguracja ma port bazy danych (arch 2.3, 13.2).
    Parametryzacja: konfiguracja z portem database, konfiguracja bez portu database.
    W obu przypadkach pack backend-db ma pliki w katalogu database.
    """
    normalized_config_data["ports"] = ports
    normalized_config_data["envs"] = {part: part_envs for part, part_envs in normalized_config_data["envs"].items() if part in ports}
    pack_file_factory(available_packs[normalized_config_data["backend"]], ["backend/main.py", "database/init.sql"])

    plan = create_plan(normalized_config_data, available_packs)
    full_files = get_full_files(plan)

    if "database" in ports:
        assert full_files["database"] == {"database/init.sql"}
    else:
        assert "database" not in full_files


def test_create_generation_plan_returns_sorted_file_lists(normalized_config_data, available_packs, pack_file_factory):
    """Sprawdza, czy lista plików całościowych każdej części jest posortowana (arch 11.4)."""
    files = {
        "frontend": ["frontend/pages/b.vue", "frontend/app.vue", "frontend/pages/a.vue", "frontend/nuxt.config.ts"],
        "backend": ["backend/z.py", "backend/app/main.py", "backend/a.py", "backend/m.py"],
        "database": ["database/b.sql", "database/a.sql"],
    }
    pack_file_factory(available_packs[normalized_config_data["frontend"]], files["frontend"])
    pack_file_factory(available_packs[normalized_config_data["backend"]], files["backend"] + files["database"])

    plan = create_plan(normalized_config_data, available_packs)

    assert {part: source_files.files for part, source_files in plan.full_files.items()} == {part: sorted(Path(path) for path in paths) for part, paths in files.items()}


def test_create_generation_plan_is_deterministic(normalized_config_data, available_packs, pack_file_factory):
    """Sprawdza, czy dwa plany z tej samej znormalizowanej konfiguracji i tych samych template packów są równe (arch 11.3, 2.22)."""
    pack_file_factory(available_packs[normalized_config_data["frontend"]], FULL_FILES["frontend"])
    pack_file_factory(available_packs[normalized_config_data["backend"]], FULL_FILES["backend"] + FULL_FILES["database"])

    first_plan = create_plan(normalized_config_data, available_packs)
    second_plan = create_plan(normalized_config_data, available_packs)

    assert second_plan == first_plan


def test_create_generation_plan_lists_only_files_from_part_dirs(normalized_config_data, available_packs, pack_file_factory):
    """Sprawdza, czy pliki leżące w roocie katalogu template, poza katalogami części, nie trafiają do plików całościowych (arch 13.2)."""
    pack_file_factory(available_packs[normalized_config_data["backend"]], ["backend/main.py", "README.md", "notes.txt"])

    plan = create_plan(normalized_config_data, available_packs)

    assert get_full_files(plan) == {"frontend": set(), "backend": {"backend/main.py"}, "database": set()}


def test_create_generation_plan_excludes_part_dev_docker_compose(normalized_config_data, available_packs, pack_file_factory):
    """
    Sprawdza, czy deweloperski docker-compose.yml z katalogu części, np. backend/docker-compose.yml, nie trafia do plików całościowych (arch 13.2).
    README.md z tego samego katalogu trafia, bo jest zwykłym plikiem całościowym.
    """
    pack_file_factory(available_packs[normalized_config_data["frontend"]], ["frontend/docker-compose.yml", "frontend/README.md"])
    pack_file_factory(available_packs[normalized_config_data["backend"]], ["backend/docker-compose.yml", "backend/README.md"])

    plan = create_plan(normalized_config_data, available_packs)

    assert get_full_files(plan) == {"frontend": {"frontend/README.md"}, "backend": {"backend/README.md"}, "database": set()}


def test_create_generation_plan_includes_tracked_and_new_not_ignored_files(normalized_config_data, available_packs, pack_file_factory):
    """
    Sprawdza, czy do plików całościowych trafiają pliki śledzone przez gita oraz nowe pliki, których git nie ignoruje (arch 11.4).
    Część plików jest dodana do indeksu gita, a część jest nowa.
    """
    backend_pack = available_packs[normalized_config_data["backend"]]
    pack_file_factory(backend_pack, ["backend/main.py"])
    pack_file_factory(backend_pack, ["backend/new_module.py"], tracked=False)

    plan = create_plan(normalized_config_data, available_packs)

    assert get_full_files(plan)["backend"] == {"backend/main.py", "backend/new_module.py"}


def test_create_generation_plan_excludes_ignored_files(normalized_config_data, available_packs, pack_file_factory, git_repo):
    """
    Sprawdza, czy pliki ignorowane przez .gitignore, np. venv, cache albo lokalny .env, nie trafiają do plików całościowych (arch 11.4).
    .gitignore leży w roocie repozytorium, tak jak w repozytorium generatora.
    """
    (git_repo / ".gitignore").write_text("venv/\n__pycache__/\n.env\n", encoding="utf-8")
    backend_pack = available_packs[normalized_config_data["backend"]]
    pack_file_factory(backend_pack, ["backend/main.py", "backend/.env.example"])
    pack_file_factory(backend_pack, ["backend/venv/lib/site.py", "backend/__pycache__/main.cpython-313.pyc", "backend/.env"], tracked=False)

    plan = create_plan(normalized_config_data, available_packs)

    assert get_full_files(plan)["backend"] == {"backend/main.py", "backend/.env.example"}


def test_create_generation_plan_excludes_deleted_tracked_files(normalized_config_data, available_packs, pack_file_factory):
    """Sprawdza, czy plik śledzony przez gita, ale usunięty z dysku, nie trafia do plików całościowych (arch 11.4)."""
    backend_pack = available_packs[normalized_config_data["backend"]]
    pack_file_factory(backend_pack, ["backend/main.py", "backend/old_module.py"])
    (backend_pack.path / "backend" / "old_module.py").unlink()

    plan = create_plan(normalized_config_data, available_packs)

    assert get_full_files(plan)["backend"] == {"backend/main.py"}


@pytest.mark.parametrize("repo_dir_name", ["Jan Kowalski", "Rafał"])
def test_create_generation_plan_handles_special_characters_in_pack_path(normalized_config_data, available_packs, pack_file_factory, repo_dir_name):
    """
    Sprawdza, czy template pack leżący pod ścieżką ze spacją albo polskimi znakami daje te same listy plików całościowych co pod zwykłą ścieżką.
    Parametryzacja: katalog ze spacją, np. Jan Kowalski, katalog z polskimi znakami, np. Rafał.
    Parametryzacja nadpisuje fixture repo_dir_name, więc repozytorium z packami leży w katalogu o tej nazwie.
    """
    backend_pack = available_packs[normalized_config_data["backend"]]
    pack_file_factory(available_packs[normalized_config_data["frontend"]], FULL_FILES["frontend"])
    pack_file_factory(backend_pack, FULL_FILES["backend"] + FULL_FILES["database"])

    plan = create_plan(normalized_config_data, available_packs)

    assert repo_dir_name in str(backend_pack.path)
    assert get_full_files(plan) == {part: set(paths) for part, paths in FULL_FILES.items()}


@pytest.mark.parametrize("git_problem", ["git_not_installed", "pack_outside_git_repo"])
def test_create_generation_plan_raises_when_git_is_not_available(normalized_config_data, available_packs, git_repo, monkeypatch, git_problem):
    """
    Sprawdza, czy brak gita kończy się błędem GeneratorError z informacją, co jest nie tak, a nie surowym wyjątkiem z subprocess.
    Parametryzacja: brak gita w systemie, generator pobrany jako ZIP, czyli template pack poza repozytorium gita.
    Bez repozytorium katalog nad nim jest granicą szukania repozytorium przez gita, żeby git nie znalazł repozytorium, w którym leży katalog tymczasowy.
    """
    if git_problem == "git_not_installed":
        monkeypatch.setenv("PATH", "")
    else:
        shutil.rmtree(git_repo / ".git")
        monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(git_repo.parent))

    with pytest.raises(GeneratorError) as pr:
        create_plan(normalized_config_data, available_packs)

    assert "git" in str(pr.value).lower()
