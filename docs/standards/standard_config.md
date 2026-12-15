# Standard konfiguracji i sekretów

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, w którym pliku stoi wartość konfiguracyjna, kto ją czyta i co się dzieje, gdy jest zła. Jak generator zapisuje pliki środowiskowe w projekcie, opisuje `4-architektura.md` rozdz. 14.5. Ten dokument opisuje stronę packa.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii. Które to packi, mówi `docs/standards/README.md`. Mechanizmy konkretnego frameworka, którymi pack spełnia te reguły, opisuje plan packa i README części.

Czego tu nie ma:

- pola manifestu, nazwy i długość sekretów, losowanie i tokeny portów - to `4-architektura.md` rozdz. 10.7, 13.4 i 14.5 oraz specyfikacja,
- poziomy i treść logów - to `standard_logging.md`,
- wykrywanie sekretów wpisanych w kod - to `standard_security.md`.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`.

## Gdzie stoi wartość

| Wartość                                                        | Miejsce                                                     |
| -------------------------------------------------------------- | ----------------------------------------------------------- |
| sekret                                                         | `.env` części, a jego nazwa w `required_envs` manifestu     |
| ustawienie, które zależy od maszyny albo od portu innej części | `.env.local.example` części                                 |
| port wystawiony na hosta                                       | główny `.env` projektu, który zapisuje generator            |
| ścieżka albo adres, który istnieje tylko wewnątrz kontenerów   | `environment` usługi w contribution do `docker-compose.yml` |
| wartość, której nikt nie zmieni bez zmiany kodu                | kod, obok miejsca użycia                                    |

Z tabeli wynika kilka rzeczy, które łatwo przeoczyć:

- Sekret potrzebny w kilku częściach stoi w `required_envs` każdej z nich, a generator dba, żeby wartość była ta sama. Przykładem jest hasło do bazy danych, która działa jako osobna część.
- `.env.example` ma każda część, także bez sekretów. Wtedy jest pusty (KA-DOCKER-03).
- Usługa, która uruchamia część projektu, wczytuje przez `env_file` wszystkie jej pliki środowiskowe, czyli także `.env.local`, jeśli pack ma `.env.local.example`. Usługa testowa ich nie dostaje, bo testy ustawiają własne wartości.
- `.env.local.example` ma gotowe, działające wartości, a nie miejsca do wypełnienia. Skopiowany w wygenerowanym projekcie jako `.env.local` od razu działa.

## Odczyt w jednym miejscu

Środowisko czyta jedno miejsce w każdej części z kodem aplikacji, to, które przewiduje na konfigurację jej framework. Reszta kodu bierze wartości stamtąd i nie sięga do środowiska sama. Dzięki temu widać w jednym pliku, co aplikacja potrzebuje mieć ustawione.

Nazwy zmiennych są zgodne z konwencją frameworka.

Pierwszeństwo jest wszędzie takie samo: zmienne procesu, potem `.env.local`, potem `.env`. Kontener dostaje wartości jako zmienne procesu, a plików środowiskowych nie ma w obrazie.

Uruchomienie bez Dockera czyta te same pliki. Jeśli framework sam ich nie wczytuje, robi to komenda w makefile albo miejsce odczytu.

Wartości są czytane przy starcie aplikacji, a nie przy jej budowaniu. Wartość odczytana przy budowaniu zostaje w zbudowanej aplikacji, więc zmiana pliku środowiskowego nic nie daje, a sekret trafia do obrazu.

## Błędna konfiguracja zatrzymuje start

Brak wymaganej zmiennej, zły typ albo niedozwolona wartość kończą start błędem. Aplikacja, która wstaje mimo złej konfiguracji, wywala się później i daleko od przyczyny.

Komunikat podaje nazwę zmiennej i złamaną regułę, ale nie jej wartość ani fragment.

Wartość domyślną może mieć ustawienie, ale nie sekret.

`CHANGE_ME` z `.env.example` nie przechodzi walidacji, więc skopiowany i niewypełniony plik zatrzymuje start:

- odrzuca go minimalna długość sekretu albo jawne sprawdzenie tej wartości,
- jeśli framework sam tego nie robi albo tylko ostrzega, sprawdzenie dopisuje pack,
- jeśli część działa na gotowym obrazie, który przyjmie każdą wartość, sekret sprawdza część, która też go używa.

## Sekrety

Sekret nie trafia do:

- kodu, testów, dokumentacji ani plików `.example`, gdzie zamiast niego stoi `CHANGE_ME`,
- logu, komunikatu wyjątku i odpowiedzi API,
- konfiguracji i kodu, które framework wysyła do przeglądarki,
- `.env.local`, który z założenia nie ma sekretów, więc agent może go czytać i cytować.

W testach stoją wartości zmyślone na ich potrzeby. Tam, gdzie język na to pozwala, sekret ma typ, który nie wypisuje swojej treści.

Pliki `.env` i `.env.local` są w `.gitignore` części. Sekret, który mimo to gdzieś wyciekł, zastępuje się nowym.

## Opis zmiennych

Pliki środowiskowe nie mają komentarzy. Zmienne opisuje README części: nazwa, znaczenie, czy jest wymagana i jaką ma wartość domyślną. Nowa zmienna bez opisu w README jest niepełną zmianą.

## Checklista

- Czy każda nowa wartość stoi w miejscu z tabeli, a sekret jest w `required_envs` każdej części, która go używa?
- Czy każda część ma `.env.example` z tymi samymi kluczami co `required_envs`?
- Czy `.env.local.example` ma działające wartości, a usługa części wczytuje `.env.local`?
- Czy środowisko czyta tylko jedno miejsce w każdej części z kodem aplikacji?
- Czy wartości są czytane przy starcie, a nie przy budowaniu aplikacji?
- Czy aplikacja uruchomiona bez Dockera widzi te same zmienne co w kontenerze?
- Czy start z wartościami z `.env.example` kończy się błędem, który nazywa zmienną i nie pokazuje wartości?
- Czy sekret nie trafia do logu, odpowiedzi API ani do przeglądarki?
- Czy README części opisuje każdą zmienną, a pliki środowiskowe nie mają komentarzy?
