# Standard obsługi błędów

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, co pack robi, gdy coś się nie uda: co dostaje klient API, co widzi użytkownik i kiedy wolno złapać wyjątek. Bez wspólnej reguły każdy endpoint i każda strona reagują po swojemu, a błąd w kodzie wygląda tak samo jak złe hasło.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii. Które to packi, mówi `docs/standards/README.md`. Mechanizmy konkretnego frameworka, którymi pack spełnia te reguły, opisuje plan packa i README części.

Czego tu nie ma:

- kody i treści odpowiedzi - to `2-specyfikacja.md` rozdz. 10,
- miejsce w kodzie, które zamienia błąd na odpowiedź albo komunikat - to `standard_architecture.md`,
- poziom i treść wpisu w logu - to `standard_logging.md`,
- ograniczenia w bazie i transakcje - to `standard_database.md`,
- błędna konfiguracja przy starcie - to `standard_config.md`.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`.

## Trzy rodzaje błędów

| Rodzaj                   | Przykład                                 | Co robi backend                                       |
| ------------------------ | ---------------------------------------- | ----------------------------------------------------- |
| błąd klienta             | złe dane, złe hasło, zajęty email        | zwraca 4xx z kontraktu, nie traktuje tego jako awarii |
| niedostępna zależność    | baza danych nie odpowiada                | zwraca 503 w endpointach health, a w pozostałych 500  |
| błąd w kodzie lub danych | wyjątek, którego nikt się nie spodziewał | zwraca 500 i zapisuje w logu pełny ślad wyjątku       |

O rodzaju decyduje przyczyna, a nie typ wyjątku. Ten sam wyjątek biblioteki może znaczyć złe dane od klienta albo błąd w packu.

## Odpowiedzi backendu

- Logika aplikacji rzuca błąd o nazwie z domeny, np. że użytkownik już istnieje. Odpowiedź HTTP buduje z niego jedno wspólne miejsce.
- Kształt z `2-specyfikacja.md` rozdz. 10.1 ma każdy błąd, także ten, który framework zwraca sam: nieudana walidacja, niepoprawny JSON, nieznana ścieżka, zła metoda i nieobsłużony wyjątek. Domyślna strona błędu w HTML łamie kontrakt.
- Odpowiedź nie zawiera treści wyjątku, zapytania, ścieżki pliku ani wartości konfiguracji. Szczegóły są w logu.
- Odpowiedź nie mówi więcej, niż pozwala kontrakt. Nie wskazuje pola, które nie przeszło walidacji, ani tego, czy przy logowaniu zawiódł email, czy hasło.

## Łapanie wyjątków

Wyjątek łapie się tylko tam, gdzie kod umie na niego zareagować. Pozostałe dochodzą do wspólnego miejsca, które robi z nich 500.

- Łapie się konkretny typ i tylko wokół wywołania, które może go rzucić. Szeroki blok przykrywa błędy, o których autor nie pomyślał.
- Wyjątek zamieniany na inny zachowuje pierwotną przyczynę, żeby było ją widać w logu.
- Nie ma pustej obsługi wyjątku ani wartości zastępczej, która udaje wynik. Brak danych i błąd to dwie różne rzeczy.

## Błędy we frontendzie

Klient HTTP rozróżnia trzy sytuacje, a strony dostają je już rozróżnione:

- błąd z kontraktu, który strona umie pokazać, np. zajęty email,
- inna odpowiedź z błędem, czyli awaria po stronie backendu,
- brak odpowiedzi, np. wyłączony backend albo przekroczony limit czasu.

Każda z nich kończy się widocznym komunikatem i formularzem gotowym do ponownej próby. Nieudane żądanie nie zostawia strony w stanie ładowania ani bez żadnej reakcji.

Użytkownik widzi komunikat frontendu, a nie surowe `detail` z API ani treść wyjątku.

Status 401 ma dwa znaczenia. Przy logowaniu to złe dane, a w chronionym endpoincie nieważny token. Drugi przypadek obsługuje jedno miejsce, wspólne dla wszystkich stron.

Treść komunikatów oraz to, co się dzieje po wygaśnięciu tokena, są pytaniami blokującymi z `standard_agentic_workflow.md` rozdz. 2.3.

## Limity czasu i ponawianie

Każde wywołanie, które czeka na coś poza procesem, ma limit czasu ustawiony w packu. Dotyczy to połączenia z bazą i żądań frontendu do API. Bez limitu zawieszona baza zawiesza też odpowiedź, a użytkownik czeka bez końca.

Limit połączenia z bazą jest krótszy niż limit healthchecku w compose. Inaczej `GET /health/ready` nie zdąży odpowiedzieć, że baza nie działa.

Żądanie, które coś zapisuje, nie jest ponawiane automatycznie, bo pierwsza próba mogła się udać, a zgubiła się tylko odpowiedź. Jeśli biblioteka domyślnie ponawia żądania, plan mówi, które i ile razy.

Kolejki i zadania w tle z własnym ponawianiem są poza specyfikacją, więc wymagają najpierw mojej decyzji o zakresie.

## Testy błędów

Testy backendu przechodzą przez:

- każdy błąd wymieniony w kontrakcie, z porównaniem statusu i całego body,
- nieznaną ścieżkę i nieobsłużony wyjątek, z dowodem, że jego treść nie trafia do odpowiedzi,
- niedziałającą bazę danych w endpointach health.

Testy frontendu przechodzą przez wszystkie trzy sytuacje rozróżniane przez klienta HTTP.

## Checklista

- Czy każdy błąd, także domyślny błąd frameworka, ma kształt z kontraktu?
- Czy odpowiedź nie zdradza szczegółów wyjątku ani więcej, niż pozwala kontrakt?
- Czy każdy blok łapiący wyjątek ma konkretny typ, wąski zakres i świadomą reakcję?
- Czy żaden błąd nie jest ukryty za pustą obsługą albo wartością zastępczą?
- Czy frontend odróżnia błąd z kontraktu, awarię backendu i brak odpowiedzi?
- Czy każde nieudane żądanie kończy się komunikatem, a nie stanem ładowania?
- Czy wywołania poza proces mają limit czasu, a limit bazy jest krótszy niż limit healthchecku?
- Czy żądania, które coś zapisują, nie są ponawiane automatycznie?
- Czy testy przechodzą przez wszystkie błędy z kontraktu, nieobsłużony wyjątek i niedziałającą bazę?
