# Stan

19.12.2026

## Po co

Te pliki pozwolą mi łatwiej układać sobie pracę krok po kroku i dzielić ją na nieco mniejsze wersje, będące checkpointami. Dzięki temu będę mógł łatwiej niż tylko porównując ze spec i KA oszacować, ile jeszcze zostało mi do zrobienia i czy mogę na przykład zrobić coś więcej.

## Zakres

### 1. Template pack fastapi

#### Fundament

- [x] Struktura aplikacji z podziałem na warstwy
- [x] Konfiguracja z plików env z walidacją i ochroną sekretów
- [x] Narzędzia jakości i makefile
- [x] Asynchroniczna baza SQLite, model użytkownika i migracje

#### Kontrakt HTTP API

- [x] Endpointy health ze sprawdzaniem bazy i migracji
- [x] Rejestracja z walidacją i hashowaniem haseł
- [x] Logowanie tokenem JWT i pobranie aktualnego użytkownika
- [x] Obsługa błędów, dokumentacja OpenAPI i CORS

#### Testy

- [x] Podstawowe testy jednostkowe konfiguracji by coś przechodziło `make check`
- [x] Testy jednostkowe i integracyjne backend-db
- [x] Testy integracyjne endpointów rejestracji, logowania i pobrania użytkownika
- [x] Uruchamianie testów w kontenerach

#### Uruchomienie i dokumentacja

- [x] Obraz Docker bez zbędnych plików, uruchamiany jako nie-root
- [x] Docker Compose z migracjami, trwałą bazą i healthcheckiem
- [x] README z instrukcją uruchomienia
- [x] Uzupełnienie README o strukturę, rozszerzanie i komendy

#### Forma template packa

- [x] Manifest i parametry dla generatora
- [x] Wkład packa do wspólnych plików projektu
- [x] Wykluczenie plików sandboxa
- [x] Port w docker-compose.yml ze zmiennej BACKEND_PORT z głównego .env (architektura 14.5)
- [x] Obraz w docker-compose.yml bez stałej nazwy (architektura 8.3)

#### Poprawki

- [x] Poprawki zgodności i bezpieczeństwa zasugerowane przez czata
- [x] Porządki w kodzie i dokumentach

### 2. Szkielet całego pipelinu oraz core

#### Ponowny przegląd architektury

- [x] przegląd architektury i próba doszukania się potencjalnych problemów
- [x] doprecyzowanie nazewnictwa i usunięcie ewentualnych rozjazdów
- [x] rozważenie rezygnacji ze State lub State jako nice-to-have (chyba że dosłownie wyniknie z pipelinu, że to jest łatwe: hash konfiigu + zapisanie stanu pipelinu)
- [x] opisanie moich rozważań co do rezygnacji z powodu braku czasu z Reacta (lub zrobienie bardzo bazowego, niekoniecznie dopracowanego template packa) oraz przejścia z Django na ASP.Net

#### Szkielet core

- [x] Obiekty i architektoniczne fundamenty core
- [x] Wykonanywanie planu generacji
- [x] Obsługa pipelinu

#### Konfiguracja

- [x] Format pliku konfiguracyjnego
- [x] Odczyt manifestu
- [x] Normalizacja konifguracji (pełne 6.5)
- [x] Walidacja konfiguracji (pełne 6.6)
- [x] Obsługa dla Django, by sekret o tej samej nazwie w różnych częściach projektu miał taką samą wartość
- [x] Sprawdzanie, że każda część ma jednego właściciela i może deklarować envy tylko gdy deklaruje porty
- [x] Błąd ładowania, gdy katalog template nie ma katalogu zadeklarowanej części (architektura 13.4)
- [x] Normalizacja bez łączenia sekretów z kilku manifestów i bez pomijania sekretów części bez portu

#### Pipeline

- [x] Obiekty i architektoniczne fundamenty pipelinu
- [x] Zdefiniowanie każdego z kroków pipelinu w kodzie

#### Plan generacji i generacja

- [x] Określenie formatu planu generacji
- [x] Implementacja planu generacji

### 3. Template pack nuxta

#### Fundament

- [x] nowy projekt Nuxta
- [x] wybór docelowego układu plików i modułów
- [x] routing
- [x] Forma packa Nuxta

#### Strony bez backendu

- [x] strona logowania
- [x] strona rejestracji
- [x] strona aplikacji
- [x] strona 404

#### Integracja z backendem

- [x] integracja stron z backendem
- [x] obsługa tokena JWT
- [x] obsługa błędu logowania

#### Testy

- [x] testy jednostkowe
- [x] testy integracyjne
- [x] test happy path

### 4. Template pack django

#### Fundament

- [x] Struktura aplikacji Django
- [x] Konfiguracja z plików env z walidacją i ochroną sekretów
- [x] Narzędzia jakości i makefile
- [x] Baza PostgreSQL, model użytkownika i migracje

#### Kontrakt HTTP API

- [x] Endpointy health ze sprawdzaniem bazy i migracji
- [x] Rejestracja, logowanie tokenem JWT i pobranie aktualnego użytkownika
- [x] Obsługa błędów zgodna z formatem kontraktu

#### Testy

- [x] Testy jednostkowe i integracyjne backend-db
- [x] Testy integracyjne endpointów rejestracji, logowania i pobrania użytkownika

#### Uruchomienie i forma template packa

- [x] Docker Compose z usługą bazy, migracjami i healthcheckiem
- [x] README z instrukcją uruchomienia
- [x] Manifest i wkład packa do wspólnych plików projektu

### 5. Ukończenie generatora

#### Testy generatora, potem testy razem z implementacją

- [x] Testy rejestru
- [x] Testy wczytywania konfiguracji
- [x] Testy normalizacji konfiguracji
- [x] Testy walidacji konfiguracji
- [x] Testy tworzenia generation planu
- [x] Testy kontraktów wywoływane z generatora

#### Pozostałe

- [x] Przerwanie generacji po błędzie kroku
- [x] Format i sklejanie plików contributions: zasady
- [x] Procedura cleanupu stagingu
- [x] Cleanup po błędzie w kroku, po ctrl+c oraz na początku uruchomienia, jeśli katalog nie jest pusty
- [ ] Dokumentacja generatora

#### Implementacja budujących kroków pipelinu

- [x] Pipeline krok 1
- [x] Pipeline krok 2
- [x] Pipeline krok 3
- [x] Pipeline krok 4
- [x] Pipeline krok 12
- [x] Pipeline krok 13
- [x] Pipeline krok 14

#### Implementacja pozostałych kroków pipelinu

- [x] Pipeline krok 11
- [x] Pipeline krok 5
- [x] Pipeline krok 6
- [x] Pipeline krok 7
- [x] Pipeline krok 9
- [x] Pipeline krok 10
- [x] Pipeline krok 8

#### CLI

- [x] Wybór frameworka pod CLI. Sprawdzenie go i przetestowanie możliwości
- [x] Implementacja części argparse
- [x] Implementacja części questionary
- [x] Zebranie danych wejściowych od użytkownika
- [x] Zapis odpowiedzi kreatora jako plik konfiguracyjny
- [x] Obsługa przejścia przez cały proces przez CLI
- [x] Flaga --force
- [x] Kody wyjścia generatora

#### Statistics

- [ ] Model statystyk
- [ ] Zbieranie statystyk kroków poza pipelinem
- [ ] Zbieranie statystyk kroków pipeline'u
- [ ] Wyświetlenie statystyk w CLI jako ostanti krok

### 6. Stworzenie pracy inżynierskiej

- [ ] napisanie tekstu pracy w md
- [ ] przeniesienie pracy na docelowy format w latechu
- [ ] zrobienie wszystkiego co konieczne przed złożeniem pracy

### 7. Template pack reacta

### 8. Odłożone

- [ ] Pack FastAPI: body z bajtami spoza UTF-8 albo zbyt zagnieżdżonym JSON-em daje 400 z detail Invalid request data zamiast There was an error parsing the body (KA-API-14)
- [ ] Pack FastAPI: odpowiedź 500 ma nagłówek CORS, więc użytkownik widzi błąd serwera, a nie brak połączenia (P-46 z inicjatywy nuxt_template_pack_base)
