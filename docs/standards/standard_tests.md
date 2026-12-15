# Standard testów

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, jakie testy ma pack, skąd biorą się ich przypadki i kiedy test naprawdę coś sprawdza. Testy packa trafiają do wygenerowanego projektu, więc są też przykładem dla osoby, która go rozwija.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii. Które to packi, mówi `docs/standards/README.md`. Narzędzia testowe wybiera plan packa, a opisuje README części.

Czego tu nie ma:

- obowiązkowe testy z jednego tematu - są w `standard_errors.md`, `standard_database.md`, `standard_logging.md` i `standard_security.md`,
- test rozszerzalności packa - to `standard_architecture.md`,
- nazwy plików i testów - to `standard_naming.md`,
- testy kontraktu HTTP API w `contracts/` - należą do generatora (`4-architektura.md` rozdz. 12.5).

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`.

## Rodzaje testów

| Rodzaj                                 | Z czym działa                          | Komenda                 |
| -------------------------------------- | -------------------------------------- | ----------------------- |
| jednostkowy backendu                   | sam kod, bez bazy i HTTP               | `make test`             |
| integracyjny backendu z bazą           | endpointy i prawdziwy silnik bazy      | `make test`             |
| jednostkowy frontendu                  | sam kod, z podstawioną odpowiedzią API | `make test`             |
| integracyjny frontendu z backendem     | klient HTTP aplikacji i backend        | `make test-integration` |
| happy path, dostarczany przez frontend | cały działający projekt                | `make happy-path`       |

Wymagają ich `2-specyfikacja.md` rozdz. 13 i kryteria KA-TEST-01 do KA-TEST-06.

Regułę sprawdza najprostszy test, który umie ją złamać. Format emaila wystarczy sprawdzić jednostkowo, a unikalność konta dopiero z bazą.

Rodzaj testu widać po katalogu albo po nazwie pliku, zgodnie z konwencją frameworka.

## Skąd bierze się test

1. Najpierw z dokumentów. Każde kryterium akceptacji i każda reguła kontraktu, której dotyka pack, ma test. Docstring testu albo nazwa grupy testów podaje źródło, np. `KA-API-08`.
2. Potem z sytuacji, które naprawdę się zdarzą, np. dwie rejestracje tego samego emaila na raz albo podwójne kliknięcie przycisku formularza. Autor umie powiedzieć, kiedy taka sytuacja wystąpi.

Test nie powstaje dla samego pokrycia ani dla zachowania, którego nikt nigdzie nie zapisał. Taki test tylko utrwala to, co kod akurat robi. Luka albo sprzeczność w dokumentach jest pytaniem do mnie, a nie tematem testu.

Poprawka błędu zaczyna się od testu, który go pokazuje.

## Co sprawdza test

- Zachowanie widoczne z zewnątrz: status i body, stan bazy, tekst na ekranie. To, że jedna funkcja zawołała drugą, nie mówi nic o wyniku.
- Regułę z obu stron: co przepuszcza i co odrzuca. Granica ma test po każdej stronie, np. hasło z 7 i z 8 znakami.
- Całą odpowiedź, a nie jedno pole. Wtedy widać też pole, którego nie powinno być.
- Te same reguły walidacji w backendzie i we frontendzie, na tych samych wartościach. Backend nie wskazuje naruszonej reguły, więc rozjazd zostawia użytkownika bez wyjaśnienia (`2-specyfikacja.md` rozdz. 10.1).
- Element strony znajduje po tym, co widzi użytkownik, np. po etykiecie, a nie po klasie CSS.

Nowy test był choć raz czerwony z właściwego powodu: przed napisaniem kodu albo po jego chwilowym zepsuciu. Test, który nigdy nie zawiódł, może niczego nie sprawdzać.

## Atrapy

Podstawia się tylko to, co leży poza daną częścią. Backend nie podstawia bazy, a frontend podstawia odpowiedzi API.

Podstawiona odpowiedź ma kształt i `detail` dokładnie z kontraktu i stoi w jednym miejscu. Wymyślona odpowiedź daje zielone testy frontendu, który z prawdziwym backendem nie działa.

## Testy nie zależą od otoczenia

- Test sam przygotowuje swoje dane i nie zależy od kolejności. Każdy test z bazą zaczyna od bazy po migracjach, bez danych z innych testów.
- Testy nie dotykają bazy ani plików środowiskowych, z których korzysta uruchomiona aplikacja. Konfigurację ustawiają same.
- Testy nie łączą się z internetem.
- Czas jest podany jawnie. Wygasły token powstaje z przeszłą datą, a nie przez czekanie.
- Test czeka na konkretny stan, np. pojawienie się tekstu, a nie stałą liczbę sekund.
- Happy path działa na projekcie, w którym mogą już być konta, więc za każdym razem rejestruje nowy adres email. Ze stałym adresem drugi przebieg kończy się odpowiedzią 409.

Test, który raz przechodzi, a raz nie, jest błędem do naprawienia. Nie ponawia się go, aż przejdzie.

## Uruchomienie

- `make test` działa w kontenerze, a na hoście wystarczą Docker i make (`2-specyfikacja.md` rozdz. 13).
- Usługa testowa ma w compose osobny profil, więc zwykłe uruchomienie projektu jej nie startuje. Obraz aplikacji nie zawiera testów ani narzędzi developerskich.
- Komenda kończy się błędem, gdy test nie przejdzie i gdy nie znajdzie żadnego testu. Po jej kodzie wyjścia generator poznaje wynik.

## Pokrycie

Pokrycie pokazuje, gdzie szukać reguły bez testu. Nie ma progu, bo próg zachęca do testów, które wykonują kod i niczego nie sprawdzają.

## Checklista

- Czy każde kryterium i każda reguła kontraktu, której dotyka zmiana, ma test ze wskazanym źródłem?
- Czy pozostałe testy opisują sytuację, która naprawdę się zdarzy?
- Czy reguła ma test na to, co przepuszcza, i na to, co odrzuca?
- Czy nowy test był choć raz czerwony z właściwego powodu?
- Czy testy z bazą korzystają z prawdziwego silnika, a podstawione odpowiedzi API są zgodne z kontraktem?
- Czy walidacja ma te same przypadki w backendzie i we frontendzie?
- Czy testy nie zależą od kolejności, zegara, internetu ani danych uruchomionej aplikacji?
- Czy happy path przechodzi dwa razy pod rząd na tym samym projekcie?
- Czy są obowiązkowe testy ze standardów wymienionych w Zakresie?
