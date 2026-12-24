# Shape: implementacja template packa Django + PostgreSQL

Stan dokumentu: 2026-12-24, wywiad zamknięty
Regulator: C:80

## Problem

Pack `backend_django_postgres` nie ma kodu, więc druga kombinacja ze specyfikacji, Nuxt + Django + PostgreSQL (KA-STACK-02), nie działa. Brakuje aplikacji, testów, wkładu do wspólnych plików projektu i dowodu, że całość działa z Nuxtem.

## Odbiorca i wyzwalacz

- Osoba, która uruchamia generator. Dostaje do wyboru drugi backend-db stack, pierwszy z bazą w osobnym kontenerze.
- Osoba, która rozwija wygenerowany projekt. Dostaje backend napisany tak, jak pisze się w Django, z testami i README, według którego dodaje własne zasoby.
- Wyzwalaczem jest sekcja 4 z `BACKLOG.md`. Pack jest też sprawdzianem rozszerzalności: dodanie Django nie może wymagać zmian w packu Nuxta ani w core (`5-zmiany.md` rozdz. 4.2).

## Stan obecny

Wszystko sprawdzone 2026-12-24.

Pack:

- Są w nim `manifest.yaml`, pusty plik `contributions/docker-compose.yml` i puste katalogi `backend` i `database`.
- Manifest wymaga `POSTGRES_PASSWORD` tylko w części `database`. Backend łączy się z bazą tym samym hasłem, więc też musi je mieć (`4-architektura.md` rozdz. 10.7, `standard_config.md`).
- Manifest podaje Django 6.1.2 i PostgreSQL 18.6. Najnowsze poprawki tych linii to 6.1.4 i 18.7. Django 6.1.4 łata dwie podatności o wadze high, w tym SQL injection (informacje o wydaniu 6.1.4).

Generator:

- Wszystkie 14 kroków działa. Zwykłe wywołanie samo buduje i uruchamia projekt, a potem odpala testy z `contracts/`, `make test` obu części, `make test-integration` i `make happy-path`. Projekt, który nie przejdzie, nie trafia do katalogu docelowego.
- Testy generatora przechodzą.

Reszta repozytorium:

- Pack Nuxta jest gotowy i działa z packiem FastAPI.
- Pack FastAPI jest wzorem dla makefile, układu README i zachowań, których kontrakt nie opisuje.

## Przyczyna źródłowa i historia łatek

nie dotyczy: nowa funkcjonalność

## Najmniejszy sensowny zakres

1. Aplikacja w `template/backend/`: endpointy health, rejestracja, logowanie i dane zalogowanego użytkownika, zgodnie z `2-specyfikacja.md` rozdz. 10.
2. Własny model użytkownika z migracją początkową.
3. Część `template/database/`: pliki środowiskowe i README. Baza działa na gotowym obrazie.
4. Testy jednostkowe i testy z prawdziwym PostgreSQL.
5. Narzędzia i makefile z celami ze `standard_code_quality.md`.
6. Obraz i deweloperski `docker-compose.yml`.
7. Contributions: usługi `backend` i `database`, migracje i testy w `docker-compose.yml` oraz wkład do README projektu.
8. README obu części.
9. Poprawiony manifest.
10. Test rozszerzalności z zasobem `notes`, na kopii poza repozytorium (`standard_architecture.md`).
11. Projekt Nuxt + Django złożony zwykłym wywołaniem generatora i sprawdzony w całości.

## Poza zakresem

- Zmiany w generatorze, w `contracts/`, w packach Nuxta i FastAPI i w dokumentach fazy 1. Gdy sprawdzenie projektu pokaże tam błąd, agent zatrzymuje się i opisuje potrzebną zmianę (`CLAUDE.md`, Granica autorstwa).
- Podniesienie wersji i poziomu stabilności packa. Zostaje 0.0.1 i alpha, tak jak w dwóch gotowych packach. [agent, C:80]
- Panel administracyjny Django. Specyfikacja go nie wymienia, a wymagałby kolumn uprawnień, sesji i plików statycznych.
- Osobny `standard_django.md`. Decyzje są w planie, a zasady kodu w README części.
- Interaktywna dokumentacja API. README części pokazuje szybkie sprawdzenie komendami `curl`.
- Reset hasła, potwierdzanie emaila, MFA i limit prób logowania (`2-specyfikacja.md` rozdz. 15, `standard_security.md`).
- Odhaczenie pozycji w `BACKLOG.md`. Robię to sam.

## Wymagania funkcjonalne

1. Backend przechodzi testy z `contracts/` bez żadnej zmiany w nich.
2. Hasło sprawdza się tylko pod kątem długości z kontraktu. Domyślne reguły Django odrzuciłyby `password`, czyli przykład ze specyfikacji (`2-specyfikacja.md` rozdz. 10.5).
3. Wartości pól nie są poprawiane po cichu. Spacje na początku i na końcu hasła i nazwy użytkownika zostają, a liczba zamiast tekstu daje 400. Tak działa pack FastAPI.
4. Nieznana ścieżka daje 404 z `detail` o wartości `Not Found`, a zła metoda 405 z `Method Not Allowed`. Body w innym formacie niż JSON daje 400 z `Invalid request data`. Specyfikacja tych przypadków nie opisuje, więc wzorem jest odpowiedź packa FastAPI.
5. Token podpisuje `DJANGO_SECRET_KEY`. Manifest nie ma osobnego sekretu na tokeny i nie dostaje nowego. [agent, C:80]
6. `make test` działa na osobnej bazie i nie dotyka danych uruchomionego projektu (`standard_tests.md`).
7. Start z wartościami z `.env.example` kończy się błędem, który nazywa zmienną i nie pokazuje jej wartości. Hasło do bazy sprawdza backend, bo gotowy obraz bazy przyjmie każde (`standard_config.md`).
8. `make full-check` przechodzi w katalogu części bez generatora.
9. Każda komenda z README jest uruchomiona przed oddaniem.
10. API stoi na Django REST Framework, a token robi PyJWT, tak jak w packu FastAPI. Gotowa biblioteka simplejwt odpada, bo dokłada do tokena pola spoza `standard_security.md` i nie deklaruje wsparcia dla Django 6.
11. Manifest przechodzi na Django 6.1.4 i PostgreSQL 18.7.
12. Email sprawdza walidator Django. Nietypowe adresy mogą więc dać inny wynik niż w FastAPI, np. `jan@firma.local` przechodzi w Django i we frontendzie, a FastAPI go odrzuca. Kontrakt wymaga tylko poprawnego adresu.
13. Użytkownik ma w bazie daty utworzenia i ostatniej zmiany, tak jak w packu FastAPI. API ich nie zwraca.

### Przebieg implementacji

Implementacja idzie bez przystanków, od pierwszego do ostatniego kroku planu. Na końcu są dwa review: `thesis-dod-review` w sesji, która pisała kod, i niezależny agent `thesis-dod-reviewer`. Gotowy pack przeglądam i commituję raz. Zatrzymuje agenta tylko brak w planie albo potrzeba zmiany poza packiem.

### Sprawdzenie na wygenerowanych projektach

Oba projekty powstają przez `python main.py <plik>`, z packami `frontend_nuxt` i `backend_django_postgres`, w nowych katalogach w `C:\wju\MyProjects`. [agent, C:80, tak jak przy packu Nuxta]

1. Porty inne niż domyślne: weryfikacja generatora, wszystkie testy jeszcze raz w gotowym projekcie, przejście aplikacji w przeglądarce, zatrzymana baza, konto wyłączone w bazie i ponowna generacja pod tą samą nazwą. Ten projekt wykrywa port wpisany na sztywno.
2. Konfiguracja bez portów, czyli 3000, 8000 i 5432: weryfikacja generatora i start projektu.

Po sprawdzeniu agent usuwa kontenery, obrazy i wolumeny obu projektów, a katalogi usuwam ja, bo hook nie pozwala agentowi kasować plików `.env`.

## Scenariusze: wejście, przebieg, oczekiwany stan na końcu

1. Nowy użytkownik. W projekcie Nuxt + Django rejestruje się, loguje i widzi swoje dane na `/`. Ekrany zachowują się tak samo jak z FastAPI.
2. Osoba, która uruchamia generator. Wybiera Nuxta i Django, a generator sam składa projekt, sprawdza go i kończy kodem 0.
3. Baza przestaje działać. `GET /health` dalej daje 200, `GET /health/db` i `GET /health/ready` dają 503 z kontraktu, a frontend pokazuje błąd serwera. Po powrocie bazy backend działa bez restartu.
4. Ponowna generacja pod tą samą nazwą. Projekt dostaje nowe hasło do bazy, a stary wolumen ma poprzednie, więc backend nie łączy się z bazą. README części `database` opisuje ten przypadek i `docker compose down -v`, z ostrzeżeniem o utracie danych.
5. Osoba, która rozwija projekt. Dodaje zasób `notes` według README części i zmienia tylko pliki, które README wymienia jako miejsca rejestracji.

## Podważenie własnych założeń

- Czy zielony generator wystarczy za dowód zgodności z Nuxtem? Nie w pełni. Testy nie pokażą ekranów, konta wyłączonego w bazie ani bazy zatrzymanej w trakcie pracy. To agent sprawdza osobno na złożonym projekcie.
- Czy zgodność z kontraktem znaczy, że Django odpowiada tak samo jak FastAPI? Nie. Domyślne zachowania frameworków się różnią, np. Django samo obcina spacje, zamienia liczbę na tekst i zwraca własne treści przy 404. Stąd wymagania 3 i 4.
- Czy pack jest natywny, skoro odrzuca domyślny model użytkownika i reguły haseł? Tak. Własny model użytkownika to zwykła droga w Django, a kontrakt ma pierwszeństwo: loguje się emailem, a nazwa użytkownika jest opcjonalna.

## Reguły domenowe albo jawne TODO

- Reguły pól i odpowiedzi są w `2-specyfikacja.md` rozdz. 10, a dane użytkownika w rozdz. 11.
- Email jest zapisywany i porównywany w całości małymi literami, a brak nazwy użytkownika to `null` (`standard_database.md`).

## Uwagi o danych, wydajności i bezpieczeństwie

- Komunikat PostgreSQL o naruszeniu unikalności zawiera wartość pola, czyli email. Nie może trafić do logu backendu ani bazy (`standard_logging.md`).
- Port bazy jest wystawiony na hosta, tylko na `127.0.0.1` (`standard_security.md`).
- Limit połączenia z bazą jest krótszy niż limit healthchecku (`standard_errors.md`).
- Pack nie zakłada żadnego konta z domyślnym hasłem (`standard_security.md`).

## Otwarte pytania

Brak.
