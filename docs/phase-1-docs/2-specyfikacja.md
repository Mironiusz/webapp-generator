# Specyfikacja

Stan: 20.12.2026

## 1. Cel dokumentu

Dokument określa, co generator ma robić oraz jakie warunki musi spełniać wygenerowany projekt, ale nie narzuca sposobu implementacji wewnętrznej generatora.

## 2. Zakres specyfikacji

Specyfikacja obejmuje:

- działanie generatora
- format danych wejściowych
- wymagany wynik generacji
- minimalne wymagania wobec wygenerowanej aplikacji
- kontrakt API
- kontrakt danych
- testy
- wymagania niefunkcjonalne

Specyfikacja nie obejmuje:

- konkretnych klas i modułów generatora
- struktury wewnętrznej implementacji
- szczegółów architektury template packów

## 3. Role użytkowników

- Użytkownik generatora - programista, który chce wygenerować szkielet aplikacji webowej.
- Autor rozszerzenia - programista dodający obsługę nowej technologii

## 4. Tryby pracy generatora

Generator zapewni dwa tryby: kreatora i pliku konfiguracyjnego. Wynika to z założenia, że tryb kreatora jest przystępny, ale po kilku razach przechodzenie przez niego w podobny sposób staje się irytujące. Ten problem rozwiązuje plik konfiguracyjny. Umożliwi on też szybsze testowanie generatora.

### 4.1 Tryb kreatora

Użytkownik odpowiada na pytania i podejmuje decyzje:

- nazwa projektu
- katalog docelowy, czyli istniejący katalog, w którym powstanie projekt
- frontend
- backend-db stack
- porty albo wartości domyślne
- zmienne środowiskowe albo wartości domyślne

Po zakończeniu kreatora generator zapisuje odpowiedzi jako plik konfiguracyjny i podaje jego ścieżkę, żeby można było ponowić generację bez kreatora.

### 4.2 Tryb pliku konfiguracyjnego

Generator przyjmuje plik konfiguracyjny i działa bez jakiejkolwiek interakcji. Niepusty katalog projektu, który w kreatorze wymaga potwierdzenia użytkownika, w trybie pliku konfiguracyjnego kończy się błędem, chyba że generator uruchomiono z flagą `--force`.

## 5. Dane wejściowe generatora

Dane wejściowe są określane na podstawie kreatora lub pliku konfiguracyjnego.

- version - wersja formatu, obecnie 1 (tylko w pliku konfiguracyjnym)
- project.name
- project.output_dir - katalog docelowy
- frontend - nazwa katalogu template packa frontendu
- backend - nazwa katalogu template packa backend-db stacka
- ports.frontend
- ports.backend
- ports.database (gdy backend korzysta z osobnej bazy danych)
- envs, osobno dla każdej części projektu

Projekt powstaje w katalogu projektu o nazwie project.name wewnątrz katalogu docelowego. Katalog docelowy musi istnieć, ale nie musi być pusty. Katalog projektu nie może istnieć albo musi być pusty, chyba że użytkownik potwierdzi jego użycie w kreatorze albo uruchomi generator z flagą `--force`.

Nazwa projektu składa się z małych liter, cyfr oraz znaków `_` i `-`, zaczyna się literą, kończy literą albo cyfrą i ma najwyżej 127 znaków. Katalog docelowy jest podawany jako ścieżka bezwzględna. Port jest liczbą całkowitą od 1 do 65535.

Sekrety, np. klucz podpisu tokenów JWT, to zmienne środowiskowe bez wartości domyślnych. Jeśli nie zostały podane, generator tworzy je losowo osobno dla każdego projektu. Nazwa zmiennej środowiskowej ma co najmniej 3 znaki, składa się z wielkich liter, cyfr i znaku `_` i nie zaczyna się cyfrą. Wartość ma co najmniej 32 znaki i składa się z liter, cyfr oraz znaków `.`, `_` i `-`.

## 6. Wspierane technologie i kombinacje

Generator musi wspierać następujące kombinacje:

- Nuxt + FastAPI + SQLite
- Nuxt + Django + PostgreSQL

Generator w tej wersji nie musi obsługiwać kombinacji spoza tej listy, ale musi być rozszerzalny o nowe frameworki frontendowe i backendowe.

## 7. Wynik działania generatora

Generowane są:

- katalog projektu
- frontend
- backend
- konfiguracja Docker Compose
- konfiguracja środowiskowa
- pliki ignorowania
- dokumentacja README
- testy

### 7.1 Struktura wygenerowanego projektu

```text
|--/frontend
|--/backend
|--/database *opcjonalny
|--.env
|--.env.example
|--README.md
|--docker-compose.yml
|--.gitignore
```

## 8. Wymagania funkcjonalne generatora

- Generator musi umożliwiać utworzenie projektu na podstawie kreatora.
- Generator musi umożliwiać utworzenie projektu na podstawie pliku konfiguracyjnego.
- Generator musi walidować konfigurację przed rozpoczęciem generacji.
- Generator musi odrzucać konfigurację, która wskazuje nieistniejący template pack albo template pack złego typu, np. frontend jako backend.
- Generator musi wykrywać konflikty portów.
- Generator musi uruchomić wygenerowany projekt i jego testy, a do katalogu projektu przenieść go dopiero, gdy testy przejdą.
- Generator musi utworzyć projekt w katalogu docelowym.
- Generator nie może pozostawić częściowo wygenerowanego projektu w katalogu projektu.
- Generator musi raportować czas generacji i podstawowe statystyki.

Generator musi przerwać działanie przed rozpoczęciem generacji, jeśli:

- wskazany template pack nie istnieje albo ma zły typ
- brakuje wymaganych danych wejściowych
- katalog docelowy nie istnieje albo nie pozwala na zapis
- katalog projektu istnieje i nie jest pusty, a użytkownik nie potwierdził jego użycia ani nie użył flagi `--force`
- porty części projektu są skonfliktowane
- port części projektu jest zajęty przez inny proces
- zmienne środowiskowe są niepoprawne

## 9. Wymagania funkcjonalne wygenerowanej aplikacji

### 9.1 Frontend

- routing
- strona logowania
- strona rejestracji
- strona aplikacji
- strona 404
- klient HTTP do backendu
- obsługa tokena JWT
- obsługa błędu logowania
- testy jednostkowe
- testy integracyjne
- test happy path

### 9.2 Backend

- endpoint health, db i ready
- endpoint login
- endpoint register
- endpoint zwracający dane aktualnego użytkownika
- obsługa CORS
- obsługa JWT
- testy jednostkowe
- testy integracyjne

### 9.3 Baza danych

Baza danych jest w PostgreSQL lub w SQLite.

Backend zapewnia:

- migracje
- minimalny model użytkownika
- strukturę danych wymaganą do działania podstawowego mechanizmu uwierzytelniania

### 9.4 Komunikacja

- działa komunikacja frontend-backend
- działa komunikacja backend-db

"Działanie" definiuję przejściem testów integracyjnych oraz testu happy path.

## 10. Kontrakt HTTP API

### 10.1 Zasady wspólne

Endpointy health są wystawione bez prefiksu. Pozostałe endpointy są wystawione pod prefiksem `/api/v1`. Ścieżki w kontrakcie są podane w pełnej formie.

Każde body requestu i każda odpowiedź mają typ `application/json`.

#### Format błędów

Każdy błąd ma postać:

```json
{
  "detail": "Komunikat błędu"
}
```

Wartości `detail` są stałymi wymienionymi przy endpointach, żeby testy mogły porównywać je dosłownie.

Każda odpowiedź ze statusem 401 zawiera nagłówek `WWW-Authenticate: Bearer`.

Każdy endpoint może dodatkowo zwrócić status 500 z `detail` o wartości `Internal server error` dla nieobsłużonego błędu serwera. Kryteria akceptacyjne nie testują tej odpowiedzi.

#### Walidacja danych wejściowych

Naruszenie którejkolwiek reguły daje status 400 z `detail` o wartości `Invalid request data`. Odpowiedź nie wskazuje, która reguła została naruszona, dlatego frontend stosuje te same reguły po swojej stronie.

- brak wymaganego pola albo zły typ pola
- `email`: poprawny adres email, najwyżej 254 znaki
- `password`: od 8 do 128 znaków
- `username`: jeśli podany, od 3 do 64 znaków

Adres email jest zapisywany i porównywany małymi literami, więc adresy różniące się tylko wielkością liter oznaczają to samo konto.

Pola spoza kontraktu w body requestu są ignorowane i nie wpływają na wynik, np. `is_active` wysłane przy rejestracji.

#### Obiekt użytkownika

Wszystkie endpointy zwracające użytkownika używają tego samego kształtu:

```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "is_active": true
}
```

Pole `username` ma wartość `null`, gdy użytkownik nie podał go przy rejestracji. Hash hasła nigdy nie jest zwracany.

### 10.2 GET /health

Endpoint służy do sprawdzenia, czy backend odpowiada. Nie sprawdza bazy danych.

#### Response 200

```json
{
  "status": "ok"
}
```

### 10.3 GET /health/db

Endpoint służy do sprawdzenia, czy backend łączy się z bazą danych.

Pole `database_status` przyjmuje wartości `up` albo `down`.

#### Response 200

```json
{
  "status": "ok",
  "database_status": "up"
}
```

#### Response 503

```json
{
  "status": "degraded",
  "database_status": "down"
}
```

### 10.4 GET /health/ready

Endpoint służy do sprawdzenia, czy backend jest gotowy do obsługi ruchu: baza danych odpowiada i ma wdrożone wszystkie migracje.

Pole `schema_status` przyjmuje wartości:

- `ready`: schema jest zgodna z najnowszą migracją
- `not_migrated`: baza odpowiada, ale brakuje migracji
- `unknown`: nie dało się sprawdzić schemy, bo baza nie odpowiada

#### Response 200

```json
{
  "status": "ok",
  "database_status": "up",
  "schema_status": "ready"
}
```

#### Response 503, brak migracji

```json
{
  "status": "degraded",
  "database_status": "up",
  "schema_status": "not_migrated"
}
```

#### Response 503, baza nie odpowiada

```json
{
  "status": "degraded",
  "database_status": "down",
  "schema_status": "unknown"
}
```

### 10.5 POST /api/v1/auth/register

Endpoint służy do utworzenia konta użytkownika. Pole `username` jest opcjonalne.

#### Request

```json
{
  "username": "admin",
  "email": "admin@example.com",
  "password": "password"
}
```

#### Response 201

```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "is_active": true
}
```

#### Response 400

```json
{
  "detail": "Invalid request data"
}
```

#### Response 409

Zwracany, gdy istnieje już użytkownik z takim samym `email` albo takim samym `username`. Odpowiedź nie wskazuje, które pole koliduje.

```json
{
  "detail": "User already exists"
}
```

### 10.6 POST /api/v1/auth/login

Endpoint służy do zalogowania użytkownika i zwrócenia tokena JWT.

#### Request

```json
{
  "email": "admin@example.com",
  "password": "password"
}
```

#### Response 200

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

#### Response 400

```json
{
  "detail": "Invalid request data"
}
```

#### Response 401

Zwracany dla nieistniejącego adresu email i dla złego hasła. Odpowiedź nie rozróżnia tych przypadków.

```json
{
  "detail": "Invalid credentials"
}
```

#### Response 403

Zwracany, gdy dane logowania są poprawne, ale użytkownik jest nieaktywny. Nieaktywny użytkownik nie dostaje tokena.

```json
{
  "detail": "Inactive user"
}
```

### 10.7 GET /api/v1/auth/me

Endpoint służy do pobrania danych aktualnie zalogowanego użytkownika na podstawie tokena JWT.

#### Request

Brak body.

Wymagany nagłówek:

```text
Authorization: Bearer <access_token>
```

#### Response 200

```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "is_active": true
}
```

#### Response 401

Zwracany, gdy nagłówka brakuje, token jest niepoprawny, wygasł albo wskazuje użytkownika, który nie istnieje.

```json
{
  "detail": "Not authenticated"
}
```

#### Response 403

```json
{
  "detail": "Inactive user"
}
```

## 11. Kontrakt danych

Minimalny model użytkownika musi pozwalać na:

- jednoznaczną identyfikację użytkownika
- logowanie za pomocą emaila
- rejestrację za pomocą emaila
- weryfikację hasła zapisanego jako hash
- oznaczenie użytkownika jako aktywnego lub nieaktywnego

Kontrakt danych nie wymaga identycznej fizycznej struktury wszystkich tabel dla każdego backendu. Backend może posiadać dodatkowe tabele techniczne wymagane przez framework.

## 12. Wymagania środowiskowe

Środowiskiem wygenerowanego projektu będzie zbiór kontenerów Docker. Projekt uruchamiany jest przez:

```
docker compose up -d --build
```

Każda konfiguracja zawiera kontenery:

- backend
- frontend

Dodatkowy kontener database powstaje dla stacków korzystających z osobnej usługi bazy danych, np. Django + PostgreSQL. W przypadku SQLite baza danych działa jako plik obsługiwany przez backend.

Konfiguracja może zawierać jednorazowe usługi inicjalizujące, np. migracje bazy danych. Backend startuje dopiero wtedy, gdy każda z nich zakończy się kodem 0.

Kontener backend ma healthcheck oparty o `GET /health/ready`.

Wymagane pliki poza kontenerami:

- .env i .env.example w katalogu głównym i w każdej części projektu
- docker-compose.yml
- Dockerfile frontendowy
- Dockerfile backendowy

Na hoście potrzebne są:

- Docker z Docker Compose v2
- make do testów i komend developerskich

Generator też ich wymaga, bo w weryfikacji uruchamia projekt i jego testy. Do działania potrzebuje też Pythona 3.13 albo nowszego i gita.

## 13. Wymagania testowe

- testy jednostkowe backendu
- testy jednostkowe frontendu
- testy integracyjne backend-db
- testy integracyjne frontend-backend
- test happy path: rejestracja, logowanie i pobranie danych aktualnego użytkownika klientem HTTP frontendu na działającym projekcie

Testy uruchamiane są w kontenerach Docker, bez instalowania zależności projektu na hoście.

## 14. Wymagania niefunkcjonalne

### Idempotentność

Kilka uruchomień generatora dla tej samej konfiguracji musi dawać projekt o takiej samej strukturze jak jedno uruchomienie, niezależnie od tego, czy poprzednie się udało.

### Atomowość

Nowy projekt musi pojawiać się w katalogu projektu w całości albo wcale.

### Deterministyczność

Dla tej samej konfiguracji generator powinien tworzyć taki sam wynik strukturalny.

### Rozszerzalność

Dodanie nowego frontendu albo backendu nie może wymagać zmian w istniejących template packach ani istotnych zmian w głównej logice generatora.

### Niezależność wygenerowanego projektu od generatora

Wygenerowany projekt musi być możliwy do uruchomienia bez generatora.

### Jakość wygenerowanego projektu

Wygenerowany projekt musi spełniać szeroko pojęte dobre praktyki programistyczne, między innymi:

- zasady SOLID
- zasada DRY
- testy jednostkowe dla kluczowych elementów backendu i frontendu
- testy integracyjne potwierdzające działającą komunikację frontend-backend oraz backend-db
- samodokumentujący się, czytelny kod z docstringami funkcji, ale bez komentarzy linijkowych
- pliki dokumentacyjne informujące, jak rozszerzać moduły i zgodnie z jakimi standardami zostały one stworzone

Użytkownik generatora musi móc rozszerzać projekt według wzoru istniejących modułów, bez wprowadzania nowych standardów.

## 15. Ograniczenia

- brak Kubernetes
- brak TLS i obsługi certyfikatów
- brak Nginx i reverse proxy
- brak load balancingu
- brak automatycznego CI/CD
- brak deploymentu na serwer produkcyjny
- brak osobnych kontenerów dev i prod
- brak SSO i MFA
- brak resetu hasła i potwierdzania adresu email
- brak wysyłki wiadomości email i integracji z dostawcą poczty
- brak pełnego systemu zarządzania tożsamością użytkownika
- brak monitoringu i logowania produkcyjnego na poziomie infrastruktury serwerowej
