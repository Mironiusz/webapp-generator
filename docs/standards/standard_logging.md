# Standard logowania

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, co pack zapisuje w logu, na jakim poziomie i czego nie zapisuje nigdy. Log jest pierwszym miejscem, do którego zagląda osoba z niedziałającym projektem, więc ma podawać przyczynę. Trafia też do terminala i plików poza bazą danych, więc nie może zawierać danych użytkowników.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii. Które to packi, mówi `docs/standards/README.md`. Mechanizmy konkretnego frameworka, którymi pack spełnia te reguły, opisuje plan packa i README części.

Czego tu nie ma:

- reakcja na błąd i treść odpowiedzi API - to `standard_errors.md`,
- miejsce, w którym stoi poziom logowania - to `standard_config.md`,
- sekrety wpisane w kod - to `standard_security.md`,
- monitoring, zbieranie logów i identyfikatory żądań - specyfikacja ich nie przewiduje (`2-specyfikacja.md` rozdz. 15).

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`. Hasło, token albo dane użytkownika w logu usuwa się od razu, także poza zakresem bieżącego zadania, bo zapisanego wpisu nie da się cofnąć.

## Jeden mechanizm

- Logowanie konfiguruje jedno miejsce w części, to, które przewiduje na to framework. Reszta kodu tylko z niego korzysta.
- Kod aplikacji nie pisze na wyjście z pominięciem loggera, np. przez `print`. Taki wpis nie ma poziomu i nie da się go wyłączyć.
- Wpis ma czas, poziom, nazwę modułu i komunikat.
- Log idzie na standardowe wyjście, więc widać go w `docker compose logs`. Plik może być dodatkiem, ale nie jedynym miejscem, bo znika razem z kontenerem.
- Logi frameworka i serwera HTTP zostają włączone, bo to w nich widać żądania i błędy startu.

## Poziomy

| Poziom     | Kiedy                                             | Przykład                                           |
| ---------- | ------------------------------------------------- | -------------------------------------------------- |
| `debug`    | szczegół potrzebny przy szukaniu błędu            | otwarcie i zamknięcie sesji bazy                   |
| `info`     | normalne zdarzenie                                | start aplikacji, żądanie odrzucone przez walidację |
| `warning`  | aplikacja działa, ale coś wymaga uwagi            | przestarzałe ustawienie                            |
| `error`    | operacja się nie udała z winy aplikacji           | nieobsłużony wyjątek, baza nie odpowiada           |
| `critical` | aplikacja nie wstanie albo nie może dalej działać | start przerwany po wczytaniu konfiguracji          |

Błąd klienta, czyli odpowiedź 4xx, nigdy nie jest na poziomie `error`. Gdy złe hasło wygląda w logu jak awaria, prawdziwej awarii nikt nie zauważy.

Jeśli logger frameworka ma mniej poziomów, używa się najbliższego.

## Treść wpisu

- Komunikat mówi, co się stało, i podaje dane potrzebne do znalezienia przyczyny, np. nazwę operacji albo id rekordu.
- Zmienne wartości dostaje logger jako osobne argumenty, jeśli na to pozwala. Tekst nie jest wtedy budowany dla wyłączonego poziomu.
- Wpis nie zawiera całego obiektu, body ani nagłówków. Z żądania trafiają do logu metoda, ścieżka i nazwy pól, które nie przeszły walidacji, bez ich wartości.

## Błędy w logu

- Nieprzewidziany wyjątek ma w logu pełny ślad razem z pierwotną przyczyną.
- Ten sam błąd jest zapisany raz, w miejscu, które go obsługuje. Kod, który rzuca go dalej, nie loguje go po drodze.
- Wpis o niedostępnej zależności podaje powód, np. błąd połączenia zwrócony przez bibliotekę. Sama informacja, że baza nie odpowiada, nie pomaga znaleźć przyczyny.
- Przewidziany błąd klienta nie ma śladu wyjątku.

## Czego nie ma w logu

Zakaz dotyczy każdego poziomu, także `debug`:

- hasło, jego hash, token i nagłówek `Authorization`,
- sekret z konfiguracji i adres bazy razem z hasłem,
- email i nazwa użytkownika. Wpis wskazuje użytkownika przez jego id.

Dane trafiają do logu także pośrednio:

- Biblioteka bazy danych potrafi dopisać do wyjątku parametry zapytania, czyli email i hash hasła przy rejestracji. Pack wyłącza ich wypisywanie.
- Log zapytań SQL jest domyślnie wyłączony z tego samego powodu.
- Serwer HTTP zapisuje adres żądania, więc dane użytkownika i token nie stoją w ścieżce ani w parametrach adresu.

## Frontend

Kod działający na serwerze loguje według tych samych reguł co backend.

Kod działający w przeglądarce nie zostawia wpisów diagnostycznych w konsoli, bo widzi je każdy, kto ją otworzy. Wyjątkiem jest nieprzewidziany błąd, bez danych z formularza i bez odpowiedzi API.

## Testy logów

Test integracyjny backendu rejestruje i loguje użytkownika, a potem wywołuje błąd zapisu do bazy. W zebranym logu nie może być hasła, hasha, emaila ani tokena. Ślad błędu zapisu ma w nim być.

## Checklista

- Czy logowanie jest skonfigurowane w jednym miejscu i widać je w `docker compose logs`?
- Czy kod aplikacji nie pisze na wyjście z pominięciem loggera?
- Czy poziom `error` oznacza awarię, a nie błąd klienta?
- Czy nieprzewidziany wyjątek jest zapisany raz, z pełnym śladem i przyczyną?
- Czy wpis o niedostępnej zależności podaje powód?
- Czy w logu nie ma haseł, hashy, tokenów, sekretów ani danych użytkownika, także w śladzie wyjątku?
- Czy kod przeglądarkowy nie zostawia wpisów diagnostycznych w konsoli?
- Czy test sprawdza, że dane z rejestracji i logowania nie trafiają do logu?
