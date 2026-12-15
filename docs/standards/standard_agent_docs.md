# Standard dokumentów agenta

Stan dokumentu: 2026-12-15

## Po co ten dokument

Opisuje, co wolno zapisać w każdym artefakcie inicjatywy i w pamięci `agent_docs/memory/`. Każdy plik ma jeden rodzaj treści. Dzięki temu wiadomo, gdzie szukać decyzji, a gdzie przebiegu, i żadna informacja nie żyje w dwóch miejscach.

## Zakres i granice

Kolejność faz, kategorie ryzyka, regulator i archiwum opisuje `standard_agentic_workflow.md`. Szablony sekcji są w skillach. Formatowanie opisuje `standard_formatting.md`.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`. Jednostką jest inicjatywa.

## Artefakty inicjatywy

| Plik         | Co zawiera                                       | Czego nie zawiera                      | Czy się zmienia                         |
| ------------ | ------------------------------------------------ | -------------------------------------- | --------------------------------------- |
| `SEED.md`    | moje zgłoszenie, dosłownie, ze źródłem           | interpretacji i poprawionych literówek | nie                                     |
| `SHAPE.md`   | problem, zakres, reguły i odpowiedzi z wywiadu   | wyboru bibliotek i struktury kodu      | do zamknięcia wywiadu                   |
| `PRD.md`     | co i dlaczego, z kryteriami akceptacji           | ścieżek, funkcji, migracji, bibliotek  | do akceptacji                           |
| `PLAN.md`    | jak, z faktami ze źródłem i krokami              | przebiegu prac                         | po akceptacji tylko odpowiedzi na braki |
| `REVIEW.md`  | przebieg, odstępstwa, wyniki review, linię stanu | wiedzy, która ma przetrwać inicjatywę  | tylko dopisywanie                       |
| `PROMPTS.md` | moje prompty, dosłownie                          | odpowiedzi agenta                      | tylko dopisywanie i redakcja treści     |

### Seed

Seed jest punktem odniesienia: pokazuje, o co prosiłem na starcie, zanim cokolwiek zostało ustalone. Poprawiony seed przestaje nim być, dlatego zmiana zakresu idzie do `SHAPE.md`.

### Shape

Pytania z wywiadu i odpowiedzi trafiają do właściwej sekcji, a nie na osobną listę. Sekcja Podważenie własnych założeń nie może być pusta. Brak wątpliwości zwykle znaczy, że problem nie został jeszcze zrozumiany.

### PRD

PRD odwołuje się do `docs/phase-1-docs/` po identyfikatorze kryterium albo numerze rozdziału, zamiast przepisywać treść. Kopia rozjechałaby się ze źródłem przy pierwszej zmianie specyfikacji.

### Plan

Sekcja Fakty zawiera tylko to, co agent sprawdził, po jednym ustaleniu na punkt:

```text
- F-1. <twierdzenie>. Źródło: `<plik>:<linia>` | `<komenda>` -> <wynik> | <dokument> rozdz. <numer> | <adres strony, wersja>
- F-2. Założenie: <twierdzenie, którego nie dało się sprawdzić>, bo <powód>.
```

Wiedza modelu o frameworku nie jest źródłem. Ustalenie o Nuxcie albo Django wskazuje oficjalną dokumentację dla wersji z manifestu albo zachowanie sprawdzone przebiegiem.

Decyzje mają identyfikatory `D-1`, `D-2`, żeby `REVIEW.md` mógł się do nich odwołać.

### Review

Wpis ma datę w nagłówku i mówi, co się stało, jaka decyzja zapadła i kto ją podjął. Po review zapisuje się werdykt razem z zakresem, który obejmuje. Wcześniejszych wpisów się nie poprawia, także gdy okazały się błędne: błąd prostuje nowy wpis.

## Pamięć

`agent_docs/memory/` trzyma wiedzę o repozytorium, która przyda się w następnych zadaniach. Nie zastępuje pamięci osobistej Claude Code, w której są preferencje i sposób współpracy.

Ścieżka wynika ze ścieżki opisywanego kodu: `agent_docs/memory/<pack>/<obszar>.md`, na przykład `agent_docs/memory/frontend_nuxt/auth.md`. Wiedza o całym packu idzie do `agent_docs/memory/<pack>/_wspolne.md`, a o kilku packach do `agent_docs/memory/_przekrojowe.md`. Plik powstaje razem z pierwszym wpisem.

```text
## YYYY-MM-DD - <krótki tytuł> (<INICJATYWA>)

- Co się zmieniło:
- Dlaczego:
- Wzorzec do powtórzenia:
- Ryzyko i uwagi:
```

Wpis powstaje, gdy:

- ten sam problem pojawił się drugi raz,
- zachowanie narzędzia albo frameworka jest nieoczywiste i następny agent odkrywałby je od zera,
- zapadła decyzja, która wiąże następne zmiany.

Wpisu nie robi się z jednorazowego zdarzenia, z ogólnej porady ani z czegoś, co widać w kodzie. Wpisy się dopisuje. Nieaktualny wpis prostuje nowy, z odwołaniem do daty poprzedniego.

## Checklista

- Czy seed jest dosłowny i niezmieniony od zapisania?
- Czy PRD nie zawiera rozwiązań technicznych ani przepisanej specyfikacji?
- Czy każdy fakt w planie ma źródło albo jest nazwany założeniem?
- Czy `REVIEW.md` i pamięć były tylko dopisywane?
- Czy wpis w pamięci przyda się poza tą inicjatywą?
