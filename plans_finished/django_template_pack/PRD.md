# PRD: implementacja template packa Django + PostgreSQL

Stan dokumentu: 2026-12-24

## Cel

Generator ma składać drugi działający projekt: Nuxt + Django + PostgreSQL. Ktoś uruchamia go jedną komendą, zakłada konto, loguje się i widzi swoje dane, tak samo jak w projekcie z FastAPI. Backend ma wyglądać znajomo dla osoby, która pisze w Django, i dawać się rozwijać bez poprawiania tego, co już jest.

## Problem i jego skutki

Pack Django ma tylko manifest. Przez to:

- druga kombinacja z `2-specyfikacja.md` rozdz. 6 nie działa, więc KA-STACK-02 jest niespełnione,
- rozszerzalność generatora jest sprawdzona na jednym backendzie. Nie wiadomo, czy baza w osobnym kontenerze i hasło wspólne dla dwóch części działają w praktyce,
- niezależność frontendu od backendu jest tylko założeniem, bo frontend działał dotąd z jednym backendem.

## Zakres

1. Backend z endpointami z kontraktu i własnym kontem użytkownika.
2. Baza danych jako osobna część projektu, z migracjami wykonywanymi przed startem backendu.
3. Testy jednostkowe i testy z prawdziwą bazą.
4. Komendy developerskie takie same jak w pozostałych packach i ustawienia edytora.
5. Obraz backendu i wkład packa do konfiguracji Dockera całego projektu.
6. README obu części i wkład do README projektu.
7. Poprawiony manifest.
8. Sprawdzenie packa z Nuxtem na dwóch wygenerowanych projektach.
9. Sprawdzenie, czy nowy zasób da się dodać według samego README.

## Poza zakresem

Pełną listę z powodami ma `SHAPE.md`. Najważniejsze:

- zmiany w generatorze, testach kontraktu, packach Nuxta i FastAPI i w dokumentach fazy 1. Agent opisuje potrzebną zmianę i czeka na mnie,
- panel administracyjny i interaktywna dokumentacja API,
- osobny dokument ze standardem packa,
- reset hasła, potwierdzanie emaila, MFA i limit prób logowania,
- podniesienie wersji packa i jego poziomu stabilności.

## Wymagania funkcjonalne

Endpointy, reguły pól i treści błędów opisuje `2-specyfikacja.md` rozdz. 10. Poniżej jest to, co dochodzi z wywiadu albo mówi, co z dokumentów ma być widoczne w wyniku.

### Konto i API

- W-1. Backend spełnia cały kontrakt HTTP API, razem z formatem każdego błędu.
- W-2. W sytuacjach, których kontrakt nie opisuje, backend odpowiada tak jak pack FastAPI. Dotyczy to nieznanej ścieżki, złej metody i body, które nie jest JSON-em.
- W-3. Backend nie poprawia po cichu danych od klienta. Spacje w haśle i w nazwie użytkownika zostają, a wartość złego typu jest odrzucana. Wyjątkiem jest email, zapisywany małymi literami.
- W-4. Hasło ma tylko regułę długości z kontraktu, więc przechodzi także przykład ze specyfikacji.
- W-5. Z dwóch jednoczesnych rejestracji tego samego emaila powstaje jedno konto, a druga osoba dostaje 409.
- W-6. Użytkownik wyłączony po zalogowaniu traci dostęp od następnego żądania, mimo ważnego tokena.

### Awarie, konfiguracja i dane

- W-7. Bez bazy backend dalej działa i mówi w endpointach health, co jest niedostępne. Po powrocie bazy obsługuje żądania bez restartu.
- W-8. Frontend odróżnia awarię backendu od braku połączenia także wtedy, gdy backend zwraca 500.
- W-9. Backend nie startuje z niewypełnionym sekretem. Komunikat nazywa zmienną i nie pokazuje jej wartości.
- W-10. Hasło, jego hash, token, email i nazwa użytkownika nie trafiają do logu backendu ani bazy, także przy błędzie zapisu.
- W-11. Konta przeżywają zatrzymanie i ponowne zbudowanie projektu.
- W-12. Dokumentacja opisuje ponowną generację pod tą samą nazwą, po której nowe hasło nie pasuje do starej bazy, i ostrzega, że rozwiązanie kasuje dane.

### Testy i komendy

- W-13. Pack ma testy wymagane przez KA-TEST-01 i KA-TEST-03. Działają w kontenerach, na tym samym silniku bazy co aplikacja, i nie zmieniają danych uruchomionego projektu.
- W-14. Komendy developerskie packa przechodzą w jego katalogu bez generatora.

### Projekt

- W-15. Projekt Nuxt + Django powstaje zwykłym wywołaniem generatora, przechodzi jego weryfikację i działa na portach z konfiguracji i na domyślnych.
- W-16. Dodanie packa nie wymaga żadnej zmiany poza jego katalogiem.
- W-17. Do projektu trafiają tylko pliki potrzebne jego właścicielowi, bez pozostałości po pracy nad packiem.

### Rozszerzanie i dokumentacja

- W-18. Nowy zasób z własną tabelą i endpointami dla zalogowanego użytkownika da się dodać według samego README części. Zmieniają się tylko pliki, które README wymienia jako miejsca rejestracji.
- W-19. README obu części i wkład do README projektu opisują to, czego wymaga KA-OUT-03, w układzie znanym z packa FastAPI. Szybkie sprawdzenie backendu da się zrobić komendami z README.

### Przebieg

- W-20. Implementacja idzie bez przystanków. Kończą ją dwa review: w sesji, która pisała kod, i niezależne. Potem przeglądam całość.

## Kryteria akceptacji

- K-1 (W-14). Pełny zestaw sprawdzeń packa, razem z testami i skanem podatności, przechodzi w jego katalogu bez generatora.
- K-2 (W-1, W-6). Testy z `contracts/` przechodzą bez zmian w nich. Przypadki, których nie da się wywołać przez samo API, np. wygasły token i wyłączone konto, mają testy w packu.
- K-3 (W-2, W-3, W-4). Każda sytuacja z tych wymagań ma test. Granice długości mają test po obu stronach, a hasło ze spacjami na brzegach działa przy logowaniu tylko w dokładnie tej postaci.
- K-4 (W-5). Test wysyła dwie rejestracje tego samego emaila na raz i dostaje jedno 201 i jedno 409, a w bazie jest jedno konto.
- K-5 (W-7, W-8). Na działającym projekcie agent zatrzymuje bazę. `GET /health` daje 200, pozostałe endpointy health dają 503 z kontraktu, a strona z danymi użytkownika pokazuje błąd serwera. Po uruchomieniu bazy ponowna próba działa bez restartu backendu.
- K-6 (W-9). Start z wartością z pliku przykładowego kończy się błędem, sprawdzonym osobno dla klucza podpisu i dla hasła do bazy.
- K-7 (W-10). Test packa sprawdza log po rejestracji, logowaniu i błędzie zapisu. Na projekcie agent czyta też log bazy po rejestracji zajętego emaila.
- K-8 (W-1, W-5). Pack ma testy bazy ze `standard_database.md`: migracja pustej bazy, zgodność modeli z migracjami, cofnięcie do zera i ponowne wykonanie, unikalność emaila i nazwy.
- K-9 (W-11, W-12). Konto istnieje po zatrzymaniu i ponownym zbudowaniu projektu. Po ponownej generacji pod tą samą nazwą agent dostaje błąd opisany w README i usuwa go opisaną tam komendą.
- K-10 (W-13, W-15). Dla portów innych niż domyślne generator kończy się kodem 0. W gotowym projekcie jeszcze raz przechodzą testy obu części, testy integracyjne i dwa razy pod rząd happy path, a liczba kont w bazie po testach backendu się nie zmienia. `docker compose down` zatrzymuje projekt.
- K-11 (W-15). Dla konfiguracji bez portów generator kończy się kodem 0, a projekt startuje.
- K-12 (W-1, W-6, W-15). Na pierwszym projekcie agent przechodzi w przeglądarce rejestrację, logowanie, dane konta, wylogowanie, zajęty email, złe hasło i konto wyłączone w bazie. Każda sytuacja ma zapisany wynik.
- K-13 (W-15). Porty wszystkich usług są dostępne tylko z mojego komputera, a backend działa bez uprawnień roota.
- K-14 (W-17). Lista plików obu części w projekcie nie ma niczego poza kodem, testami, konfiguracją i README, a w plikach środowiskowych nie zostaje żaden token portu.
- K-15 (W-18). Na kopii packa powstaje zasób `notes`, zrobiony tylko według README. Lista zmienionych istniejących plików zgadza się z README, a sprawdzenia packa przechodzą.
- K-16 (W-19). Każda komenda z README obu części i z wkładu do README projektu została uruchomiona, a README projektu spełnia KA-OUT-03 i KA-TEST-05.
- K-17 (W-16). Poza packiem i katalogiem inicjatywy agent niczego w repozytorium nie zmienił, testy generatora przechodzą, a projekt Nuxt + FastAPI nadal powstaje z kodem 0. [agent, C:80 dla projektu z FastAPI, bo błąd w jednym manifeście zatrzymuje generator dla każdej kombinacji]
- K-18 (W-20). `REVIEW.md` ma wyniki obu review, bez otwartych blokerów.

Kryteria fazy 1, których dotyka ta inicjatywa:

| Kryterium                      | Rozliczenie                                      |
| ------------------------------ | ------------------------------------------------ |
| KA-STACK-02                    | K-10, K-11                                       |
| KA-OUT-01, KA-OUT-02           | K-10, K-14                                       |
| KA-OUT-03, KA-TEST-05          | K-16                                             |
| KA-DOCKER-01 do KA-DOCKER-04   | K-10, K-11                                       |
| KA-API-01 do KA-API-14         | K-2, K-3, K-5                                    |
| KA-DATA-01 do KA-DATA-04       | K-2, K-8                                         |
| KA-COMM-01, KA-COMM-02         | K-10, K-12                                       |
| KA-TEST-01, KA-TEST-03         | K-1                                              |
| KA-TEST-04, KA-TEST-06         | K-10, testami z packa Nuxta, bez zmian           |
| KA-EXT-03 do KA-EXT-07         | K-15, K-17                                       |
| KA-QUALITY-01 do KA-QUALITY-04 | K-18 i moja ocena przy przeglądzie gotowego kodu |

## Reguły domenowe

- Kontrakt API jest w `2-specyfikacja.md` rozdz. 10, a dane użytkownika w rozdz. 11. Pack ich nie zmienia i nie dokłada własnych reguł.
- Backend nie wie, który frontend z niego korzysta (`4-architektura.md` rozdz. 4.1).
- Unikalności kont pilnuje baza, a nie sprawdzenie w kodzie przed zapisem (`standard_database.md`).
- Pack nie zakłada żadnego konta z domyślnym hasłem (`standard_security.md`).

## Zależności i wpływ na inne części

- Sprawdzenie wymaga działającego Dockera i wolnych portów, także portu bazy. Generator odmawia, gdy port jest zajęty.
- Generator rozpoznaje pack po nazwach części, usług i komend (`4-architektura.md` rozdz. 13.4 i 13.7.2), więc te nazwy są stałe.
- Testy integracyjne i happy path dostarcza pack Nuxta. Gdy zawiodą z powodu frontendu albo testów kontraktu, agent zatrzymuje się i opisuje przyczynę.
- Zachowanie packa FastAPI jest wzorem tylko tam, gdzie milczy kontrakt. Sam pack zostaje bez zmian.

## Ryzyka i uwagi

- Bez przystanków zobaczę kod dopiero na końcu, więc uwaga do podziału kodu może oznaczać przepisanie większej części.
- W-8 daje inny wynik niż FastAPI. Tamten pack przy błędzie 500 pokazuje w przeglądarce brak połączenia, bo odpowiedź wychodzi bez nagłówka CORS. To znany błąd z inicjatywy `nuxt_template_pack_base` (P-46), więc Django go nie powtarza.
- Nietypowy adres email może przejść w Django, a nie przejść w FastAPI. Zaakceptowałem to w wywiadzie, bo kontrakt wymaga tylko poprawnego adresu.
- Skan podatności może zgłosić coś, czego dziś nie ma. Gdy poprawionej wersji nie będzie, decyzja należy do mnie.
- Sprawdzenie wyłączonego konta wymaga zmiany wprost w bazie wygenerowanego projektu, bo API jej nie umożliwia.
- Po sprawdzeniu zostają trzy katalogi projektów do usunięcia przeze mnie, bo agent nie może kasować plików z sekretami.
