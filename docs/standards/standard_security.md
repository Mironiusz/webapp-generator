# Standard bezpieczeństwa

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, jak pack obchodzi się z hasłem, tokenem i danymi od klienta oraz co wystawia na zewnątrz. Wygenerowany projekt jest bazą dla cudzej aplikacji, więc błąd w logowaniu skopiuje się do każdego projektu, który z niego powstanie.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii. Które to packi, mówi `docs/standards/README.md`. Mechanizmy konkretnego frameworka, którymi pack spełnia te reguły, opisuje plan packa i README części.

Czego tu nie ma:

- gdzie stoi sekret i gdzie nie wolno go wpisać - to `standard_config.md`,
- dane, których nie ma w logu - to `standard_logging.md`,
- co odpowiedź zdradza o błędzie - to `standard_errors.md`,
- parametry w zapytaniach do bazy - to `standard_database.md`,
- TLS, reverse proxy, reset hasła i MFA - specyfikacja je wyklucza (`2-specyfikacja.md` rozdz. 15),
- limit prób logowania - kontrakt nie ma dla niego odpowiedzi, więc wymaga najpierw mojej decyzji o zakresie.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`. Odstępstwo w sprawie hasła, tokena albo danych od klienta wymaga mojej zgody przed zmianą, a nie tylko wpisu w planie.

## Hasła

- Hasło hashuje framework albo utrzymywana biblioteka, algorytmem przeznaczonym do haseł, np. Argon2. Pack nie ma własnej kryptografii.
- Algorytm przyjmuje całe hasło o długości z kontraktu. Niektóre po cichu ucinają długie hasła, więc dwa różne pasują wtedy do jednego konta.
- Długość sprawdza się przed hashowaniem, bo hashowanie jest celowo wolne.
- Logowanie na nieistniejący email też liczy hash. Bez tego krótszy czas odpowiedzi zdradza, których kont nie ma.
- Pack nie zakłada żadnego konta z domyślnym hasłem, także administratora.

## Token

- Podpis, termin ważności i algorytm sprawdza biblioteka. Algorytm pochodzi z konfiguracji backendu, a nie z nagłówka tokena, bo ten przysyła klient.
- Token zawiera tylko id użytkownika i czasy. Jego treść odczyta każdy, kto go ma.
- Token zawsze wygasa, a czas życia stoi w konfiguracji.
- Chroniony endpoint przy każdym żądaniu sprawdza w bazie, czy użytkownik istnieje i jest aktywny. Sam ważny token nie wystarcza, bo konto mogło zostać wyłączone po jego wydaniu.
- Frontend wysyła token wyłącznie do backendu projektu, w nagłówku `Authorization`, i usuwa go przy wylogowaniu.

Miejsce przechowywania tokena we frontendzie jest pytaniem blokującym z `standard_agentic_workflow.md` rozdz. 2.3. Plan podaje przy nim, co się stanie z tokenem, gdy na stronie uruchomi się cudzy skrypt.

## Dane od klienta

- O dostępie i poprawności danych decyduje backend. Walidacja i ochrona stron we frontendzie są tylko wygodą użytkownika, bo da się je ominąć.
- Wejście ma jawną listę pól. Pole spoza kontraktu, np. `is_active` przy rejestracji, nie trafia do modelu.
- Odpowiedź też ma jawną listę pól. Zwrócenie całego modelu ujawni każdą kolumnę, którą ktoś do niego dopisze.
- Frontend wstawia dane jako tekst, a nie jako HTML.
- Przekierowanie po zalogowaniu prowadzi tylko na stronę tej aplikacji. Adres z parametru bez tego sprawdzenia wyśle użytkownika na cudzą stronę.

## Co widać z zewnątrz

- Port w compose jest wystawiony na `127.0.0.1`. Bez adresu Docker otwiera go dla całej sieci lokalnej, także port bazy danych.
- CORS przepuszcza tylko adres frontendu oraz metody i nagłówki, których wymaga kontrakt. Nie ma tam `*`.
- Proces w kontenerze nie działa jako root.
- Obraz uruchamia aplikację bez trybu debugowania, bo jego strony błędu pokazują kod i konfigurację.

## Skany

- `make security` szuka w kodzie niebezpiecznych konstrukcji i wpisanych sekretów, a `make audit` znanych podatności w zależnościach. Oba są częścią `make full-check`.
- Nowa albo podniesiona zależność przechodzi `make audit` przed review.
- Podatność w starej zależności może się pojawić bez żadnej zmiany w kodzie. Podnosi się wtedy wersję. Gdy poprawionej wersji nie ma, decyduję ja, a wyjątek z powodem trafia do konfiguracji packa (`standard_code_quality.md`).

Skan nie zna logiki aplikacji. Nie zauważy brakującego sprawdzenia użytkownika ani zbyt szerokiej odpowiedzi, więc tego pilnują testy i review.

## Zmyślone dane

Testy, przykłady i dokumentacja mają wyłącznie zmyślone dane, a adresy email są z domeny `example.com`. Prawdziwe dane osób nie trafiają do repozytorium ani do rozmowy z agentem.

## Testy bezpieczeństwa

Testy backendu sprawdzają, że:

- token wygasły, podpisany innym kluczem i wskazujący nieistniejącego użytkownika daje 401,
- użytkownik wyłączony po zalogowaniu traci dostęp,
- `is_active` wysłane przy rejestracji nic nie zmienia,
- żadna odpowiedź nie zawiera hasła ani jego hasha,
- żądanie z obcego adresu nie dostaje nagłówków CORS.

Testy frontendu sprawdzają, że chroniona strona bez ważnego tokena nie pokazuje danych, a wylogowanie usuwa token.

## Checklista

- Czy hasło hashuje biblioteka, a algorytm nie ucina go w granicach z kontraktu?
- Czy logowanie na nieistniejący email wykonuje tę samą pracę co złe hasło?
- Czy algorytm tokena pochodzi z konfiguracji, a token zawiera tylko id i czasy?
- Czy chroniony endpoint sprawdza użytkownika w bazie?
- Czy wejście i odpowiedź mają jawne listy pól?
- Czy frontend nie wstawia danych jako HTML i nie przekierowuje pod dowolny adres?
- Czy porty są na `127.0.0.1`, CORS nie ma `*`, a kontener nie działa jako root?
- Czy w packu nie ma konta z domyślnym hasłem ani prawdziwych danych?
- Czy testy przechodzą przez wszystkie przypadki z poprzedniej sekcji?
