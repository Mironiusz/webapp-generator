# Standard pracy z agentem

Stan dokumentu: 2026-12-15

## 1. Po co ten dokument

Opisuje, jak zadanie przechodzi od zgłoszenia do gotowego kodu, gdy kod pisze agent: jakie są fazy, gdzie ja podejmuję decyzje i co zostaje po drodze na dysku. Łańcuch ma dwa cele. Pierwszy to kontrola: żadna linia kodu nie powstaje przed planem, który zaakceptowałem. Drugi to ślad: z artefaktów i promptów da się odtworzyć, jak powstał pack.

Kroki i szablony są w skillach w `.claude/skills/`. Format artefaktów opisuje `standard_agent_docs.md`, a review `standard_review.md`.

### Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`. Jednostką jest inicjatywa.

## 2. Łańcuch

### 2.1. Fazy i punkty kontrolne

| Faza          | Skill                   | Wynik                 | Kto przepuszcza dalej               |
| ------------- | ----------------------- | --------------------- | ----------------------------------- |
| seed i shape  | `thesis-plan-shape`     | `SEED.md`, `SHAPE.md` | ja, po zamkniętym wywiadzie         |
| PRD           | `thesis-plan-prd`       | `PRD.md`              | ja, akceptacją PRD                  |
| plan          | `thesis-plan-prd`       | `PLAN.md`             | ja, akceptacją planu                |
| implementacja | `thesis-plan-implement` | kod, `REVIEW.md`      | agent sam wywołuje review           |
| review        | `thesis-dod-review`     | raport i werdykt      | ja, decyzją o zamknięciu i commitem |

Każda granica faz jest miejscem, w którym widzę wynik i mogę zawrócić, więc skill kończy pracę i mówi, co można zawołać dalej, zamiast uruchamiać następny krok. Wyjątki są dwa:

- `thesis-plan-implement` sam wywołuje review, bo niesprawdzona implementacja nie jest skończona,
- moje jawne polecenie, żeby przejść dalej bez zatrzymania, znosi bramki między fazami na czas tego polecenia.

Akceptacja `PLAN.md` przed pierwszą zmianą kodu obowiązuje zawsze, także przy takim poleceniu.

### 2.2. Artefakty

Inicjatywa to katalog `plans/<INICJATYWA>/` z plikami `SEED.md`, `SHAPE.md`, `PRD.md`, `PLAN.md`, `REVIEW.md` i `PROMPTS.md`. Nazwy nie mają prefiksu, bo rozróżnia je katalog. Dwa zadania to dwa katalogi.

Stan pracy żyje w tych plikach, a nie w rozmowie. Skill wywołany na istniejącej inicjatywie wczytuje je i kontynuuje od pierwszej brakującej rzeczy.

### 2.3. Kategorie ryzyka blokującego

Pytanie z fazy shape, które dotyka jednej z tych kategorii, dostaje `Block: yes` i nazwę kategorii. PRD nie powstaje, dopóki na nie nie odpowiem. Agent nie zastępuje odpowiedzi domysłem.

Przy każdej kategorii stoi, gdzie agent szuka odpowiedzi, zanim zapyta:

1. Kontrakt HTTP API. Endpoint, pole, kod odpowiedzi albo treść błędu spoza `2-specyfikacja.md` rozdz. 10. Sprawdzenie: specyfikacja, testy w `contracts/`, zachowanie packa FastAPI.
2. Kontrakt danych i migracje. Pole użytkownika, ograniczenie, unikalność, kształt migracji. Sprawdzenie: `2-specyfikacja.md` rozdz. 11 i `4-architektura.md` rozdz. 12.3.
3. Token i sesja użytkownika. Gdzie frontend trzyma token, co się dzieje po jego wygaśnięciu, po wylogowaniu i po odświeżeniu strony. Sprawdzenie: `2-specyfikacja.md` rozdz. 9.1, 10.6 i 10.7.
4. Walidacja po obu stronach. Reguła pola, którą frontend i backend mogłyby sprawdzać inaczej, i to, co widzi użytkownik przy błędzie. Sprawdzenie: `2-specyfikacja.md` rozdz. 10, schemy packa FastAPI.
5. Sekrety i pliki środowiskowe. Nowa zmienna, jej plik, wartość domyślna, token portu. Sprawdzenie: `4-architektura.md` rozdz. 14.5.
6. Format template packa. Manifest, contributions, usługi compose, targety makefile, katalogi części, czyli wszystko, co czyta generator. Sprawdzenie: `4-architektura.md` rozdz. 11, 13 i 14, kod w `generator/`.
7. Wyjście poza pack. Zmiana w generatorze, w `contracts/`, w drugim packu albo w `docs/phase-1-docs/`. Tego nie da się rozstrzygnąć czytaniem, zawsze jest to pytanie.
8. Zależności i wersje. Nowa biblioteka albo inna wersja niż w manifeście. Sprawdzenie: manifest, oficjalna dokumentacja wersji, lista podatności.
9. Dane osobowe i hasła. Gdzie trafia email, hasło i hash: log, odpowiedź API, komunikat błędu, dane testowe. Sprawdzenie: `2-specyfikacja.md` rozdz. 10 i 11, `standard_logging.md`, `standard_security.md`.

Nazwy kategorii są też w skillu `thesis-plan-shape`. Zmiana listy dotyczy obu miejsc.

### 2.4. Regulator szczegółowości

Liczba `C:N` mówi, ile decyzji chcę podjąć sam. Podaję ją w seedzie, skill przepisuje ją do nagłówka `SHAPE.md` i stamtąd czytają ją kolejne fazy. Brak znaczy 80. Każdy próg zawiera niższe:

| Wartość | O co agent pyta dodatkowo                                                                |
| ------- | ---------------------------------------------------------------------------------------- |
| 0-19    | tylko pytania blokujące                                                                  |
| 20-39   | wybory, których cofnięcie oznacza przepisanie zrobionej pracy                            |
| 40-59   | wybory, które zmieniają zakres albo następne zadania                                     |
| 60-79   | granice zakresu, których nie nazwałem, i kierunek rozwiązania, gdy sensownych jest kilka |
| 80-99   | każda decyzja, która ma więcej niż jeden rozsądny wariant                                |
| 100     | dodatkowo techniczne szczegóły implementacji, niewyjaśnione w dokumentacji i standardach |

Regulator nie wyłącza pytań blokujących ani obowiązku sprawdzenia repozytorium przed pytaniem. Decyzję podjętą bez pytania agent oznacza w jej miejscu `[agent, C:N]`. Bez tego nie widać, co zdecydowałem ja, a co agent.

Zmianę wartości w trakcie zapisuje się w nagłówku, z jedną linią, od kiedy obowiązuje.

### 2.5. Tryb skrócony

Gdy fakty są już sprawdzone i zapisane w repozytorium, na przykład przyczyna błędu jest potwierdzona testem, shape i PRD się pomija, a `PLAN.md` powstaje od razu z `SEED.md`.

Kategorie ryzyka agent rozstrzyga wtedy sam w `## Decyzje`, każdą ze znacznikiem `[agent, C:N, kategoria: <nazwa>]` i ze źródłem albo słowem założenie. Przy prośbie o akceptację wymienia je na początku, więc akceptując plan, akceptuję też te decyzje. Wyjście poza pack dalej wymaga pytania.

Nowy pack nie kwalifikuje się do tego trybu, bo nie ma gotowego zestawu faktów.

### 2.6. Poprawka u źródła

Gdy istniejący kod daje zły wynik, poprawia się miejsce, w którym ten wynik powstaje. Dodatkowy krok, który naprawia wynik po fakcie, zostawia błąd w środku i utrudnia następną zmianę.

Za łatkę uznaje się krok sprzątający, dopasowanie awaryjne albo drugą kopię reguły, dodane obok kodu, który liczy źle. Łatka jest dopuszczalna, gdy:

- przyczyna leży poza repozytorium, na przykład w bibliotece,
- zobaczyłem wariant u źródła z jego kosztem i wybrałem łatkę.

Powód stoi w `## Miejsce poprawki` planu. Przed wyborem miejsca agent sprawdza w `git log`, czy ten fragment był już łatany z tej samej przyczyny. Gdy był, wcześniejsze łatki wchodzą do zakresu: plan je usuwa albo mówi, dlaczego zostają.

## 3. Zamknięcie, archiwum i wznowienie

`plans/` trzyma inicjatywy w toku, a `plans_finished/` zamknięte i anulowane.

Inicjatywę zamyka wyłącznie ostatnia linia w `REVIEW.md`:

```text
Stan: zamknięta, <powód>
Stan: anulowana, <powód>
```

Agent dopisuje ją, gdy cały zakres jest zrobiony, a `REVIEW.md` nie ma otwartych pozycji, albo na moje polecenie. Werdykt `ready` mówi o kodzie i sam niczego nie zamyka. Przy wątpliwości katalog zostaje w `plans/`, a agent pyta.

Po dopisaniu linii agent przenosi cały katalog do `plans_finished/` pod tą samą nazwą:

1. Sprawdza, że cel nie istnieje. Istniejący cel to pytanie, nigdy scalanie ani nadpisanie.
2. Zapisuje listę plików katalogu.
3. Przenosi go zwykłym `mv`, bez zmiany indeksu gita.
4. Porównuje listę plików w celu z zapisaną.
5. Poprawia odwołania do starej ścieżki w dokumentach i w kodzie. Seedów, promptów i dawnych wpisów w `REVIEW.md` i w pamięci nie zmienia, bo opisują stan ze swojej daty.

Wznowienie tej samej pracy to ten sam ruch w drugą stronę, na moje polecenie, z wpisem w `REVIEW.md`: data, powód i zakres. Nowy zakres dostaje nową inicjatywę.

## 4. Dokumentowanie promptów

Praca dyplomowa wymaga pokazania, jak powstała część zrobiona z agentem. Każda inicjatywa ma `PROMPTS.md`, który tworzy skill `thesis-prompts` z lokalnych transkryptów Claude Code.

Do pliku trafiają moje wiadomości, także te wysłane w trakcie pracy agenta, odpowiedzi na jego pytania i wywołania skilli. Każdy wpis ma datę, model, etap łańcucha i numer sesji. Treść jest dosłowna, razem z literówkami. Nie trafiają tam odpowiedzi agenta, wyniki narzędzi ani teksty dopisywane przez aplikację.

Zasady:

- plik dokumentuje jedną inicjatywę, więc obejmuje prompty od uruchomienia pierwszego skilla łańcucha w danej sesji,
- sesja łańcucha dotyczy jednej inicjatywy, a temat poboczny idzie do osobnej sesji,
- plik uzupełnia się na koniec każdej fazy, bo transkrypty leżą poza repozytorium i mogą zniknąć,
- kolejne uruchomienie tylko dopisuje brakujące wpisy, a istniejących nie rusza,
- przed commitem przeglądam nowe wpisy. Sekret, dane osobowe albo treść, która nie powinna trafić do pracy, zastępuję w treści wpisu notką `[usunięte: <powód>]`, a nagłówek zostawiam, bo bez niego wpis wróci przy następnym uruchomieniu,
- surowych transkryptów nie wrzuca się do repozytorium, bo zawierają wyniki narzędzi i ścieżki z mojego komputera.

## 5. Praca równoległa na jednym drzewie

W tym samym drzewie mogę pracować ja albo druga sesja. Czerwony test lub lint w miejscu, którego agent nie zmieniał, zaczyna się od sprawdzenia `git status` i czasu modyfikacji plików.

- Cudzej zmiany w toku agent nie naprawia i nie cofa, tylko mówi, co zobaczył.
- Przed krokiem, który kasuje albo nadpisuje pliki, sprawdza, czy ktoś ich właśnie nie zmienił.
- Dwie sesje nie piszą do tych samych plików.

## 6. Utrzymanie systemu

### 6.1. Skille i agent

| Nazwa                   | Rodzaj | Rola                                                  |
| ----------------------- | ------ | ----------------------------------------------------- |
| `thesis-plan-shape`     | skill  | wywiad i shape                                        |
| `thesis-plan-prd`       | skill  | PRD i plan                                            |
| `thesis-plan-implement` | skill  | implementacja zaakceptowanego planu                   |
| `thesis-dod-review`     | skill  | review zmiany                                         |
| `thesis-prompts`        | skill  | zapis promptów do `PROMPTS.md`                        |
| `thesis-dod-reviewer`   | agent  | to samo review w osobnym kontekście, tylko do odczytu |

Prefiks `thesis-` jest konieczny. Gdy skill osobisty z `~/.claude/skills/` ma tę samą nazwę co projektowy, Claude Code ładuje osobisty, bez ostrzeżenia. Nowy skill projektu też dostaje ten prefiks.

### 6.2. Hook komend

`.claude/hooks/block_dangerous_commands.py` uruchamia się przed każdą komendą powłoki. Blokuje:

- commit i wypchnięcie na zdalne repozytorium,
- operacje gita, które cofają zmiany w plikach,
- rekursywne kasowanie, z wyjątkiem `node_modules`, `.nuxt`, `.output` i `dist`,
- wypisanie pliku z sekretami i przeszukanie całego drzewa bez wykluczenia takich plików.

Gdy hook nie umie odczytać wejścia, też blokuje. Reguły dopasowują się do tekstu komendy, więc zakazana fraza w cudzysłowie również ją zatrzyma. Plik z takim tekstem zapisuje się narzędziem do edycji, nie powłoką.

Testy hooka i skryptu promptów są obok nich w `.claude/` i nie wchodzą do `make test`, bo nie sprawdzają generatora:

```bash
venv/Scripts/python -m pytest .claude
```

## 7. Checklista

- Czy `PLAN.md` był zaakceptowany przed pierwszą zmianą kodu?
- Czy każda kategoria ryzyka, której dotyka zadanie, ma moją odpowiedź albo w trybie skróconym znacznik ze źródłem?
- Czy decyzje podjęte bez pytania mają znacznik `[agent, C:N]`?
- Czy zmiana nie wyszła poza katalog packa bez zgody zapisanej w `REVIEW.md`?
- Czy `PROMPTS.md` jest uzupełniony po zakończonej fazie?
- Czy zamknięta inicjatywa ma linię stanu i leży w całości w `plans_finished/`?
- Czy zmiana numeracji rozdziałów tego dokumentu objęła skille i standardy, które je cytują?
