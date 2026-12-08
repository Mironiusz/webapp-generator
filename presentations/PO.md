### Slajd 1: Tytuł (0:15)

#### Opis dla HTML

Tytuł pracy duży, na środku slajdu, a pod nim mniejszym i spokojniejszym krojem autor z kierunkiem i specjalnością oraz opiekun z instytutem. Bez logo i daty. Ten sam układ wraca na slajdzie 12.

#### Treść do powiedzenia

---

Generator szkieletów aplikacji webowych

Rafał Mironko, Informatyka, Inżynieria Oprogramowania

Opiekun: dr Szymon Kijas, IAiIS

## Cel i zastosowanie

### Slajd 2: Każdy nowy projekt zaczyna się od tej samej pracy (1:00)

#### Opis dla HTML

Dwie karty obok siebie: po lewej "Szkielet projektu", po prawej "Prawie każda aplikacja", każda z prostą ikoną przy nagłówku i czterema punktami. Pod kartami wniosek jako wyróżniony pasek na całą szerokość, z kontrastem dwóch wartości: kilka godzin ręcznie i jedna komenda generatora. To puenta slajdu i przejście do celu pracy. Materiał: dokumentacja wstępna, opis problemu; DP.md, slajd 3.

#### Treść do powiedzenia

W tworzeniu aplikacji webowych jest jeden problem: każda aplikacja na samym początku wymaga stworzenia dokładnie tego samego. Trzeba podjąć decyzje o {lista}.

Nieważne, czy programista jest początkujący, czy zaawansowany, ręcznie zajmie to i tak kilka godzin pracy i niesie ryzyko popełnienia błędów. Gdyby tylko istniało narzędzie robiące to jedną komendą...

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

### Slajd 3: Cel pracy i zastosowanie (1:00)

#### Opis dla HTML

U góry cel pracy jako wyróżniony blok na całą szerokość. Pod nim trzy karty obok siebie, po jednej na każde zastosowanie, z nazwą roli jako nagłówkiem i prostą ikoną. Trzecia karta zapowiada template packi ze slajdu 9. Materiał: dokumentacja wstępna (cel projektu, efekt dla użytkownika), specyfikacja 3; DP.md, slajd 5.

#### Treść do powiedzenia

Celem mojej pracy jest zaprojektowanie i implementacja narzędzia CLI, które z kreatora albo pliku konfiguracyjnego generuje konteneryzowany szkielet aplikacji webowej.

Ten szkielet ma zapewnić spójny, testowalny i rozszerzalny punkt startowy dla dalszego rozwoju projektu.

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

### Slajd 4: Istniejące rozwiązania i ich luki (1:45)

#### Opis dla HTML

Tabela na całą szerokość. Wartości jako znaczniki z kolorem i tekstem naraz: "tak" na zielono, "nie" na czerwono, pozostałe neutralnie. Ostatni wiersz, czyli generator z tej pracy, wyróżniony tłem i pogrubieniem. Kolumna weryfikacji też wyróżniona, bo tylko generator ma w niej "tak", a to zapowiedź slajdu 8. Przypis z gwiazdką pod tabelą, drobnym krojem. Pełna tabela jest na slajdzie D2. Materiał: DP.md, slajd 4.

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

### Slajd 5: Od konfiguracji do działającego projektu (1:15)

#### Opis dla HTML

Po lewej karta z plikiem konfiguracyjnym, nazwa pliku na pasku karty, a pod kartą linijka o kreatorze. W środku strzałka z komendą generatora i podpisem "Generacja i weryfikacja". Po prawej drzewo projektu dla Nuxt + FastAPI + SQLite z linijką o plikach części, a pod spodem uruchomienie projektu. Bez listy kroków: kroki i weryfikacja to treść do powiedzenia, a szczegóły weryfikacji są na slajdzie 8. W tekście slajdu bez słowa YAML, tylko rozszerzenie pliku w kodzie. Komenda `generator moja_aplikacja.yaml` jest tylko na potrzeby prezentacji i nie jest jeszcze kontraktem CLI. Materiał: specyfikacja 4, 7.1, 12 i 14, architektura 6.3, 10.8, 14.3 i 14.5, KA-GEN-02, KA-OUT-02, KA-OUT-03.

#### Treść do powiedzenia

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

Kreator zapisuje odpowiedzi w takim pliku, więc kolejna generacja nie wymaga kreatora

#### Generacja i weryfikacja

`generator moja_aplikacja.yaml`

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

W każdej części: Dockerfile, makefile z `make test`, README.md, .env i .env.example

#### Uruchomienie

`docker compose up -d --build` i projekt działa bez generatora

### Slajd 6: Wygenerowana aplikacja i kontrakty (1:30)

#### Opis dla HTML

U góry na całą szerokość diagram: ramka Docker Compose, w niej blok frontendu i blok backend-db stacka połączone strzałką z podpisem "Kontrakt HTTP API", a w stacku backend i baza danych połączone strzałką z podpisem "Kontrakt danych". Oba warianty stacka jako dwie etykiety: FastAPI + SQLite i Django + PostgreSQL. Przy SQLite baza to plik obsługiwany przez backend, a przy PostgreSQL osobny kontener. Testy przypięte do tego, co sprawdzają: integracyjne frontend-backend przy strzałce kontraktu HTTP API, integracyjne backend-db przy strzałce kontraktu danych, jednostkowe jako znaczniki w blokach frontendu i backendu, a happy path jako linia wzdłuż całości. Pod diagramem dwie karty decyzji obok siebie, każda w trzech wierszach: zamiast, wybrałem, koszt, z wyróżnionym kosztem. Testy kontraktu HTTP API należą do generatora, a nie do projektu, więc nie ma ich na diagramie, tylko w koszcie decyzji 1 i na slajdzie 8. Szczegóły kontraktów na slajdzie D1. Materiał: architektura 2.5, 2.6 i 4.1-4.4, specyfikacja 9, 11, 12 i 13.

#### Treść do powiedzenia

---

#### Wygenerowana aplikacja

```mermaid
flowchart LR
  subgraph DC["Docker Compose"]
    FE["Frontend: Nuxt"]
    subgraph STACK["Backend-db stack: FastAPI + SQLite albo Django + PostgreSQL"]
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

#### Decyzja 1: kontrakty zamiast adapterów

- Zamiast: adapter między frontendem a każdym backendem
- Wybrałem: frontend zależy tylko od kontraktu HTTP API, a backend-db stack spełnia kontrakt danych
- Koszt: kontrakt opisany co do statusu i kształtu odpowiedzi i pilnowany wspólnymi testami kontraktu

#### Decyzja 2: backend-db stack

- Zamiast: dowolne łączenie backendu z bazą danych
- Wybrałem: baza danych wynika z wybranego backend-db stacka
- Koszt: każda nowa baza to nowy stack i dodatkowa praca implementacyjna, testowa i dokumentacyjna

### Slajd 7: Przepływ generacji (1:45)

#### Opis dla HTML

Diagram siedmiu etapów od lewej do prawej na całą szerokość. Etapy 1-4 w ramce Core, a etapy 5-7 w ramce Pipeline zagnieżdżonej w Core. Pod każdym blokiem etapu jego podpis z listy. Template packi jako blok pod diagramem ze strzałkami do etapów 1, 2 i 4, a katalog projektu jako blok na końcu, za etapem 7. Statystyki jako osobny blok połączony przerywaną linią z całym Core, bo powstają po każdym runie, także nieudanym. Między etapem 4 a 5 wyraźna pionowa granica z linijką o błędzie w etapach 1-4: po lewej nic nie jest jeszcze zapisane, po prawej projekt powstaje w stagingu. Weryfikacja wyróżniona kolorem akcentu jako zapowiedź slajdu 8. Cleanup pominięty, bo jest drugą ścieżką na slajdzie 8. Materiał: architektura 2.19, 2.22, 3.1, 6.4-6.7, 6.10 i 16, specyfikacja 8; DP.md, slajdy 10 i 13.

#### Treść do powiedzenia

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

#### Etapy

- Etap 1: kreator albo plik konfiguracyjny, sprawdzenie formatu i kompletności danych oraz istnienia i typu template packów
- Etap 2: domyślne porty i losowane sekrety, ta sama konfiguracja -> ta sama struktura projektu
- Etap 3: konflikty i zajęte porty, katalog docelowy i katalog projektu
- Etap 4: pliki całościowe i pliki składane z contributions
- Etap 5: projekt powstaje poza katalogiem docelowym
- Etap 6: Docker Compose, testy i happy path
- Etap 7: zweryfikowany projekt trafia do katalogu projektu
- Statystyki: czas generacji i podstawowe statystyki, także po błędzie

Błąd w etapach 1-4 przerywa generację, zanim powstanie jakikolwiek plik projektu

### Slajd 8: Weryfikacja: co znaczy, że projekt działa (1:00)

#### Opis dla HTML

Diagram na całą szerokość: ramka "Weryfikacja w stagingu" z siedmioma krokami od lewej do prawej. Ramka to rozwinięcie etapu 6 ze slajdu 7, w tym samym kolorze akcentu. Z ramki wychodzą dwie ścieżki: górna, w kolorze akcentu, z podpisem "wszystko przechodzi" do finalizacji, a dolna, stonowana, z podpisem "błąd albo przerwanie" do cleanupu całego runa i katalogu projektu bez zmian. Testy kontraktu HTTP API wyróżnione jako jedyny krok, który używa testów generatora, a nie projektu. Pod diagramem trzy punkty, a na dole definicja działania jako wyróżniony pasek na całą szerokość. Cleanup na początku runa i atomowa zmiana nazwy pominięte, bo to materiał na pytania (architektura 8.4 i 9.4). Materiał: architektura 2.20, 3.1, 7.2, 8.1, 8.2, 9.1 i 15, KA-IDEMP-02, KA-TEST-06.

#### Treść do powiedzenia

---

```mermaid
flowchart LR
  subgraph VER["Weryfikacja w stagingu"]
    B["Build obrazów"] --> U["Uruchomienie"]
    U --> H["Inicjalizacja i healthcheck"]
    H --> C["Testy kontraktu HTTP API"]
    C --> T["Testy frontendu i backendu"]
    T --> HP["Happy path"]
    HP --> D["Usunięcie zasobów Dockera"]
  end
  VER -- "wszystko przechodzi" --> F["Finalizacja: projekt w katalogu projektu"]
  VER -- "błąd albo przerwanie" --> CL["Cleanup całego runa"]
  CL --> N["Katalog projektu bez zmian"]
```

- Projekt trafia do katalogu projektu dopiero po przejściu całej weryfikacji
- Po błędzie albo przerwaniu cleanup usuwa staging, kontenery, sieci, wolumeny, obrazy i kopię tymczasową
- Katalog projektu nigdy nie zawiera częściowego wyniku

Projekt działa, gdy przechodzi wymagane testy, a nie gdy jego pliki powstały

### Slajd 9: Template packi i dodawanie technologii (1:15)

#### Opis dla HTML

Lewa część: trzy wiersze anatomii packa (manifest, template, contributions), a pod nimi diagram składania. Dwa packi jako karty z katalogami template i contributions, a po prawej stronie diagramu wygenerowany projekt. Strzałki z template prowadzą do katalogów części jako kopia 1:1, a strzałki z contributions obu packów zbiegają się w docker-compose.yml i README.md, żeby było widać, że jeden plik powstaje z kilku packów. Manifest bez strzałek, bo nie trafia do projektu, tylko czyta go generator. Pliki .env nie są na diagramie, bo nie powstają z contributions, tylko zapisuje je generator z konfiguracji. Prawa część: kafelek ze statystyką kombinacji jako duża liczba 2 -> 4 z podpisem o jednym nowym frontendzie, a pod nim dwa pozostałe punkty o nowej technologii. Na dole karta decyzji 3 na całą szerokość, w trzech wierszach jak decyzje 1 i 2 na slajdzie 6, z wyróżnionym kosztem. Pokazuje rozszerzalność (specyfikacja 14). Materiał: architektura 4.5, 4.6, 11.4, 11.5, 13.2-13.4, 13.7, 14.3 i 14.5; DP.md, slajdy 12 i 16.

#### Treść do powiedzenia

---

#### Template pack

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

#### Nowa technologia to nowy template pack

- Bez zmian w core i w innych template packach
- Każda para frontend i backend-db z rejestru to wspierana kombinacja
- 1 frontend i 2 backend-db stacki to 2 kombinacje, a jeden nowy frontend daje 2 kolejne

#### Decyzja 3: natywność template packów

- Zamiast: wspólna abstrakcja kodu dla wszystkich frameworków
- Wybrałem: kod natywny dla technologii, np. Django ORM w Django i routing oparty na plikach w Nuxcie, a wspólne są tylko wymagania
- Koszt: kontrolowane powtórzenia kodu i konfiguracji między template packami

### Slajd 10: Wyniki (1:30)

#### Opis dla HTML

Po lewej paski postępu, po jednym na każdy obszar z BACKLOG.md, z ułamkiem zadań przy pasku. Elementy w toku (składanie plików z contributions, kroki weryfikacji i CLI) wyróżnione kolorem akcentu przy pasku ukończenia generatora. Po prawej trzy kafelki z dużymi liczbami: testy generatora, testy template packa FastAPI i kryteria akceptacyjne. Pod kafelkami pasek z narzędziami jakości jako znaczniki, pogrupowane na `make check` i `make full-check`. Data stanu widoczna, ale dyskretna. Ułamki liczą zadania z backlogu, a nie pracę, więc bez łącznego procentu całości. Przed prezentacją odświeżyć: ułamki z BACKLOG.md, liczbę testów przez `pytest --collect-only` w generatorze i w template packu FastAPI oraz liczbę kryteriów z kryteriów akceptacyjnych. Przebieg generacji ze statystykami dodać tylko wtedy, gdy przed prezentacją będzie działać. Jakość to wymaganie niefunkcjonalne ze specyfikacji 14. Materiał: BACKLOG.md, docs/implementation_log.md, kryteria akceptacyjne 2 i 16; DP.md, slajd 10.

#### Treść do powiedzenia

---

Stan na 04.12.2026

#### Stan realizacji

- Template pack FastAPI + SQLite: 23/23
- Core i szkielet pipeline'u: 19/19
- Ukończenie generatora: 11/35, w toku: składanie plików z contributions, kroki weryfikacji i CLI
- Template pack Nuxt: 0/14
- Template pack Django + PostgreSQL: 0/12
- Praca inżynierska: 0/3

#### Liczby

- 318 testów generatora
- 114 testów template packa FastAPI
- 60 kryteriów akceptacyjnych

#### Jakość sprawdzana narzędziami

- `make check`: ruff, prettier, mypy i deptry
- `make full-check`: dodatkowo vulture, bandit, pip-audit i testy

## Zakończenie

### Slajd 11: Wnioski i zastosowanie wyników (1:30)

#### Opis dla HTML

U góry trzy karty tez obok siebie, w kolejności kolumn tabeli ze slajdu 4: wybór frontendu i backendu, komplet od razu, weryfikacja. Każda karta z małym odnośnikiem do slajdów, na których teza była pokazana: 6 i 9, 5 i 9 oraz 8. Karta weryfikacji wyróżniona kolorem akcentu, bo tylko generator ma w tej kolumnie "tak". Pod kartami dwie kolumny: po lewej "Potwierdzone implementacją" z zielonymi znacznikami, po prawej "Do potwierdzenia po zakończeniu pracy" ze stonowanymi znacznikami. Na dole pasek "Zastosowanie i dalszy rozwój" na całą szerokość. Open source tylko jako plan, dopóki przed prezentacją nie będzie wybranej licencji, potwierdzenia u opiekuna, że kod z pracy można opublikować, i planu dopisanego do dokumentacji wstępnej. Punkt o cleanupie mówi tylko o stagingu i kopii tymczasowej, bo usuwanie zasobów Dockera nie jest jeszcze zaimplementowane. Materiał: docs/implementation_log.md (wpis z 17.10.2026 i commit 53a5cdf), BACKLOG.md, zmiany zakresu 4.2 i 5.2, dokumentacja wstępna (potencjalne rozszerzenia); DP.md, slajd 20.

#### Treść do powiedzenia

---

#### Wnioski

- Kontrakty i template packi: nowa technologia to nowy pack, a każda para packów to wspierana kombinacja
- Natywny i kompletny projekt, który działa bez generatora
- Weryfikacja przed oddaniem: projekt trafia do katalogu projektu tylko wtedy, gdy działa

#### Potwierdzone implementacją

- Template pack FastAPI działa samodzielnie, a wartości z konfiguracji trafiają do projektu tylko przez pliki .env
- Kontrakt HTTP API doprecyzowany w praktyce, po implementacji packa FastAPI
- Konfiguracja jest sprawdzana, zanim powstanie jakikolwiek plik projektu
- Cleanup stagingu i kopii tymczasowej po błędzie, przerwaniu i na starcie runa

#### Do potwierdzenia po zakończeniu pracy

- Weryfikacja w stagingu dla obu kombinacji
- Pack Django bez zmian w packu Nuxta i w core

#### Zastosowanie i dalszy rozwój

- Udostępnienie generatora jako open source, żeby autorem template packa mógł być każdy
- Program minimum do końca stycznia 2027, a React, ASP.NET Core i Nginx jako perspektywa

### Slajd 12: Powtórka slajdu tytułowego

#### Opis dla HTML

Ten sam układ i ta sama treść co na slajdzie 1, bez żadnych dodatków. Slajd zostaje na ekranie w czasie pytań.

#### Treść do powiedzenia

---

Generator szkieletów aplikacji webowych

Rafał Mironko, Informatyka, Inżynieria Oprogramowania

Opiekun: dr Szymon Kijas, IAiIS

## Slajdy dodatkowe

### Slajd D1: Kontrakt API i kontrakt danych

#### Opis dla HTML

Po lewej, na około trzech piątych szerokości, tabela endpointów ze ścieżkami pisanymi czcionką o stałej szerokości i statusami jako małe znaczniki w kolorze zależnym od klasy: 2xx zielone, 4xx neutralne, 503 czerwone. Pod tabelą drobniejszym krojem linijka o wspólnych zasadach. Po prawej tabela kontraktu danych. Celowo nie pokazuje pól tabel w bazie, bo specyfikacja 11 nie narzuca ich struktury, a pack FastAPI i pack Django mają różne modele. Na dole pasek na całą szerokość z wymaganiami wobec frontendu jako klienta kontraktu. Testów nie ma, bo są na slajdzie 6. Szczegóły statusów i wartości detail w specyfikacji 10. Materiał: specyfikacja 9.1, 9.3, 10 i 11, architektura 2.5 i 2.6.

#### Treść do powiedzenia

---

#### Kontrakt HTTP API

| Metoda | Ścieżka               | Co robi                                | Statusy            |
| ------ | --------------------- | -------------------------------------- | ------------------ |
| GET    | /health               | Backend odpowiada                      | 200                |
| GET    | /health/db            | Backend łączy się z bazą danych        | 200, 503           |
| GET    | /health/ready         | Baza odpowiada i ma wszystkie migracje | 200, 503           |
| POST   | /api/v1/auth/register | Utworzenie konta                       | 201, 400, 409      |
| POST   | /api/v1/auth/login    | Logowanie i token JWT                  | 200, 400, 401, 403 |
| GET    | /api/v1/auth/me       | Dane zalogowanego użytkownika          | 200, 401, 403      |

Wspólne: JSON, błąd jako `detail` o stałej wartości, 401 z nagłówkiem `WWW-Authenticate: Bearer`

#### Kontrakt danych

| Model użytkownika musi pozwalać na               | Pole w obiekcie użytkownika z API  |
| ------------------------------------------------ | ---------------------------------- |
| Jednoznaczną identyfikację                       | `id`                               |
| Rejestrację i logowanie emailem                  | `email`                            |
| Weryfikację hasła zapisanego jako hash           | brak, hash nigdy nie jest zwracany |
| Oznaczenie konta jako aktywnego lub nieaktywnego | `is_active`                        |

Struktura tabel może się różnić między backendami, a migracje zapewnia backend

#### Frontend jako klient kontraktu

Routing, strony logowania, rejestracji, aplikacji i 404, klient HTTP, obsługa tokena JWT i błędu logowania

### Slajd D2: Pełne porównanie z istniejącymi rozwiązaniami

#### Opis dla HTML

Pełna tabela na całą szerokość, mniejszym krojem. Te same kolory znaczników co na slajdzie 4: komórki zaczynające się od tak na zielono, od nie na czerwono, pozostałe neutralnie. Wiersz generatora i kolumna weryfikacji wyróżnione tak samo jak na slajdzie 4, żeby było widać, że to rozwinięcie tamtej tabeli. Nowe kolumny, czyli aktualizacja z szablonu i główne ograniczenie, jako zwykły tekst bez kolorów. Przypis z gwiazdką pod tabelą, drobnym krojem. Materiał: DP.md, slajd 4; aktualizacja z szablonu wynika z niezależności projektu od generatora (specyfikacja 14, architektura 4.7).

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

- Ile trwa generacja, skoro weryfikacja buduje obrazy i uruchamia testy? (slajd 10)
- Co, jeśli proces generatora zostanie zabity w trakcie? (slajd 8, architektura 8.4)
- Czy praca zostanie skończona do końca stycznia? (DP.md, slajdy 19 i 20)
- Dlaczego Nuxt, FastAPI i Django?
- Dlaczego bez komentarzy linijkowych?
- Na jakiej licencji będzie udostępniony kod? (slajd 11)
