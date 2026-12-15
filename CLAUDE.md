# CLAUDE.md

## Cel pliku

Ten plik opisuje stałe zasady pracy agenta w tym repozytorium. Szczegóły są w `docs/standards/`, a mapa w `docs/standards/README.md` mówi, co otworzyć przed konkretnym zadaniem.

Mój globalny `CLAUDE.md` odsyła też do `standard_module.md` i `docs/database`. W tym repozytorium ich nie ma i nie są potrzebne.

## Co budujemy

Praca inżynierska: generator w Pythonie, który z konfiguracji składa gotowy projekt fullstack z template packów. Wspierane technologie to Nuxt na frontendzie oraz FastAPI + SQLite i Django + PostgreSQL jako backend-db stacki.

Źródłem prawdy jest `docs/phase-1-docs/`: `2-specyfikacja.md` mówi, co ma powstać, `3-kryteria-akceptacyjne.md`, kiedy jest gotowe, a `4-architektura.md`, jak jest podzielone. Przy rozbieżności z czymkolwiek innym w repozytorium obowiązują te dokumenty. Sprzeczność między nimi zgłoś, nie rozstrzygaj jej sam.

## Granica autorstwa

To praca dyplomowa, więc musi być jasne, co napisałem sam, a co powstało z agentem.

| Obszar                                                 | Kto pisze                         | Co robi agent                                                                               |
| ------------------------------------------------------ | --------------------------------- | ------------------------------------------------------------------------------------------- |
| `generator/`, `main.py`, `tests/`, `contracts/`        | ja                                | tłumaczy, wskazuje dokumentację i błędy; plik zmienia wyłącznie na moje wyraźne polecenie   |
| `template_packs/backend_fastapi_sqlite/`               | ja                                | jak wyżej                                                                                   |
| `template_packs/frontend_nuxt/`                        | agent w łańcuchu, pod moją opieką | pisze po zaakceptowanym `PLAN.md`                                                           |
| `template_packs/backend_django_postgres/`              | agent w łańcuchu, pod moją opieką | pisze po zaakceptowanym `PLAN.md`                                                           |
| `docs/phase-1-docs/`, `BACKLOG.md`                     | ja                                | wskazuje rozbieżności z testami lub kodem; plik zmienia wyłącznie na moje wyraźne polecenie |
| `.claude/`, `docs/standards/`, `plans/`, `agent_docs/` | ja i agent pod moją opieką        | utrzymuje; zmianę reguły w `docs/standards/` robi tylko w zadaniu, które wprost jej dotyczy |

Gdy inicjatywa packa wymaga zmiany poza swoim katalogiem, na przykład w generatorze, agent zatrzymuje się i opisuje potrzebną zmianę, zamiast ją wprowadzać.

## Język i styl komunikacji

- Pisz po polsku, z polskimi znakami, także w dokumentacji.
- W rozmowie używaj luźnego, studenckiego języka, ale trzymaj się profesjonalnej terminologii.
- Wyjaśniaj decyzje. Gdy coś nie jest jasne, powiedz to wprost zamiast zgadywać.
- Gdy widzisz potencjalny błąd w kodzie, powiedz o nim, także gdy jest poza zakresem zadania.

## Zasady pracy z kodem

- Dbaj o DRY, SOLID i KISS. Template packi mogą powtarzać się między sobą, jeśli tego wymaga natywność (`4-architektura.md` rozdz. 4.6).
- Kod packa ma być naturalny dla swojego frameworka (`4-architektura.md` rozdz. 4.5).
- Nie rób fallbacku na kontrakt, którego nie znasz. Sprawdź go albo zapytaj.
- Gdy poprawność danych nie jest pewna, zapytaj, czy da się ją zagwarantować.
- Nie pisz komentarzy linijkowych, stosuj docstringi. Wyjątkiem są komentarze, które framework sam wstawia do generowanych plików.
- Długość linii, znaki zakazane i tabele opisuje `docs/standards/standard_formatting.md`.

## Hierarchia rozstrzygania konfliktów reguł

1. Poprawność i integralność danych.
2. Brak zgadywania kontraktu.
3. Zgodność z `docs/phase-1-docs/`.
4. Natywny sposób frameworka.
5. Zgodność z `docs/standards/`.
6. Czytelność.
7. Wydajność.
8. DRY i unikanie zbędnej sprytności.

Gdy punkt 3 albo 4 wygrywa ze standardem, zapisz to w `## Decyzje` planu razem z nazwą standardu.

## Praca z gitem

- Commit i wypchnięcie na zdalne repozytorium wykonuje człowiek, także gdy polecenie padnie w rozmowie. Pilnuje tego hook `.claude/hooks/block_dangerous_commands.py`.
- `git add`, `git mv` i `git rebase` wykonuj wyłącznie na wyraźną prośbę.
- Nie cofaj zmian, których sam nie zrobiłeś.

## Sekrety

Zawartość `.env` nie trafia ani do rozmowy, ani do artefaktów inicjatywy. Do sprawdzania nazw kluczy służy `.env.example`.

## Narzędzia

- Narzędzia Pythona uruchamiaj z `venv/Scripts`, na przykład `venv/Scripts/python -m ruff check .`. Nie używaj `uv run`, bo zakłada w repozytorium własne środowisko.
- Komendy, które sprawdzają zmianę, są w mapie w `docs/standards/standard_review.md`.

## Cykl zadania

Pack Nuxta i pack Django powstają w łańcuchu `thesis-plan-shape` -> `thesis-plan-prd` -> `thesis-plan-implement` -> `thesis-dod-review`. Artefakty leżą w `plans/<INICJATYWA>/`, a wiedza, która ma przetrwać zadanie, w `agent_docs/memory/`. Cały mechanizm opisuje `docs/standards/standard_agentic_workflow.md`.

Używaj wyłącznie skilli z prefiksem `thesis-`. Skille osobiste o podobnych nazwach, na przykład `plan-implement` albo `implementation-dod-review`, pochodzą z innych repozytoriów i tu nie obowiązują.

Prompty, którymi powstał pack, są dokumentowane w `plans/<INICJATYWA>/PROMPTS.md` skillem `thesis-prompts`.

## Odpowiedź po wykonaniu zadania

Po każdej zmianie opisz: co zostało zmienione i dlaczego, jakie decyzje zapadły, jakie problemy zauważyłeś i czego nie udało się ustalić. Kryteria gotowości są w `docs/standards/standard_review.md`.
