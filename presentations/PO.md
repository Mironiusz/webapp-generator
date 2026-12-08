### Slajd 1: Tytuł (0:20)

#### Treść do powiedzenia

---

Generator szkieletów aplikacji webowych

Rafał Mironko, Informatyka, Inżynieria Oprogramowania

Opiekun: dr Szymon Kijas, IAiIS

## Cel i zastosowanie

### Slajd 2: Każdy nowy projekt zaczyna się od tej samej pracy (0:50)

#### Treść do powiedzenia

W tworzeniu aplikacji webowych jest jeden problem: prawie każdy nowy projekt zaczyna się dokładnie od tej samej pracy. Trzeba podjąć decyzje o {lista}.

Nieważne, czy programista jest początkujący, czy zaawansowany, ręcznie zajmie to i tak kilka godzin pracy i niesie ryzyko popełnienia błędów.

---

#### Szkielet projektu

- Struktura katalogów i routing
- Konfiguracja CORS (Cross-Origin Resource Sharing)
- Dockerfile i docker-compose, które od razu działają
- Konfiguracja środowiskowa

#### Prawie każda aplikacja

- Rejestracja i logowanie z JWT (JSON Web Token)
- Model użytkownika i migracje
- Healthchecki
- Testy

Ręcznie to wszystko zajęłoby kilka godzin i niosłoby ryzyko błędów.

### Slajd 3: Cel pracy i zastosowanie (1:20)

#### Treść do powiedzenia

Właśnie dlatego postanowiłem stworzyć generator szkieletów aplikacji webowych.

Celem mojej pracy było zaprojektowanie i implementacja narzędzia CLI, które z kreatora albo pliku konfiguracyjnego generuje konteneryzowany szkielet aplikacji webowej.

Ten szkielet ma zapewnić spójny, testowalny i rozszerzalny punkt startowy dla dalszego rozwoju projektu.

Co to właściwie znaczy? Użytkownik powinien musieć tylko przeklikać się przez kreator, podjąć kilka decyzji, i otrzymać gotowy, działający projekt, który moze rozwijać w dowolnym kierunku.

Będą mogli z tego skorzystać zaróno użytkownicy początkujący, jak i zaawansowani. Początkujący programista może po prostu zacząć od projektu zgodnego ze wszystkimi standardami, konwencjami i narzędziami deweloperskimi, nawet jeśli wcześniej danej technologii, danego frameworka nie używał. Zaawansowany programista natomiast będzie mógł po prostu przyspieszyć swoją zwykłą pracę o kilka godzin.
W przypadku, gdyby generator nie wspierał jakiejś technologii, programista może po prostu łatwo stworzyć swój własny pakiet szablonów.

---

#### Cel pracy

Narzędzie CLI (Command Line Interface), które z kreatora albo pliku konfiguracyjnego generuje konteneryzowany szkielet aplikacji webowej.
Zapewnia spójny, testowalny i rozszerzalny punkt startowy dla dalszego rozwoju projektu.

#### Zastosowanie

- Początkujący: zaczyna od projektu zgodnego ze standardami i konwencjami
- Doświadczony programista: oszczędza czas przy każdym nowym projekcie
- Niewspierana technologia: programista może łatwo stworzyć własny pakiet szablonów

## Przegląd rozwiązań

### Slajd 4: Istniejące rozwiązania i ich luki (2:00)

#### Treść do powiedzenia

---

| Rozwiązanie                             | Wybór frontendu i backendu | Komplet od razu: logowanie, testy, Docker | Weryfikacja projektu przed oddaniem |
| --------------------------------------- | -------------------------- | ----------------------------------------- | ----------------------------------- |
| Własny stary projekt                    | nie                        | zależy                                    | nie                                 |
| Duże modele językowe (LLM)              | tak                        | zależy                                    | niegwarantowana                     |
| Kreatory frameworków                    | nie                        | nie lub częściowo                         | nie                                 |
| full-stack-fastapi-template             | nie                        | tak                                       | nie                                 |
| Silniki szablonów                       | zależy                     | zależy                                    | trzeba zbudować samemu              |
| JHipster                                | tak                        | tak                                       | nie                                 |
| Generator szkieletów aplikacji webowych | tak                        | tak                                       | tak                                 |

## Rozwiązanie i główne wyniki

### Slajd 5: Działanie z perspektywy użytkownika (0:45)

#### Treść do powiedzenia

Użytkownik może użyć generatora na dwa sposoby: uruchomić kreator komendą {} lub wygenerować aplikację z pliku konfiguracyjnego komendą {}.

Generator, niezależnie od trybu, sprowadzi dane wejściowe użytkownika do formatu pliku konfiguracyjnego, z polami {}.

Następnie następuje generacja i weryfikacja projektu, który użytkownik może od razu uruchomić komendą {}.

---

#### Plik konfiguracyjny

`moja_aplikacja.yaml`

```yaml
version: 1
project:
  name: moja_aplikacja
  output_dir: C:\Projekty
frontend: frontend_nuxt
backend: backend_fastapi_sqlite
```

#### Generacja i weryfikacja

`webappgen` albo `webappgen moja_aplikacja.yaml --force`

#### Wygenerowany projekt

```text
moja_aplikacja/
|--/frontend
|--/backend
|--.env
|--.env.example
|--README.md
|--docker-compose.yml
|--.gitignore
```

#### Uruchomienie

uruchomienie samodzielnego projektu: `docker compose up -d --build`

### Slajd 6: Wygenerowana aplikacja, kontrakty i testy (1:15)

#### Treść do powiedzenia

Spójrzmy, jakie kontrakty spełni wygenerowana aplikacja i w jaki sposób będzie testowana.

Przede wszystkim aplikacja musi spełnić dwa kontrakty: kontrakt HTTP API oraz kontrakt danych.

Kontrakt HTTP API jest opisany przez listę endpointów, które musi wystawiać backend.
Z kolei kontrakt danych jest opisany przez listę tabel i kolumn, których potrzebuje backend, by móc spełnić kontrakt HTTP API.

Są też trzy grupy testów, które sprawdzają różne rzeczy:

- Jednostkowe: mają je frontend i backend, sprawdzają po prostu poprawność kodu
- Integracyjne: sprawdzają czy połączenia frontend-backend i backend-db spełniają kontrakty
- Happy path: test rejestracja -> logowanie -> pobranie danych użytkownika, sprawdza czy całość działa od początku do końca

---

#### Wygenerowana aplikacja

```mermaid
flowchart LR
  subgraph DC["Docker Compose"]
    FE["Frontend: Nuxt"]
    subgraph STACK[" "]
      BE["Backend"]
      DB["Baza danych"]
    end
  end
  FE -- "Kontrakt HTTP API" --> BE
  BE -- "Kontrakt danych" --> DB
```

#### Testy w projekcie

- Jednostkowe: frontend i backend
- Integracyjne: frontend-backend i backend-db
- Happy path: rejestracja -> logowanie -> pobranie danych użytkownika

### Slajd 7: Template packi (0:50)

#### Treść do powiedzenia

---

- Manifest: typ, framework, język, baza danych, porty i sekrety
- Template: pliki całościowe, kopiowane 1:1 do części projektu
- Contributions: fragmenty plików wspólnych, składane z kilku packów

```mermaid
flowchart LR
  subgraph FP["Pack frontendu"]
    FT["template"]
    FC["contributions"]
  end
  subgraph BP["Pack backend-db"]
    BT["template"]
    BC["contributions"]
  end
  subgraph PR["Wygenerowany projekt"]
    PF["/frontend"]
    PB["/backend"]
    DC["docker-compose.yml"]
    RM["README.md"]
  end
  FT --> PF
  BT --> PB
  FC --> DC
  BC --> DC
  FC --> RM
  BC --> RM
```

### Slajd 8: Najważniejsze decyzje projektowe (1:00)

#### Treść do powiedzenia

---

#### Decyzja 1: backend-db stack zamiast dowolnych par backendu i bazy

- Wybrałem: baza danych wynika z wybranego backend-db stacka
- Zysk: ORM (Object-Relational Mapping), migracje, modele i autentykacja zostają natywne dla frameworka backendu
- Koszt: każda nowa baza wymusza stworzenie szablonu nowego, natywnego backend-db stacka

#### Decyzja 2: kontrakty zamiast adapterów

- Wybrałem: frontend zależy tylko od kontraktu HTTP API, a backend-db stack spełnia kontrakt danych
- Zysk: każdy frontend działa z każdym backend-db stackiem spełniającym kontrakt, bez zbędnej warstwy adapterów w projekcie
- Koszt: kontrakt jest opisany co do statusu i kształtu odpowiedzi, pilnowany wspólnymi testami kontraktu

### Slajd 9: Nowa technologia to nowy template pack (0:40)

#### Treść do powiedzenia

---

|               | FastAPI + SQLite | Django + PostgreSQL |
| ------------- | ---------------- | ------------------- |
| Nuxt          | tak              | tak                 |
| nowy frontend | tak              | tak                 |

- Bez zmian w rdzeniu i w innych template packach
- Każda para: pack frontendu i pack backend-db to wspierana kombinacja

#### Decyzja 3: natywne template packi zamiast wspólnej abstrakcji

- Wybrałem: kod natywny dla technologii, np. Django ORM w Django i routing oparty na plikach w Nuxcie
- Zysk: nowa technologia nie wymaga modyfikowania starej
- Koszt: kontrolowane powtórzenia kodu i konfiguracji między template packami

### Slajd 10: Przepływ generacji (1:30)

#### Treść do powiedzenia

Normalizacja obejmuje:

- uzupełnienie domyślnych portów
- wylosowanie brakujących sekretów wymaganych przez template packi
- pominięcie z ostrzeżeniem zbędnych portów i zmiennych środowiskowych

Walidacja obejmuje sprawdzenie:

- czy porty nie mają konfliktów
- czy porty nie są zajęte przez inne procesy
- czy katalog docelowy istnieje i pozwala na zapis, a katalog projektu nie istnieje albo jest pusty

Plan określa:

- wybrane template packi
- pliki całościowe
- pliki składane z contributions
- dane projektu

---

```mermaid
flowchart LR
  TP["Template packi"]
  subgraph CORE["Core"]
    E1["Etap 1: Dane wejściowe"] --> E2["Etap 2: Normalizacja"]
    E2 --> E3["Etap 3: Walidacja"]
    E3 --> E4["Etap 4: Plan generacji"]
    E4 --> E5
    subgraph PIPE["Pipeline"]
      E5["Etap 5: Generowanie w stagingu"] --> E6["Etap 6: Weryfikacja"]
      E6 --> E7["Etap 7: Finalizacja"]
    end
  end
  TP --> E1
  TP --> E2
  TP --> E4
  E7 --> OUT["Katalog projektu"]
  CORE -.-> STATS["Statystyki"]
```

Błąd w etapach 1-4 przerywa generację, zanim powstanie jakikolwiek plik projektu

### Slajd 11: Generowanie w stagingu (0:40)

#### Treść do powiedzenia

---

#### Etap 5: Generowanie w stagingu

- Krok 1: sprzątanie pozostałości poprzedniego przebiegu i utworzenie pustego katalogu stagingu
- Krok 2: wyrenderowanie plików całościowych z template packów
- Krok 3: zapis plików .env z portami i sekretami ze znormalizowanej konfiguracji
- Krok 4: złożenie docker-compose.yml i README.md z contributions oraz zapis stałego .gitignore w roocie projektu

```mermaid
flowchart LR
  GEN["Etap 5: Generowanie w stagingu"] -- "wszystko przechodzi" --> W["Weryfikacja"]
  GEN -- "błąd albo przerwanie" --> CL["Cleanup całego przebiegu"]
  CL --> N["Katalog projektu bez zmian"]
```

### Slajd 12: Weryfikacja: co to znaczy, że projekt "działa" (0:40)

#### Treść do powiedzenia

---

```mermaid
flowchart LR
  subgraph VER["Etap 6: Weryfikacja"]
    B["Krok 5: Zbudowanie obrazów"] --> U["Krok 6: Uruchomienie"]
    U --> H["Krok 7: Inicjalizacja i healthcheck"]
    H --> C["Krok 8: Testy kontraktu HTTP API"]
    C --> T["Krok 9: Testy frontendu i backendu"]
    T --> HP["Krok 10: Test happy path"]
    HP --> D["Krok 11: Usunięcie zasobów Dockera"]
  end
  VER -- "wszystko przechodzi" --> F["Finalizacja"]
  VER -- "błąd albo przerwanie" --> CL["Cleanup całego przebiegu"]
  CL --> N["Katalog projektu bez zmian"]
```

- Projekt trafia do katalogu projektu dopiero po przejściu całej weryfikacji

Uznajemy projekt za działający dopiero, gdy przechodzi wymagane testy

### Slajd 13: Finalizacja (0:20)

#### Treść do powiedzenia

---

```mermaid
flowchart LR
  subgraph FIN["Etap 7: Finalizacja"]
    K["Krok 12: Kopia do katalogu tymczasowego"] --> R["Krok 13: Zmiana nazwy na katalog projektu"]
    R --> S["Krok 14: Usunięcie stagingu"]
  end
  K & R -- "błąd albo przerwanie" --> CL["Cleanup całego przebiegu"]
  CL --> N["Katalog projektu bez zmian"]
```

- Po błędzie albo przerwaniu cleanup usuwa staging, zasoby Dockera i kopię tymczasową
- Katalog projektu nigdy nie zawiera częściowego wyniku

### Slajd 14: Wyniki (1:30)

#### Treść do powiedzenia

---

Stan na 10.12.2026

#### Stan realizacji

- Utworzenie dokumentacji i architektury: 23/23
- Template pack FastAPI + SQLite: 23/23
- Template pack Nuxt: 14/14
- Template pack Django + PostgreSQL: 12/12
- Ukończenie generatora: 30/54, w toku: składanie plików z contributions, kroki weryfikacji i CLI
- Praca inżynierska: 0/3

#### Liczby

- 318 testów generatora
- 294 testów template packów
- 60 kryteriów akceptacyjnych

#### Jakość sprawdzana narzędziami

- `make check`: ruff, prettier, mypy i deptry
- `make full-check`: dodatkowo vulture, bandit, pip-audit i testy

## Zakończenie

### Slajd 15: Podsumowanie (0:45)

#### Treść do powiedzenia

---

- Po wygenerowaniu, projekt nie wymaga żadnych zmian i nadaje się do uruchomienia od razu
- Projekt zawsze jest natywny, zgodny z najlepszymi praktykami i niezależny od generatora
- Dodanie obsługi nowej technologii nie wymaga żadnej zmiany istniejącego kodu
- Projekt trafia do katalogu projektu tylko wtedy, gdy przejdzie przez weryfikację

### Slajd 16: Potwierdzenie wniosków i zastosowanie wyników (0:45)

#### Treść do powiedzenia

---

#### Do potwierdzenia po zakończeniu pracy

- Weryfikacja w stagingu dla wszystkich kombinacji
- Dodanie packa Django bez zmian w innych packów i w rdzeniu

#### Zastosowanie i dalszy rozwój

- Udostępnienie generatora jako open source, żeby autorem template packa mógł być każdy
- Dodanie wsparcia dla kolejnych technologii
- ASP.NET Core i Nginx jako perspektywa

### Slajd 17: Powtórka slajdu tytułowego

#### Treść do powiedzenia

---

Generator szkieletów aplikacji webowych

Rafał Mironko, Informatyka, Inżynieria Oprogramowania

Opiekun: dr Szymon Kijas, IAiIS

## Slajdy dodatkowe

### Slajd D1: Kontrakt HTTP API

#### Treść do powiedzenia

---

| Metoda | Ścieżka               | Co robi                                | Statusy            |
| ------ | --------------------- | -------------------------------------- | ------------------ |
| GET    | /health               | Backend odpowiada                      | 200                |
| GET    | /health/db            | Backend łączy się z bazą danych        | 200, 503           |
| GET    | /health/ready         | Baza odpowiada i ma wszystkie migracje | 200, 503           |
| POST   | /api/v1/auth/register | Utworzenie konta                       | 201, 400, 409      |
| POST   | /api/v1/auth/login    | Logowanie i token JWT                  | 200, 400, 401, 403 |
| GET    | /api/v1/auth/me       | Dane zalogowanego użytkownika          | 200, 401, 403      |

Wspólne: JSON, błąd jako `detail` o stałej wartości, 401 z nagłówkiem `WWW-Authenticate: Bearer`

### Slajd D2: Kontrakt danych

#### Treść do powiedzenia

---

| Model użytkownika musi pozwalać na               | Pole w obiekcie użytkownika z API  |
| ------------------------------------------------ | ---------------------------------- |
| Jednoznaczną identyfikację                       | `id`                               |
| Rejestrację i logowanie emailem                  | `email`                            |
| Weryfikację hasła zapisanego jako hash           | brak, hash nigdy nie jest zwracany |
| Oznaczenie konta jako aktywnego lub nieaktywnego | `is_active`                        |

Struktura tabel może się różnić między backendami, a migracje zapewnia backend

#### Frontend jako klient kontraktu

Routing, strony logowania, rejestracji, aplikacji i 404, klient HTTP, obsługa tokena JWT i błędu logowania

### Slajdy D3-D5: Pełne porównanie z istniejącymi rozwiązaniami

#### Treść do powiedzenia

---

| Rozwiązanie                                                               | Wybór frontendu i backendu | Komplet od razu: logowanie, testy, Docker | Weryfikacja projektu przed oddaniem                           | Aktualizacja z szablonu              | Główne ograniczenie                                                |
| ------------------------------------------------------------------------- | -------------------------- | ----------------------------------------- | ------------------------------------------------------------- | ------------------------------------ | ------------------------------------------------------------------ |
| Własny stary projekt (kopiuj i okrój)                                     | nie                        | zależy                                    | nie                                                           | nie                                  | ryzyko pomyłki, pozostałości w repo (np. sekrety), stara struktura |
| Duże modele językowe (LLM)                                                | tak                        | zależy od promptu                         | niegwarantowana                                               | nie                                  | wynik niedeterministyczny, wymaga przeglądu                        |
| Kreatory frameworków (create-vite, create-nuxt, django-admin, dotnet new) | nie                        | nie lub częściowo                         | nie                                                           | nie                                  | tylko jedna część aplikacji                                        |
| full-stack-fastapi-template                                               | nie                        | tak                                       | nie, tylko CI szablonu                                        | nie                                  | jeden stały stack                                                  |
| Silniki szablonów (cookiecutter, Copier, Yeoman)                          | zależy od szablonu         | zależy od szablonu                        | trzeba ją zbudować samemu w szablonie                         | Copier tak, cookiecutter przez cruft | jakość zależy od autora szablonu                                   |
| JHipster                                                                  | tak                        | tak                                       | nie, testy uruchamia użytkownik                               | tak                                  | backend domyślnie Spring Boot, inne przez blueprinty               |
| Generator szkieletów aplikacji webowych                                   | tak\*                      | tak                                       | tak, domyślnie: Docker Compose, testy i happy path w stagingu | nie, świadomie                       | mało stacków                                                       |

\* z założenia architektury, w zakresie pracy jeden frontend i dwa backend-db stacki

## Pytania do przygotowania

Poza slajdami, nie idą na ekran. Materiał: DP.md, slajdy 22 i 23 (pytanie 10 bez odpowiedzi).

- Ile trwa generacja, skoro weryfikacja buduje obrazy i uruchamia testy? (slajd 14)
- Co, jeśli proces generatora zostanie zabity w trakcie? (slajd 13, architektura 8.4)
- Czy praca zostanie skończona do końca stycznia? (DP.md, slajdy 19 i 20)
- Dlaczego Nuxt, FastAPI i Django?
- Dlaczego bez komentarzy linijkowych?
- Na jakiej licencji będzie udostępniony kod? (slajd 16)
