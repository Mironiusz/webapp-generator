# Mapa standardów

Stan dokumentu: 2026-12-15

Ten katalog zbiera standardy, według których agent buduje template packi Nuxta i Django. Ta mapa jest punktem wejścia: mówi, co otworzyć przed zadaniem, gdzie standard obowiązuje i co z nim wygrywa.

## Kolejność źródeł

1. `docs/phase-1-docs/` - specyfikacja, kryteria akceptacyjne i architektura. Mówią, co ma powstać.
2. Natywny sposób frameworka, czyli jego oficjalna dokumentacja dla wersji z manifestu packa. Wynika z `4-architektura.md` rozdz. 4.5.
3. Standardy z tego katalogu.

Standard, który przegrywa z punktem 1 albo 2, nie blokuje zmiany. Plan zapisuje to w `## Decyzje`, z nazwą standardu i źródłem, które wygrało. Gdy to samo odstępstwo wraca, poprawia się standard.

## Gdzie standardy obowiązują

Wspólna reguła odstępstwa dla wszystkich standardów:

- `template_packs/frontend_nuxt/` i `template_packs/backend_django_postgres/` nie mają zastanego kodu, więc obowiązują w nich w pełni od pierwszego pliku,
- `.claude/`, `docs/standards/`, `plans/` i `agent_docs/` podlegają standardom, które ich dotyczą, np. dokumentacji i formatowania,
- generator, jego testy i pack FastAPI są poza zakresem. Mają własną konfigurację narzędzi w `pyproject.toml` i własne dokumenty, a niezgodność ze standardem nie jest w nich błędem.

Standard może tę regułę doprecyzować w swojej sekcji Reguła odstępstwa.

## Standard nie zależy od packa

Standard opisuje regułę, która obowiązuje każdy pack, także taki, którego jeszcze nie ma. Nowy pack nie może wymagać zmiany standardu.

- Standard nie wymienia konkretnych packów ani ich plików i nie ma kolumn na technologie. Podział na backend i frontend jest w porządku.
- Reguła, która zależy od języka, np. pisownia nazw, może być podana osobno dla Pythona i TypeScriptu.
- Nazwa narzędzia albo frameworka może być tylko przykładem, bez którego reguła nadal działa.
- Mechanizmy i pułapki konkretnego frameworka opisuje plan packa, a po implementacji README części.

Które packi są objęte standardami, mówi tylko ta mapa.

## Standardy

| Plik                           | Za co odpowiada                                                 |
| ------------------------------ | --------------------------------------------------------------- |
| `standard_agentic_workflow.md` | łańcuch od seeda do review, kategorie ryzyka, archiwum, prompty |
| `standard_agent_docs.md`       | format artefaktów inicjatywy i pamięci `agent_docs/memory`      |
| `standard_review.md`           | poziomy przebiegu, mapa sprawdzeń, werdykty, Definition of Done |
| `standard_architecture.md`     | podział kodu packa, miejsce decyzji, test rozszerzalności       |
| `standard_code_quality.md`     | komendy sprawdzające pack, typy, komentarze, złożoność          |
| `standard_config.md`           | pliki środowiskowe, odczyt i walidacja konfiguracji, sekrety    |
| `standard_database.md`         | model użytkownika, migracje, zapytania, baza w Dockerze         |
| `standard_documentation.md`    | README packa i części, docstringi, ton prozy                    |
| `standard_errors.md`           | błędy w API i we frontendzie, łapanie wyjątków, limity czasu    |
| `standard_formatting.md`       | formatowanie kodu i markdownu, znaki zakazane                   |
| `standard_logging.md`          | poziomy, treść wpisu, dane, których nie ma w logu               |
| `standard_naming.md`           | skąd biorą się nazwy, język nazw, nazwy w compose               |
| `standard_security.md`         | hasła, token, dane od klienta, porty i CORS, skany              |
| `standard_tests.md`            | rodzaje testów, skąd biorą się przypadki, atrapy, happy path    |

## Co otworzyć przed zadaniem

| Zadanie                                          | Dokumenty                                                        |
| ------------------------------------------------ | ---------------------------------------------------------------- |
| Nowa inicjatywa                                  | `standard_agentic_workflow.md` i skill `thesis-plan-shape`       |
| Zamknięcie, archiwum albo wznowienie inicjatywy  | `standard_agentic_workflow.md` rozdz. 3                          |
| Dokumentowanie promptów                          | `standard_agentic_workflow.md` rozdz. 4 i skill `thesis-prompts` |
| Ocena gotowości zmiany                           | `standard_review.md` i skill `thesis-dod-review`                 |
| Format template packa, manifest, contributions   | `4-architektura.md` rozdz. 11, 13 i 14                           |
| Podział kodu packa, nowa warstwa albo biblioteka | `standard_architecture.md` i `standard_naming.md`                |
| Kod packa, makefile i konfiguracja narzędzi      | `standard_code_quality.md`                                       |
| Endpoint, request, response albo błąd API        | `2-specyfikacja.md` rozdz. 10 i `standard_errors.md`             |
| Wpis w logu, dane użytkownika w logu             | `standard_logging.md`                                            |
| Frontend, ekrany i przepływ użytkownika          | `2-specyfikacja.md` rozdz. 9.1                                   |
| Użytkownik, hasło, schemat bazy                  | `2-specyfikacja.md` rozdz. 9.3 i 11 oraz `standard_database.md`  |
| Logowanie, token, CORS, nowa zależność           | `standard_security.md`                                           |
| Pliki środowiskowe, porty, sekrety               | `4-architektura.md` rozdz. 14.5 i `standard_config.md`           |
| Testy packa                                      | `2-specyfikacja.md` rozdz. 13 i `standard_tests.md`              |
| README packa, docstringi                         | `standard_documentation.md`                                      |
| Praca nad czymś, co było już zmieniane           | `agent_docs/memory/`, jeśli jest wpis                            |
| Gotowy przykład packa                            | `template_packs/backend_fastapi_sqlite/`                         |

Gdy po przeczytaniu dokumentów kontrakt nadal jest niejednoznaczny, to pytanie do użytkownika.

## Granice nierozstrzygnięte

Tematy, w których reguły świadomie jeszcze nie ma. Nie rozstrzygaj ich domysłem.

- Wersja TypeScriptu w packu Nuxta: manifest podaje 7.0, a parser, z którego korzysta `@nuxt/eslint`, deklaruje zgodność z wersjami poniżej 6.1. Trzeba sprawdzić przebiegiem, czy `lint` i `typecheck` działają z wersją z manifestu, zanim powstanie kod.
- Testy integracyjne frontendu z backendem (KA-TEST-04): dokumenty nie mówią, czy wołają działający backend i czy należą do `make test`. Rozstrzyga to plan packa frontendu, po pytaniu do mnie.
- Forma dokumentowania promptów w pracy: `PROMPTS.md` jest moją propozycją do potwierdzenia z promotorem.
