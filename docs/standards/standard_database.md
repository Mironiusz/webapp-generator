# Standard bazy danych

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, jak pack definiuje schemat, zmienia go i sięga po dane. Schemat z packa dostaje każdy wygenerowany projekt, a jego autor dopisuje do niego własne tabele, więc błąd popełniony tutaj trudno potem cofnąć.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, który ma bazę danych, niezależnie od technologii. Które packi są objęte, mówi `docs/standards/README.md`. Mechanizmy konkretnego frameworka i silnika bazy, którymi pack spełnia te reguły, opisuje plan packa i README części.

Czego tu nie ma:

- jakie dane ma użytkownik i jakie reguły spełniają pola - to `2-specyfikacja.md` rozdz. 10.1 i 11,
- gdzie w kodzie zapadają reguły i powstają odpowiedzi z błędem - to `standard_architecture.md`,
- hasło i adres bazy - to `standard_config.md`.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`.

## Model użytkownika

Model wbudowany we framework wchodzi do packa tylko wtedy, gdy spełnia kontrakt danych bez obejść. W przeciwnym razie pack ma własny model od pierwszej migracji, bo podmiana modelu użytkownika w istniejącym projekcie oznacza poprawianie schematu i przenoszenie danych.

- Użytkownik loguje się emailem, więc `email` jest unikalny i wymagany.
- Adres email jest zapisywany i porównywany w całości małymi literami. Jeśli framework zmienia tylko część adresu, resztę robi kod packa.
- Brak `username` to `null`, a nie pusty napis. Dwa puste napisy naruszyłyby unikalność.

Tabele techniczne frameworka są dozwolone (KA-DATA-04). Nazwy tabel, kolumn i indeksów są zgodne z konwencją frameworka.

## Migracje

Źródłem prawdy o schemacie są modele i migracje. Żadna zmiana nie powstaje ręcznie w bazie.

- Migrację generuje narzędzie frameworka na podstawie modeli. Autor czyta wynik i poprawia go tylko wtedy, gdy narzędzie nie umie wyrazić zmiany.
- Zmiana modelu i jej migracja wchodzą razem.
- Gotowy pack ma jedną migrację początkową, a jeśli framework dzieli migracje między moduły, to jedną na moduł. Nowy projekt zaczyna od pustej bazy, więc historia prac nad packiem nic mu nie daje. Do zamknięcia inicjatywy migrację początkową można wygenerować od nowa.
- Każdą migrację da się cofnąć, także migrację danych.
- Migracja danych nie importuje modeli z kodu aplikacji. Korzysta z ich kształtu z chwili migracji, bo inaczej przestanie działać po późniejszej zmianie modelu.

Migracje wykonuje jednorazowa usługa w compose, przed startem backendu (`2-specyfikacja.md` rozdz. 12). Kod aplikacji nie uruchamia ich sam.

Stan schematu dla `/health/ready` pochodzi z mechanizmu migracji frameworka. Pack nie zapisuje wersji schematu po swojemu.

## Czego pilnuje baza

Unikalność, wymagane pola i klucze obce są ograniczeniami w bazie. Sprawdzenie w kodzie przed zapisem nie wystarcza, bo dwie równoległe rejestracje z tym samym adresem przejdą je obie.

Kod zapisuje więc rekord i obsługuje błąd naruszenia ograniczenia, z którego powstaje odpowiedź 409.

Jeśli silnik bazy domyślnie nie egzekwuje któregoś ograniczenia, pack włącza je przy otwieraniu połączenia.

Reguły aplikacji zostają w kodzie. Triggerów i procedur w bazie nie ma, bo nie widać ich przy czytaniu aplikacji.

## Dostęp do danych

Połączenie z bazą konfiguruje jedno miejsce w packu.

Zapytania idą przez ORM. Surowy SQL jest dopuszczalny, gdy ORM nie umie wyrazić zapytania, z powodem w planie. Wartości trafiają do niego wyłącznie jako parametry, nigdy przez sklejanie tekstu.

Operacja, która robi kilka zapisów, jest jedną transakcją. Jeśli framework domyślnie zatwierdza każde zapytanie osobno, pack otwiera transakcję jawnie. Po błędzie bazy transakcja jest wycofana, zanim kod wykona następne zapytanie.

## Baza w Dockerze

- Dane leżą w nazwanym wolumenie, zamontowanym tam, gdzie trzyma je wersja obrazu z manifestu. Ta ścieżka potrafi się zmienić między wersjami, więc plan podaje ją ze źródłem.
- Baza w osobnej usłudze ma healthcheck, a migracje czekają, aż go przejdzie.
- Gotowy obraz bazy zwykle ustawia hasło tylko przy pustym wolumenie. Projekt wygenerowany ponownie pod tą samą nazwą dostaje wtedy nowe hasło, ale stary wolumen, i backend nie łączy się z bazą. Jeśli obraz tak działa, README packa opisuje ten przypadek i `docker compose down -v`, razem z ostrzeżeniem, że polecenie kasuje dane.

## Testy bazy

Testy z bazą działają na tym samym silniku co aplikacja. Silniki różnie traktują typy i ograniczenia, więc zielony wynik na innym nic nie mówi o packu.

Pack ma testy, które sprawdzają, że:

- migracje na pustej bazie tworzą model użytkownika zgodny z kontraktem,
- modele nie rozjechały się z migracjami, czyli narzędzie nie wygenerowałoby żadnej zmiany,
- migracje da się cofnąć do zera i wykonać ponownie,
- baza odrzuca drugiego użytkownika z tym samym `email` albo `username`.

## Checklista

- Czy model użytkownika spełnia kontrakt danych bez obejść i jest w pierwszej migracji?
- Czy email jest zapisywany i porównywany małymi literami, a brak `username` to `null`?
- Czy każda zmiana modelu ma migrację wygenerowaną przez narzędzie frameworka, a gotowy pack ma tylko migracje początkowe?
- Czy migracje da się cofnąć do zera i wykonać ponownie?
- Czy unikalności pilnuje baza, a kod zamienia jej błąd na odpowiedź 409?
- Czy surowy SQL ma powód w planie i dostaje wartości jako parametry?
- Czy operacja z kilkoma zapisami jest jedną transakcją?
- Czy wolumen jest zamontowany w ścieżce właściwej dla wersji obrazu, a migracje czekają na healthcheck bazy?
- Czy README opisuje, co się dzieje z hasłem i wolumenem po ponownym wygenerowaniu projektu?
- Czy testy z bazą działają na tym samym silniku co aplikacja?
