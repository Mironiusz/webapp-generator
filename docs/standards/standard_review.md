# Standard review i Definition of Done

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, kiedy zmiana zrobiona z agentem jest gotowa i jak się to sprawdza. Review ocenia kod i wyniki przebiegów. Plik `REVIEW.md` inicjatywy jest czymś innym: to dziennik, w którym wynik review jest jednym z wpisów.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii. Które to packi, mówi `docs/standards/README.md`.

Czego tu nie ma:

- reguły, które review sprawdza - są w pozostałych standardach,
- miejsce review w łańcuchu i zamykanie inicjatywy - to `standard_agentic_workflow.md`,
- narzędzia konkretnego packa - ustala je plan packa, a opisuje README części.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`. Review przechodzi każda zmiana kodu w packu robionym z agentem, niezależnie od rozmiaru.

## Kto robi review

Review wykonuje skill `thesis-dod-review`. Woła go `thesis-plan-implement` po implementacji albo ja w dowolnym momencie.

Agent `thesis-dod-reviewer` robi to samo w osobnym kontekście, więc nie zna uzasadnień sesji, która pisała kod. Przydaje się przed zamknięciem inicjatywy. Ma ograniczoną liczbę kroków, więc dużą zmianę dostaje w częściach, np. osobno API, testy i dokumentację.

Review czyta i odpala komendy, ale niczego nie poprawia. Poprawki wprowadza sesja, która je zamówiła.

## Przebieg waży więcej niż odczyt

Kryterium, które da się sprawdzić uruchomieniem, sprawdza się uruchomieniem. Są dwa poziomy:

| Poziom               | Kiedy                                                                                                         | Co odpalić                                       |
| -------------------- | ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| część                | każda zmiana kodu                                                                                             | `make full-check` w katalogu części              |
| wygenerowany projekt | dodatkowo nowy pack i zmiana w API, ekranie, manifeście, contributions, Dockerfile lub plikach środowiskowych | generator i weryfikacja projektu, który utworzył |

Wygenerowany projekt sprawdza się razem z packiem drugiego typu. Weryfikację opisuje `4-architektura.md` rozdz. 15. Kroki, których generator jeszcze nie odpala, reviewer wykonuje w wygenerowanym projekcie ręcznie.

Zmianę na ekranie ogląda się też w przeglądarce, razem ze stanem błędu i z wyłączonym backendem. Testy nie powiedzą, że komunikatu nie widać.

Narzędzia odpalone w katalogu głównym repozytorium pomijają `template_packs/`, więc zielony wynik stamtąd nic nie mówi o packu.

Gdy środowiska nie da się podnieść, raport mówi, czego nie sprawdzono i dlaczego.

## Mapa sprawdzeń

`make full-check` sprawdza mechaniczną część standardów. Tabela podaje to, co dochodzi poza nim. Checklistę wybranego standardu reviewer przechodzi zawsze, także gdy komendy są zielone.

| Standard                       | Co dochodzi                                                                    |
| ------------------------------ | ------------------------------------------------------------------------------ |
| `standard_agentic_workflow.md` | po zmianie w `.claude/`: `venv/Scripts/python -m pytest .claude`               |
| `standard_agent_docs.md`       | tylko checklista                                                               |
| `standard_review.md`           | tylko checklista                                                               |
| `standard_architecture.md`     | test rozszerzalności przy nowym packu i zmianie podziału kodu                  |
| `standard_code_quality.md`     | porównanie konfiguracji narzędzi z poprzednią, czy nic nie zostało poluzowane  |
| `standard_config.md`           | przy zmianie sekretów start z `.env.example`, który ma się nie udać            |
| `standard_database.md`         | migracja pustej bazy                                                           |
| `standard_documentation.md`    | komendy z README uruchomione po kolei                                          |
| `standard_errors.md`           | wywołanie błędu, którego dotyczy zmiana, i odczytanie całej odpowiedzi         |
| `standard_formatting.md`       | `make lint` w katalogu głównym i komendy ze standardu                          |
| `standard_logging.md`          | odczytanie logu po przebiegu                                                   |
| `standard_naming.md`           | tylko checklista                                                               |
| `standard_security.md`         | na działającym projekcie: adresy wystawionych portów i użytkownik w kontenerze |
| `standard_tests.md`            | `make happy-path` dwa razy pod rząd na tym samym projekcie                     |

Reviewer wybiera standardy, których zmiana dotyka. Pozostałe wymienia jedną linią z powodem, żeby było widać, że pominął je świadomie.

## Ustalenia

| Rodzaj       | Co to jest                                                                           |
| ------------ | ------------------------------------------------------------------------------------ |
| bloker       | czerwony przebieg, złamane kryterium akceptacji, kontrakt albo reguła bezpieczeństwa |
| ryzyko       | działa, ale zawiedzie w konkretnej sytuacji, albo czegoś nie dało się sprawdzić      |
| poprawka     | złamana reguła standardu, która nie zmienia działania, np. brak docstringa           |
| usprawnienie | lepsze rozwiązanie, którego nie wymaga żadna reguła                                  |

Blokerem jest też:

- poprawka obok przyczyny bez powodu zapisanego w planie (`standard_agentic_workflow.md` rozdz. 2.6),
- zmiana poza katalogiem packa bez mojej zgody,
- wyciszone narzędzie, pominięty test albo osłabiona asercja, dzięki którym przebieg jest zielony.

Każde ustalenie ma ścieżkę z linią, powód i sytuację, w której problem wystąpi. Review nie zgłasza:

- przepisań, których zmiana nie wymaga,
- gustu bez nazwanego ryzyka, przy czym reguła zapisana w standardzie nie jest gustem,
- problemów zastanych poza zakresem, chyba że utrudniają ocenę zmiany. Taki problem agent proponuje mi do sekcji Odłożone w `BACKLOG.md`.

## Raport

1. Ustalenia według rodzaju, od blokerów.
2. Weryfikacja: standardy i przebiegi z jednym ze stanów: sprawdzono komendą, z wynikiem; sprawdzono ręcznie; nie dotyczy, z powodem; niesprawdzone, z powodem.
3. Werdykt z zakresem, który obejmuje: cała inicjatywa, jej część albo wskazane pliki.

| Werdykt                   | Kiedy                                                            |
| ------------------------- | ---------------------------------------------------------------- |
| `ready`                   | przebiegi zielone, najwyżej usprawnienia                         |
| `ready after minor fixes` | przebiegi zielone, zostały poprawki albo ryzyka do mojej decyzji |
| `not ready`               | jest bloker                                                      |

Po poprawkach odpala się ponownie przebiegi, których dotyczyły, i dopisuje wynik do `REVIEW.md`. Nowe review jest potrzebne, gdy poprawka zmieniła coś poza zgłoszonym miejscem.

## Definition of Done

- Zmiana robi to, co `PLAN.md`, a odstępstwa są zapisane w `REVIEW.md`.
- Kryteria akceptacji, których dotyka zmiana, są rozliczone: te z PRD i te z `3-kryteria-akceptacyjne.md`.
- Przebieg na wymaganym poziomie jest zielony.
- Standardy dotknięte zmianą są sprawdzone checklistą.
- Kod jest zgodny z DRY, SOLID i KISS i naturalny dla swojego frameworka.
- Nie ma fallbacków na nieznany kontrakt ani komentarzy linijkowych.
- Zmiana nie usunęła po drodze istniejącego testu, docstringa ani fragmentu dokumentacji.
- Dokumentacja packa opisuje stan po zmianie.
- Odpowiedź końcowa mówi, co i dlaczego się zmieniło, jakie decyzje zapadły, jakie są ryzyka i czego nie ustalono.

## Checklista

- Czy odpalono przebieg na poziomie, którego wymaga zmiana?
- Czy każdy wybrany standard ma przejrzaną checklistę, a pominięty powód?
- Czy każde ustalenie ma rodzaj, ścieżkę z linią i sytuację, w której problem wystąpi?
- Czy raport mówi, czego nie sprawdzono?
- Czy werdykt podaje swój zakres?
