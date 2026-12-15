# Standard architektury packa

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, jak dzielić kod wewnątrz template packa: co zostawić frameworkowi, gdzie zapada dana decyzja i kiedy wolno dołożyć warstwę albo bibliotekę. Pack ma być natywny i łatwy do rozszerzenia dla kogoś, kto widzi go pierwszy raz (`4-architektura.md` rozdz. 13.5).

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii. Które to packi, mówi `docs/standards/README.md`. Konkretne pliki i mechanizmy, którymi pack spełnia te reguły, podaje plan packa i README części.

Czego tu nie ma:

- manifest, contributions, katalogi części i pliki środowiskowe - to `4-architektura.md` rozdz. 13 i 14,
- kształt endpointów i treść błędów - to `2-specyfikacja.md` rozdz. 10,
- cache danych, wywołania zewnętrznych systemów i zadania okresowe - specyfikacja aplikacji ich nie przewiduje. Pack, który ich potrzebuje, wymaga najpierw mojej decyzji o zakresie.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`.

## Pack jest samodzielną aplikacją

Kod, testy i konfiguracja w `template/` działają bez generatora i nic o nim nie wiedzą (`4-architektura.md` rozdz. 4.7 i 14.5.1). Do generatora należą tylko `manifest.yaml`, `contributions/` i tokeny portów w `.env.local.example`.

Pack nie wie też, z jakim drugim packiem trafi do projektu. Frontend nie sprawdza, który backend mu odpowiada, a backend nie zakłada konkretnego frontendu. Łączy je wyłącznie kontrakt HTTP API (`4-architektura.md` rozdz. 4.1).

Kod, który powtarza się między packami, zostaje powtórzony. Nie powstaje dla niego wspólny moduł (`4-architektura.md` rozdz. 4.6).

## Układ katalogów bierze się z frameworka

Nazwy katalogów i podział na pliki wynikają z oficjalnej dokumentacji frameworka w wersji z manifestu. Układu jednego packa nie przenosi się do innego. Wspólne są odpowiedzialności, a nie foldery.

Katalog spoza konwencji frameworka wymaga powodu w `## Decyzje` planu.

## Jedna decyzja ma jedno miejsce

Każda decyzja z tabeli zapada w jednym miejscu, a reszta kodu je woła. Druga kopia warunku działa poprawnie do pierwszej zmiany reguły, a potem wynik zależy od tego, którędy przyszło wywołanie.

| Decyzja                                        | Backend                                                      | Frontend                                                             |
| ---------------------------------------------- | ------------------------------------------------------------ | -------------------------------------------------------------------- |
| reguły użytkownika, np. kto może się zalogować | logika użytkownika, poza warstwą HTTP                        | brak, decyduje backend                                               |
| kto jest zalogowany                            | jeden mechanizm, z którego korzysta każdy chroniony endpoint | jedno miejsce ze stanem zalogowania, używane też przy ochronie stron |
| zamiana błędu                                  | jedno miejsce, które robi z błędu odpowiedź z kontraktu      | jedna funkcja, która z błędu API robi komunikat                      |
| dostęp do danych                               | ORM frameworka albo ORM wybrany dla packa                    | jeden klient HTTP                                                    |
| konfiguracja                                   | jedno miejsce odczytu środowiska (`standard_config.md`)      | jedno miejsce odczytu środowiska (`standard_config.md`)              |

Konkretne pliki ustala plan packa, a po implementacji opisuje je README części.

Z tabeli wynikają trzy reguły:

- Widok, endpoint i strona nie rozstrzygają reguł. Przyjmują dane, wołają miejsce z tabeli i pokazują wynik, także gdy warunek zająłby jedną linię.
- Strony frontendu nie wołają API z pominięciem klienta HTTP. Z tego samego klienta korzysta test happy path (`4-architektura.md` rozdz. 12.5).
- Walidacja pola we frontendzie jest wygodą dla użytkownika. O poprawności danych decyduje odpowiedź backendu.

To, gdzie frontend trzyma token, jest pytaniem blokującym z `standard_agentic_workflow.md` rozdz. 2.3, a nie decyzją podjętą przy pisaniu kodu.

## Bez warstw na zapas

Nowa warstwa, klasa bazowa, interfejs albo adapter powstaje, gdy ma w packu drugie realne użycie. Wcześniej tylko utrudnia czytanie. Repozytorium nad ORM-em jest typowym przykładem takiej warstwy: logika woła ORM wprost.

Wyjątki są dwa:

- element, którego oczekuje framework,
- punkt rozszerzenia opisany w README packa, np. bazowa klasa błędów aplikacji.

## Test rozszerzalności

Pack jest łatwy do rozszerzenia, gdy nowy zasób da się dodać bez zmian w logice użytkownika. Sprawdza się to przebiegiem przed zamknięciem inicjatywy, która tworzy pack, i po każdej późniejszej zmianie podziału kodu:

1. Skopiuj katalog części poza repozytorium.
2. Dodaj zasób `notes`, korzystając tylko z README packa. W backendzie to model z migracją oraz endpoint tworzenia i listy dla zalogowanego użytkownika. We frontendzie to strona dla zalogowanego, która pobiera listę istniejącym klientem. Odpowiedź API jest w teście podstawiona, bo kontrakt nie ma tego zasobu.
3. Wypisz istniejące pliki, które trzeba było zmienić. Dopuszczalne są tylko miejsca rejestracji wymienione w README. Takim miejscem jest np. lista routerów albo modeli.
4. Odpal testy i narzędzia packa.

Zmiana w innym pliku znaczy, że podział jest zły albo README niepełne. Wynik trafia do `REVIEW.md`, a kopia nie trafia do repozytorium.

## Biblioteki

Nowa biblioteka wchodzi, gdy zadania nie rozwiązuje ani framework, ani biblioteka, która już jest w packu. Plan podaje w `## Decyzje`, co zostało sprawdzone i czego tam brakuje. Jeden problem ma w packu jedno narzędzie.

Zależności i wersje są kategorią ryzyka blokującego (`standard_agentic_workflow.md` rozdz. 2.3).

## Checklista

- Czy kod w `template/` nie odwołuje się do generatora ani do drugiego packa?
- Czy układ katalogów wynika z dokumentacji frameworka, a każdy katalog spoza konwencji ma powód w planie?
- Czy każda decyzja z tabeli ma w kodzie jedno miejsce, a widoki, endpointy i strony tylko je wołają?
- Czy strony frontendu i test happy path korzystają z tego samego klienta HTTP?
- Czy każda nowa warstwa ma drugie użycie albo mieści się w wyjątkach?
- Czy test rozszerzalności przeszedł, a jego wynik jest w `REVIEW.md`?
- Czy nowa biblioteka ma w planie powód i nie dubluje istniejącej?
