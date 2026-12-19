# PRD: implementacja template packa Nuxta

Stan dokumentu: 2026-12-15

## Cel

Generator ma złożyć projekt, który działa w całości: ktoś uruchamia go jedną komendą, zakłada konto, loguje się i widzi swoje dane. Frontend z tego projektu ma być bazą, do której właściciel dokłada własne strony bez poprawiania tego, co już jest.

## Problem i jego skutki

Pack frontendu deklaruje technologię i adres backendu, ale nie ma kodu. Przez to:

- wygenerowany projekt nie da się zbudować, więc żadna kombinacja z `2-specyfikacja.md` rozdz. 6 nie działa,
- nie ma testów, które pokazują, że frontend i backend rozumieją ten sam kontrakt,
- nie mam na czym sprawdzić weryfikacji w generatorze, gdy będę ją pisał,
- reguły z `standard_nuxt.md` są sprawdzone tylko na próbnym projekcie, bez rejestracji, wylogowania i strony błędu w pełnej postaci.

## Zakres

1. Aplikacja frontendu z rejestracją, logowaniem, stroną z danymi użytkownika, wylogowaniem i stroną 404.
2. Cztery rodzaje testów: jednostkowe, stron, integracyjne z backendem i happy path.
3. Komendy developerskie takie same jak w pozostałych packach i ustawienia edytora.
4. Obraz frontendu i wkład packa do konfiguracji Dockera całego projektu.
5. README części i wkład do README projektu.
6. Sprawdzenie packa z backendem FastAPI na dwóch wygenerowanych projektach.
7. Sprawdzenie, czy nowa strona da się dodać bez zmian w istniejącym kodzie.
8. Poprawki w `standard_nuxt.md` tam, gdzie wywiad albo implementacja zmienia regułę.

## Poza zakresem

Pełną listę z powodami ma `SHAPE.md`. Najważniejsze:

- pack Django i kombinacja z nim,
- zmiany w generatorze, testach kontraktu, packu FastAPI i dokumentach fazy 1. Agent opisuje potrzebną zmianę i czeka na mnie,
- docelowy wygląd, motyw i ikona aplikacji,
- testy w przeglądarce i pomiar pokrycia testami,
- drugie pole z hasłem, reset hasła i automatyczne logowanie po rejestracji.

## Wymagania funkcjonalne

Zachowanie aplikacji opisują `2-specyfikacja.md` rozdz. 9.1 i 10 oraz `standard_nuxt.md` rozdz. 8-13. Poniżej są wymagania, które dochodzą z wywiadu albo mówią, co z tych dokumentów ma być widoczne w wyniku.

### Konto i sesja

- W-1. Użytkownik zakłada konto, loguje się i widzi swoje dane. Każdy krok działa bez przeładowania strony i bez zmiany plików projektu.
- W-2. Aplikacja zachowuje się zgodnie z każdym wierszem tabeli sytuacji w `standard_nuxt.md` rozdz. 10.
- W-3. Wylogowanie jest dostępne na każdej chronionej stronie, także gdy dane się ładują albo backend zwraca błąd. Działa bez odpowiedzi backendu.
- W-4. Awaria backendu nikogo nie wylogowuje. Użytkownik widzi przyczynę i ponawia próbę przyciskiem.

### Strony i formularze

- W-5. Ekrany mają układ i teksty z `SHAPE.md`, sekcja Ekrany, a komunikaty są z `standard_nuxt.md` rozdz. 13.
- W-6. Użytkownik może zobaczyć wpisane hasło, zanim wyśle formularz, na rejestracji i na logowaniu.
- W-7. Logowanie i rejestracja prowadzą do siebie nawzajem. Po przejściu przez rejestrację użytkownik ląduje na stronie głównej aplikacji, a nie pod adresem, z którego wypadł.
- W-8. Formularz sprawdza pola według `2-specyfikacja.md` rozdz. 10.1, zanim wyśle żądanie, i pokazuje błąd przy polu.

### Testy i komendy

- W-9. Pack ma testy wymagane przez KA-TEST-02, KA-TEST-04 i KA-TEST-06. Testy działają w kontenerach, bez instalowania zależności na komputerze.
- W-10. Testy integracyjne i happy path sprawdzają każdy backend, który spełnia kontrakt. Nie wiedzą, który pack im odpowiada.
- W-11. Komendy developerskie packa przechodzą w jego katalogu bez generatora.

### Projekt

- W-12. Projekt z tym packiem uruchamia się i zatrzymuje zgodnie z KA-DOCKER-01, KA-DOCKER-02 i KA-DOCKER-04, na portach z konfiguracji i na domyślnych.
- W-13. Frontend bez adresu backendu nie startuje, a gdy backend nie wstanie, frontend działa i pokazuje brak połączenia.
- W-14. Do projektu trafiają tylko pliki potrzebne jego właścicielowi, bez dokumentu z regułami dla agenta i bez pozostałości po pracy nad packiem.

### Rozszerzanie i dokumentacja

- W-15. Nową chronioną stronę z listą z API da się dodać według samego README części, bez zmiany istniejących plików.
- W-16. README części i wkład do README projektu opisują to, czego wymaga KA-OUT-03, w układzie znanym z packa FastAPI. Opisują tylko lokalne uruchomienie i rozwijanie.
- W-17. `standard_nuxt.md` opisuje pack po zmianach, także w trzech miejscach zmienionych przez wywiad.

### Przebieg

- W-18. Implementacja staje trzy razy, a ja po każdym przystanku przeglądam zmiany. Następny etap zaczyna się po moich uwagach:
  1. Szkielet, komendy, klient HTTP i sesja razem z testami oraz środowisko, w którym testy działają w kontenerze.
  2. Ekrany, ochrona stron i formularze razem z testami stron.
  3. Obraz aplikacji, wkład do projektu, README, testy integracyjne, happy path i sprawdzenie na wygenerowanych projektach.

Sesja jest w pierwszym etapie, bo to ona używa klienta HTTP. Bez niej klient byłby dla sprawdzeń packa martwym kodem, a K-1 wymaga, żeby przechodziły na każdym przystanku. Środowisko testowe też jest w pierwszym, bo bez niego testów z dwóch pierwszych etapów nie da się odpalić. Testy integracyjne i happy path są w trzecim, bo potrzebują działającego projektu, a test, którego nikt nie uruchomił, niczego nie dowodzi. [agent, C:100]

## Kryteria akceptacji

- K-1 (W-11). Pełny zestaw sprawdzeń packa, razem z testami i skanem podatności, przechodzi w jego katalogu bez generatora. Na przystankach przechodzi dla tego, co już powstało.
- K-2 (W-2, W-4). Każda sytuacja z `standard_nuxt.md` rozdz. 10 ma test, który sprawdza, co widzi użytkownik i co dzieje się z tokenem.
- K-3 (W-3). Testy sprawdzają wylogowanie przy danych, przy ładowaniu i przy błędzie. Po nim tokena nie ma, a dane poprzedniej osoby nie są widoczne.
- K-4 (W-5, W-8). Każdy komunikat z `standard_nuxt.md` rozdz. 13 ma test, który go wywołuje. Każda reguła pola ma test po obu stronach granicy.
- K-5 (W-6, W-7). Testy sprawdzają pokazanie i ukrycie hasła oraz stronę, na której użytkownik ląduje po przejściu przez rejestrację.
- K-6 (W-9, W-10, W-12). Na projekcie z portami 3100 i 18000 działają oba kontenery, backend i frontend są healthy, przechodzą testy obu części i testy integracyjne, a happy path przechodzi dwa razy pod rząd. `docker compose down` zatrzymuje projekt.
- K-7 (W-12). Projekt z konfiguracji bez portów startuje, a testy integracyjne i happy path przechodzą.
- K-8 (W-1, W-2, W-4, W-5, W-13). Na pierwszym projekcie agent przechodzi w przeglądarce scenariusze 1-3 z `SHAPE.md`, a do tego: wygasły token, wyłączone konto, nieznany adres i adres powrotu prowadzący na obcą stronę. Każdy ma zapisany wynik, a konsola przeglądarki nie ma wpisów diagnostycznych aplikacji.
- K-9 (W-13). Kontener frontendu bez adresu backendu kończy się błędem, który nazywa brakującą zmienną. Z adresem działa bez uprawnień roota, a jego port jest dostępny tylko z mojego komputera.
- K-10 (W-14). Lista plików frontendu w projekcie nie ma niczego poza plikami aplikacji, testów, konfiguracji i README, a w plikach środowiskowych nie zostaje żaden token portu.
- K-11 (W-15). Na kopii packa powstaje strona z listą notatek, zrobiona tylko według README. Lista zmienionych istniejących plików jest pusta, a sprawdzenia packa przechodzą.
- K-12 (W-16). Każda komenda z obu README została uruchomiona, a README projektu spełnia KA-OUT-03 i KA-TEST-05.
- K-13 (W-17). `standard_nuxt.md` nie jest sprzeczny z kodem ani z `SHAPE.md`, a jego checklista jest przejrzana.
- K-14 (zakres). Poza packiem i katalogiem inicjatywy agent niczego w repozytorium nie zmienił, a testy generatora przechodzą.
- K-15 (W-18). `REVIEW.md` ma wpis z każdego przystanku i dwa końcowe review, w sesji i niezależne, bez otwartych blokerów.

Kryteria fazy 1, których dotyka ta inicjatywa:

| Kryterium                       | Rozliczenie                                                       |
| ------------------------------- | ----------------------------------------------------------------- |
| KA-OUT-01, KA-OUT-02            | K-6, K-10                                                         |
| KA-OUT-03                       | K-12                                                              |
| KA-DOCKER-01 do KA-DOCKER-04    | K-6, K-7                                                          |
| KA-COMM-01                      | K-6, K-8                                                          |
| KA-TEST-02                      | K-1                                                               |
| KA-TEST-04, KA-TEST-06          | K-6, K-7                                                          |
| KA-TEST-05                      | K-12, po mojej zmianie w generatorze                              |
| KA-EXT-02, KA-EXT-05, KA-EXT-06 | K-1, K-6                                                          |
| KA-QUALITY-01 do KA-QUALITY-04  | moja ocena na przystankach i K-15                                 |
| KA-STACK-01                     | częściowo: projekt działa, ale sprawdza go agent, a nie generator |

KA-STACK-01 domknie dopiero weryfikacja w generatorze, która jest po mojej stronie.

## Reguły domenowe

- Kontrakt API, reguły pól i treści błędów są w `2-specyfikacja.md` rozdz. 10. Frontend ich nie zmienia i nie dokłada reguł, których backend nie zna.
- Frontend nie wie, który backend mu odpowiada (`4-architektura.md` rozdz. 4.1). O poprawności danych i o dostępie decyduje backend.
- Dane użytkownika i token nie trafiają do adresu strony, do logu ani do konsoli.
- Przy rozbieżności między `standard_nuxt.md` a `SHAPE.md` tej inicjatywy wygrywa `SHAPE.md`, a standard zostaje poprawiony.

## Zależności i wpływ na inne części

- Przed sprawdzeniem na projektach dopisuję w generatorze komendę testów integracyjnych do zakończenia README projektu. Bez tego K-12 nie przejdzie. Agent przed generacją sprawdza, czy zmiana już jest.
- Generator jest w trakcie moich zmian. Gdy przestanie generować z powodu mojej pracy, agent mówi, co zobaczył, i nie naprawia tego.
- Pack FastAPI jest drugą stroną sprawdzenia i zostaje bez zmian. Błąd znaleziony po jego stronie zatrzymuje agenta.
- Weryfikacja w generatorze będzie wołać komendy testów z tego packa, więc ich nazwy i kody wyjścia stają się kontraktem (`4-architektura.md` rozdz. 13.4 i 15).
- Pack Django dostanie te same testy integracyjne i happy path bez żadnych zmian we frontendzie.

## Ryzyka i uwagi

- Do końca trzeciego etapu projekt z tym packiem nadal się nie zbuduje. Commity po dwóch pierwszych przystankach zostawiają pack niekompletny, tak jak jest dzisiaj.
- Żaden automatyczny test nie wykryje, że zbudowana strona nie uruchamia się w przeglądarce. Pokazuje to tylko K-8, więc po każdej późniejszej zmianie ekranów trzeba je obejrzeć ponownie.
- Skan podatności może zgłosić coś, czego dziś nie ma. Gdy poprawionej wersji nie będzie, decyzja należy do mnie.
- Konto z bardzo nietypowym adresem email, założone poza formularzem, nie zaloguje się na stronie. To zaakceptowany skutek różnic między bibliotekami (`standard_nuxt.md` rozdz. 12).
- Cudzy skrypt uruchomiony na stronie odczyta token. Ryzyko jest zaakceptowane (`standard_nuxt.md` rozdz. 10).
- Sprawdzenie wyłączonego konta wymaga zmiany wprost w bazie wygenerowanego projektu, bo API jej nie umożliwia. Dotyczy to tylko projektu do sprawdzenia.
- Testy zostawiają konta w bazie pierwszego projektu, więc zobaczę je, gdy będę go przeglądał.
