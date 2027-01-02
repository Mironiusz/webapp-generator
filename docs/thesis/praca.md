# Generator szkieletów aplikacji webowych

## Streszczenie

## Abstract

## Spis treści

- Rozdział 1. Wstęp
  - 1.1 Motywacja
  - 1.2 Cel i zakres pracy
  - 1.3 Układ pracy
  - 1.4 Wkład własny i wykorzystanie narzędzi generatywnej sztucznej inteligencji
- Rozdział 2. Przegląd istniejących rozwiązań
  - 2.1 Kreatory frameworków
  - 2.2 Silniki szablonów
  - 2.3 Generatory i szablony aplikacji fullstack
  - 2.4 Asystenci programowania oparci na modelach językowych
  - 2.5 Porównanie i wnioski
- Rozdział 3. Wymagania
  - 3.1 Użytkownicy i tryby pracy
  - 3.2 Wymagania wobec generatora
  - 3.3 Wymagania wobec wygenerowanego projektu
  - 3.4 Kontrakt HTTP API
  - 3.5 Kontrakt danych
  - 3.6 Wymagania niefunkcjonalne
- Rozdział 4. Architektura generatora
  - 4.1 Pojęcia
  - 4.2 Zasady architektoniczne
  - 4.3 Przepływ generacji
  - 4.4 Core i podział odpowiedzialności
  - 4.5 Template packi i rejestr
  - 4.6 Plan generacji i pipeline
  - 4.7 Renderowanie
  - 4.8 Weryfikacja
  - 4.9 Finalizacja i cleanup
  - 4.10 Odrzucone rozwiązania
- Rozdział 5. Implementacja generatora
  - 5.1 Technologie i organizacja kodu
  - 5.2 Wybrane rozwiązania w kodzie
- Rozdział 6. Template packi
  - 6.1 FastAPI i SQLite
  - 6.2 Nuxt
  - 6.3 Django i PostgreSQL
- Rozdział 7. Weryfikacja i wyniki
  - 7.1 Metoda weryfikacji
  - 7.2 Testy automatyczne
  - 7.3 Spełnienie kryteriów akceptacyjnych
  - 7.4 Rozszerzalność na przykładzie Django
  - 7.5 Powtarzalność i czas generacji
- Rozdział 8. Podsumowanie
  - 8.1 Ocena realizacji celu
  - 8.2 Ograniczenia rozwiązania
  - 8.3 Kierunki dalszego rozwoju
- Bibliografia
- Wykaz symboli i skrótów
- Spis rysunków
- Spis tabel
- Spis załączników
- Załącznik A. Deklaracja wykorzystania narzędzi generatywnej sztucznej inteligencji
- Załącznik B. Kontrakt HTTP API
- Załącznik C. Kryteria akceptacyjne i wyniki ich weryfikacji
- Załącznik D. Instrukcja użytkownika generatora
- Załącznik E. Instrukcja dodania template packa

## 1. Wstęp

### 1.1 Motywacja

Wielu programistów doskonale potrafi rozszerzać i edytować aplikację webową. Stworzenie nowej natomiast wiąże się z wieloma problemami: uruchomienie Vite, podstawowy routing, wybór i instalacja pakietów oraz narzędzi, połączenie frontendu z backendem bez problemów z CORS, napisanie Dockerfile, który od razu zadziała, oraz ułożenie projektu zgodnie z dobrymi praktykami i konwencjami danej technologii. Ponadto znaczna część współczesnych aplikacji webowych ma rejestrację i logowanie tokenem JWT, migracje bazy danych, testy i healthchecki.

Na stworzenie samego szkieletu programista zaawansowany poświęci kilka lub kilkanaście godzin, a początkującemu trudno będzie zrobić to poprawnie. Z doświadczenia wiem, że najczęściej w takim wypadku programista kopiuje i okraja swój stary projekt lub używa generatywnej sztucznej inteligencji. Te podejścia mają jednak wady (pomyłki, resztki starego kodu i stara struktura, a przy AI brak deterministyczności) i nie dają gwarancji dobrego startu projektu.

Z tego powodu postanowiłem stworzyć narzędzie, które pozwoli w ciągu kilku minut wygenerować działający i przetestowany projekt, stworzony zgodnie z najlepszymi praktykami i gotowy do dalszego rozszerzania.

### 1.2 Cel i zakres pracy

Celem niniejszej pracy jest zaprojektowanie i implementacja narzędzia CLI generującego konteneryzowane szkielety aplikacji webowych na podstawie kreatora lub pliku konfiguracyjnego. Generator ma ograniczyć ilość powtarzalnej pracy potrzebnej do uruchomienia nowej aplikacji oraz zapewnić spójny, testowalny i rozszerzalny punkt startowy dla dalszego rozwoju projektu.

Użytkownik wybiera nazwę projektu, katalog docelowy, technologię frontendu i backendu oraz opcjonalnie własne zmienne środowiskowe i porty. Dostępne są dwa tryby: pliku konfiguracyjnego `.yaml` oraz kreatora CLI. Następnie w stagingu projekt jest generowany i przechodzi wymagane testy jednostkowe, integracyjne i kontraktowe. Dopiero wtedy trafia do katalogu projektu użytkownika.

Za sukces uznaję wygenerowanie projektu, który przechodzi zestaw testów automatycznych dla wybranej konfiguracji, a użytkownik może go uruchomić i łatwo rozszerzać. Szczegółowo określają to kryteria akceptacyjne z rozdziału 7 i załącznika C. Rozszerzalny musi być też sam generator - dodanie wsparcia dla nowych technologii nie może wymagać zmiany istniejącego kodu innych template packów, czyli pakietów szablonów dla danej technologii, ani istotnych zmian w głównej logice generatora.

W aktualnej wersji wspierane są trzy technologie: Nuxt jako frontend oraz FastAPI + SQLite i Django + PostgreSQL jako backend. Daje to łącznie dwie możliwe kombinacje.

Poza zakresem pracy są głównie elementy infrastruktury produkcyjnej: Kubernetes, TLS, Nginx, load balancing, CI/CD, automatyczny deployment na serwer, podział na środowisko dev i prod oraz monitoring logów. Praca nie obejmuje też dodatkowych funkcji aplikacji: SSO, MFA, resetu hasła, potwierdzania adresu email, wysyłki wiadomości email i zarządzania tożsamością użytkownika.

### 1.3 Układ pracy

### 1.4 Wkład własny i wykorzystanie narzędzi generatywnej sztucznej inteligencji

Większość kodu generatora i dokumentacji oraz template pack FastAPI (bez testów) napisałem sam. Generatywna sztuczna inteligencja (zawsze Claude Opus 5, 5.5 i 5.6 xhigh) napisała niektóre docstringi funkcji, około 3/4 testów generatora, wszystkie testy template packów oraz template packi Nuxt i Django. Korzystałem z niej też przy nawigowaniu po repozytorium i dokumentacji oraz przy redakcji dokumentów.

Testy powstawały głównie na podstawie specyfikacji, kryteriów akceptacyjnych i architektury. Opus musiał w docstringu testu uzasadnić, że test jedynie sprawdza to, co już wcześniej napisałem w dokumentacji, lub sprawdza realny przypadek brzegowy. Dzięki temu mogłem zmierzyć, czy testy nie utrwalają wad w kodzie, sprawdzają wszystkie wymagania dokumentacji oraz czy nie są tylko mało wnoszącym uzupełnieniem pokrycia testami.

Template packi powstawały w agentowym workflow, który wymusza określony sposób planowania implementacji w ramach danej inicjatywy. Każdy kolejny krok musi zostać oceniony i zaakceptowany przez człowieka. Więcej o workflow piszę w załączniku A.

Niedeterministyczność, którą w motywacji wymieniłem jako wadę generatywnej sztucznej inteligencji, nie dotyczy użytkownika generatora, ponieważ generator podczas działania nie korzysta z żadnego modelu językowego. Template pack powstaje i jest oceniany przez swojego autora raz, a potem ta sama konfiguracja zawsze tworzy projekt o takiej samej strukturze.

## 2. Przegląd istniejących rozwiązań

### 2.1 Kreatory frameworków

Najbardziej podstawowymi narzędziami do stawiania nowego projektu są kreatory frameworków, takie jak create-vite, create-nuxt czy django-admin startproject. Wszystkie one dają oficjalny, aktualny i natywny punkt startowy jednej technologii. Nie dają za to połączenia dwóch niezależnych technologii ani sprawdzenia, czy utworzony wynik działa. Są najprostszym sposobem na wejście w nową dla programisty technologię lub szybkie postawienie demo projektu, ale połączenie z drugą częścią aplikacji, logowanie JWT, testy i Dockerfile trzeba dopisać samemu.

#### create-vite

To oficjalny kreator projektów Vite. Ma szablony vanilla, vue, react, preact, lit, svelte, solid i qwik, każdy w wersji TypeScript i JavaScript. Dokumentacja sama opisuje go jako narzędzie do szybkiego startu z podstawowego szablonu [@vite-guide]. Generowany projekt jest niewielkim demo technologicznym z podstawowymi zależnościami [@vite-repo]. Zwykle przy tworzeniu swojego projektu trzeba i tak całe to demo usunąć i zacząć pisanie większości modułów od nowa.

#### create-nuxt

To oficjalny kreator projektów Nuxt. Pozwala wybrać szablon, moduły i menedżer pakietów oraz instaluje zależności [@nuxt-init]. Domyślny szablon jest pobierany z repozytorium nuxt/starter i ma tylko jeden komponent `app.vue`, bez stron, testów i Dockerfile [@nuxt-starter]. Wersję Nuxta można potem podnieść komendą `nuxt upgrade` [@nuxt-upgrade].

#### django-admin startproject

To oficjalny kreator projektu Django z włączonymi admin, auth i sessions. Tworzy `manage.py` i pakiet projektu z `settings.py`, `urls.py`, `asgi.py` i `wsgi.py`. W `settings.py` domyślnie ustawione są SQLite i tryb debugowania. Nie ma REST API, JWT ani Dockera [@django-repo].

### 2.2 Silniki szablonów

Szablon ma dwie części: statyczną, która trafia do kodu bez zmian, oraz dynamiczną z metakodem, którą silnik wylicza na podstawie danych wejściowych [@syriani2018]. W Cookiecutterze i Copierze występują pliki ze znacznikami Jinja, których nie da się uruchomić przed wyrenderowaniem.

Wszystkie silniki szablonów zapewniają mechanizm generacji - można wybrać dowolną technologię i parametry, by wygenerować projekt. Żaden z nich nie daje jednak gotowej treści, więc trzeba jej szukać w innych repozytoriach lub paczkach. To, czy frontend i backend ze sobą współpracują, zależy od autora szablonu. Żaden z nich nie sprawdza też sam, czy projekt działa - testy musi dopisać autor szablonu.

#### Cookiecutter

Jest napisany w Pythonie, a w szablonach używa znaczników Jinja. Znaczniki są podmieniane na odpowiedzi użytkownika, a pytania i wartości domyślne są zapisane w pliku JSON. Szablony (całe repozytoria z częścią statyczną i dynamiczną) można wziąć z repozytorium Git lub Mercurial, katalogu albo pliku ZIP [@cookiecutter-overview]. Własny kod można podpiąć w trzech hookach: przed pytaniami, przed generacją i po generacji [@cookiecutter-hooks].

#### Copier

Tak samo jak Cookiecutter, jest napisany w Pythonie i korzysta z Jinja. Opis szablonu znajduje się w pliku YAML. Szablony mogą znajdować się w katalogu lub repozytorium Git. Umożliwia aktualizację projektu, a zmiany, których nie da się nałożyć, oznacza jako konflikty, podobnie jak Git [@copier-updating]. Własne polecenia można uruchomić jako zadania po generacji lub aktualizacji oraz jako migracje przed aktualizacją i po niej [@copier-config].

#### Yeoman

Jest oparty na Node.js. Szablon, nazywany tu generatorem, jest programem w JavaScripcie i paczką npm. Własne polecenia trzeba dopisać w jego kodzie [@yeoman-learning; @copier-comparison].

### 2.3 Generatory i szablony aplikacji fullstack

#### full-stack-fastapi-template

To oficjalny szablon projektu FastAPI. Ma stały stack: PostgreSQL, React z TypeScriptem i Vite, Tailwind, Docker Compose, Traefik. Od razu ma JWT, hashowanie haseł, odzyskiwanie hasła, Pytest, Playwright, CI/CD w GitHub Actions [@fastapi-template]. Nie umożliwia wybrania frontendu, backendu ani bazy, ponieważ dostępny jest tylko jeden stack. To właśnie to repozytorium było dla mnie największą inspiracją - mój generator powinien generować takiej klasy projekty, tylko z wyborem frontendu oraz backendu z bazą danych.

#### JHipster

To generator oparty na Yeomanie [@jhipster-install]. Domyślnie tworzy backend w Spring Boot, a frontend w Angularze, Reakcie lub Vue. Inne backendy są dostępne przez oficjalne blueprinty: Kotlin, .NET Core, Node.js, Quarkus [@jhipster-blueprints]. Nie obsługuje Django, FastAPI ani Nuxta. Podczas generacji pyta o typ aplikacji, uwierzytelnianie, bazę danych, cache i narzędzie budowania [@jhipster-create]. Generuje konfigurację Docker Compose [@jhipster-docker]. Instaluje wszystkie zależności na maszynie użytkownika i dodaje projekt do Gita [@jhipster-create]. Generuje testy, ale ich nie uruchamia [@jhipster-tests]. Pozwala na aktualizację projektu - generuje projekt od nowa na innym branchu i scala go z głównym [@jhipster-upgrade]. Pozwala na dużo większe dostosowanie projektu niż mój generator, ale własną technologię trzeba dodać jako blueprint, czyli program w JavaScripcie, który nadpisuje części JHipstera [@jhipster-own-blueprint].

W badaniu opublikowanym w 2019 roku autorzy sprawdzili wszystkie 26 256 konfiguracji JHipstera 3.6.1 z 2016 roku. 9376 z nich, czyli 35,7%, nie dało się skompilować, zbudować albo uruchomić [@halin2019]. Pokazuje to, że przy wielu kombinacjach opcji nie wystarczy przetestować samego generatora, dlatego mój testuje każdy wygenerowany projekt.

### 2.4 Asystenci programowania oparci na modelach językowych

To jeden z najczęstszych dziś sposobów na wygenerowanie nowego projektu. Claude Code lub Codex mogą czytać repozytorium, edytować pliki i uruchamiać komendy [@claude-overview; @codex-cli]. Z ankiety Stack Overflow przeprowadzonej w 2026 roku wynika, że 83% z 17 464 badanych używa w pracy narzędzi AI [@so2026].

Problemem generatywnej sztucznej inteligencji jest brak powtarzalności i deterministyczności. W jednym z badań ChatGPT dostał 829 zadań i każde rozwiązywał niezależnie pięć razy. W 75,76% zadań z CodeContests, 51,00% z APPS i 47,56% z HumanEval nie było ani jednego testu, w którym wszystkie pięć programów dało taki sam wynik [@ouyang2025].

Generatywna sztuczna inteligencja nie gwarantuje też poprawności i bezpieczeństwa projektów. W Vibe Code Bench, gdzie modele piszą aplikacje webowe od zera, najlepszy model zaliczył 85,22% scenariuszy działania aplikacji (stan na 22.12.2026) [@vals2026]. W innym badaniu osoby z asystentem AI pisały mniej bezpieczny kod niż osoby bez niego, a częściej uważały go za bezpieczny [@perry2023].

GitHub oraz dokumentacja Claude Code zalecają sprawdzenie zmian od agenta, zanim się je zaakceptuje [@copilot-card; @claude-security]. Według ankiety Stack Overflow 76,5% badanych uruchamia kod od AI lokalnie, zanim go użyje, a 9,6% używa go bez sprawdzenia [@so2026].

### 2.5 Porównanie i wnioski

#### Porównanie

Kryteria porównania zawiera [@tbl:kryteria].

| Kryterium                     | Uzasadnienie kryterium                                                      |
| ----------------------------- | --------------------------------------------------------------------------- |
| Wybór frontendu i backendu    | aplikacja webowa musi mieć frontend i backend                               |
| Logowanie, testy i Docker     | elementy, które ma dziś znaczna część aplikacji, konteneryzacja to standard |
| Projekt działa bez zmian      | obie części projektu mają się uruchomić od razu, bez poprawek użytkownika   |
| Testy projektu przed oddaniem | projekt trafia do użytkownika dopiero, gdy przejdzie testy                  |
| Powtarzalny wynik             | brak powtarzalności to główna wada AI                                       |
| Aktualizacja projektu         | nie wynika z celu pracy, ale bez niej porównanie byłoby ustawione pode mnie |

: Kryteria porównania {#tbl:kryteria}

Porównanie rozwiązań zawiera [@tbl:porownanie].

| Rozwiązanie                            | Wybór frontendu i backendu | Logowanie, testy i Docker | Projekt działa bez zmian | Testy projektu przed oddaniem | Powtarzalny wynik | Aktualizacja projektu |
| -------------------------------------- | -------------------------- | ------------------------- | ------------------------ | ----------------------------- | ----------------- | --------------------- |
| create-vite, create-nuxt, django-admin | nie                        | nie                       | nie                      | nie                           | tak               | nie                   |
| Cookiecutter, Copier, Yeoman           | tak                        | zależy od szablonu        | zależy od szablonu       | nie                           | tak               | tylko Copier          |
| Full Stack FastAPI Template            | nie                        | tak                       | tak                      | nie                           | tak               | nie                   |
| JHipster                               | tak                        | tak                       | tak                      | nie                           | tak               | tak                   |
| Asystenci AI                           | tak                        | zależy od promptu         | bez gwarancji            | bez gwarancji                 | nie               | nie dotyczy           |
| Mój generator                          | tak                        | tak                       | tak                      | tak                           | tak               | nie                   |

: Porównanie istniejących rozwiązań {#tbl:porownanie}

#### Wnioski

Najbliżej mojego rozwiązania jest JHipster. Zapewnia wszystko z wyjątkiem sprawdzenia wygenerowanego projektu przed oddaniem. Badanie pokazuje, czemu to poważna wada: 35,7% wszystkich konfiguracji JHipstera 3.6.1 nie dało się skompilować, zbudować albo uruchomić [@halin2019]. W przypadku silników szablonów bardzo wiele zależy od samego szablonu, a silnik w żaden sposób go nie weryfikuje. Full Stack FastAPI Template oferuje kompletny projekt, ale niestety tylko jeden, bez możliwości wyboru. Asystenci AI dają największą swobodę, ale nie gwarantują powtarzalnego i poprawnego wyniku.

Mój generator przegrywa liczbą wspieranych technologii. To świeży projekt, a do Cookiecuttera, Copiera i JHipstera powstało już więcej szablonów i blueprintów. Nie umożliwia też aktualizacji istniejącego projektu, co potrafią Copier i JHipster, i nie daje takiej swobody jak agent AI. Full Stack FastAPI Template ma z kolei więcej funkcjonalności: odzyskiwanie hasła, Traefik i CI/CD.

#### Wykorzystana luka

Żadne z opisanych rozwiązań nie łączy domyślnie wyboru frontendu i backendu, kompletu funkcjonalności projektu (logowanie, testy, Docker) oraz uruchomienia testów na wygenerowanym projekcie, zanim dostanie go użytkownik. Właśnie tę lukę wykorzystuje mój generator.

## 3. Wymagania

### 3.1 Użytkownicy i tryby pracy

#### Użytkownicy

W tym rozdziale będę się posługiwać dwoma określeniami na użytkowników.

1. Użytkownik generatora: programista, który chce wygenerować szkielet aplikacji webowej.
2. Autor rozszerzenia: programista dodający obsługę nowej technologii.

#### Tryby pracy

Generator jest wyposażony w dwa tryby: kreatora oraz pliku konfiguracyjnego. Kreator jest przystępny, ale po kilku generacjach podobnego projektu (na przykład przy testowaniu) staje się powtarzalny i irytujący dla użytkownika. Plik konfiguracyjny rozwiązuje ten problem.

Porównanie trybów pracy zawiera [@tbl:tryby].

| Cecha                     | Kreator                                             | Plik konfiguracyjny               |
| ------------------------- | --------------------------------------------------- | --------------------------------- |
| Uruchomienie              | `webappgen`                                         | `webappgen <plik>`                |
| Interakcja                | pytania po kolei                                    | żadna                             |
| Sprawdzanie danych        | po każdym pytaniu, od razu można poprawić           | cały plik, błąd mówi, co jest źle |
| Niepusty katalog projektu | pytanie o potwierdzenie, a z `--force` brak pytania | błąd, chyba że podano `--force`   |
| Zajęty port               | pyta ponownie                                       | błąd                              |

: Porównanie trybów pracy {#tbl:tryby}

Kreator pyta kolejno o nazwę projektu, katalog docelowy, frontend, backend-db stack, porty i sekrety. Zapisuje odpowiedzi jako plik konfiguracyjny i podaje jego ścieżkę, żeby można było łatwo powtórzyć generację bez kreatora. Oba tryby dają taką samą konfigurację.

### 3.2 Wymagania wobec generatora

#### Dane wejściowe generatora

Użytkownik podaje dane wejściowe w kreatorze lub pliku konfiguracyjnym:

- `version` - wersja formatu (tylko w pliku konfiguracyjnym)
- `project.name` - nazwa projektu
- `project.output_dir` - katalog docelowy
- `frontend` - nazwa katalogu template packa frontendu
- `backend` - nazwa katalogu template packa backend-db stacka
- `ports.frontend` - port używany przez frontend
- `ports.backend` - port używany przez backend
- `ports.database` - port używany przez bazę danych (gdy działa ona jako osobna usługa)
- `envs` - zmienne środowiskowe, osobno dla każdej części projektu

Projekt powstaje w katalogu projektu o nazwie `project.name` wewnątrz katalogu docelowego. Katalog docelowy musi istnieć, ale nie musi być pusty. Katalog projektu nie może istnieć albo musi być pusty, chyba że użytkownik potwierdzi jego użycie w kreatorze albo uruchomi generator z flagą `--force`.

Nazwa projektu składa się z małych liter, cyfr oraz znaków `_` i `-`, zaczyna się literą, kończy literą albo cyfrą i ma najwyżej 127 znaków. Katalog docelowy jest podawany jako ścieżka bezwzględna. Port jest liczbą całkowitą od 1 do 65535.

Sekrety, np. klucz podpisu tokenów JWT, to zmienne środowiskowe bez wartości domyślnych. Jeśli nie zostały podane, generator losuje je osobno dla każdego projektu. Nazwa zmiennej środowiskowej ma co najmniej 3 znaki, składa się z wielkich liter, cyfr i znaku `_` i nie zaczyna się cyfrą. Wartość ma co najmniej 32 znaki i składa się z liter, cyfr oraz znaków `.`, `_` i `-`.

#### Wspierane technologie i kombinacje

Generator musi wspierać następujące kombinacje:

- Nuxt + FastAPI + SQLite
- Nuxt + Django + PostgreSQL

Generator w tej wersji nie musi obsługiwać kombinacji spoza tej listy, ale musi być rozszerzalny o nowe frameworki frontendowe i backendowe.

#### Wymagania funkcjonalne generatora

- Generator musi umożliwiać utworzenie projektu na podstawie kreatora.
- Generator musi umożliwiać utworzenie projektu na podstawie pliku konfiguracyjnego.
- Generator musi walidować konfigurację przed rozpoczęciem generacji.
- Generator musi uruchomić wygenerowany projekt i jego testy, a do katalogu projektu przenieść go dopiero, gdy testy przejdą.
- Generator musi utworzyć projekt w katalogu docelowym.
- Generator nie może pozostawić częściowo wygenerowanego projektu w katalogu projektu.
- Generator musi raportować czas generacji i podstawowe statystyki.

Generator nie może rozpocząć generacji, jeśli:

- wskazany template pack nie istnieje albo ma zły typ
- brakuje wymaganych danych wejściowych
- katalog docelowy nie istnieje albo nie pozwala na zapis
- katalog projektu istnieje i nie jest pusty, a użytkownik nie potwierdził jego użycia ani nie użył flagi `--force`
- dwie części projektu mają ten sam port
- port części projektu jest zajęty przez inny proces
- zmienne środowiskowe są niepoprawne

#### Środowisko generatora

Generator wymaga Pythona 3.13 albo nowszego, gita, make oraz Dockera z Docker Compose v2. Docker i make są potrzebne, bo w weryfikacji generator uruchamia projekt i jego testy.

### 3.3 Wymagania wobec wygenerowanego projektu

#### Frontend

Frontend musi mieć routing, strony rejestracji, logowania, aplikacji i 404 oraz klienta HTTP do backendu. Musi też obsługiwać token JWT i błąd logowania.

#### Backend

Backend musi wystawiać endpointy health, db i ready oraz endpointy rejestracji, logowania i danych aktualnego użytkownika. Musi też obsługiwać CORS i JWT.

#### Baza danych

Bazą danych jest PostgreSQL lub SQLite. Backend zapewnia migracje i minimalny model użytkownika potrzebny do uwierzytelniania.

#### Środowisko

Wygenerowany projekt działa w kontenerach Dockera i musi dać się uruchomić komendą:

```
docker compose up -d --build
```

Każda konfiguracja zawiera kontenery `backend` i `frontend`.

Dodatkowy kontener database powstaje dla stacków korzystających z osobnej usługi bazy danych, np. Django + PostgreSQL. W przypadku SQLite baza danych działa jako plik obsługiwany przez backend.

Konfiguracja może zawierać jednorazowe usługi inicjalizujące, np. migracje bazy danych. Backend startuje dopiero wtedy, gdy każda z nich zakończy się kodem 0.

Kontener backend ma healthcheck oparty na `GET /health/ready`.

Każda część projektu musi mieć własny `.env` i `.env.example`, a frontend i backend także własny `Dockerfile`.

Na hoście potrzebne są:

- Docker z Docker Compose v2
- make do testów i komend developerskich

#### Testy

Projekt musi zawierać:

- testy jednostkowe backendu
- testy jednostkowe frontendu
- testy integracyjne backend-db
- testy integracyjne frontend-backend
- test happy path: rejestracja, logowanie i pobranie danych aktualnego użytkownika klientem HTTP frontendu na działającym projekcie

Testy uruchamiane są w kontenerach Docker, bez instalowania zależności projektu na hoście.

#### Komunikacja

Komunikacja frontend-backend i backend-db musi działać, czyli przechodzić testy integracyjne i test happy path.

#### Struktura wygenerowanego projektu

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

### 3.4 Kontrakt HTTP API

Endpointy health są wystawione bez prefiksu, a pozostałe pod prefiksem `/api/v1`.

Endpointy zawiera [@tbl:endpointy], a ich requesty i odpowiedzi załącznik B.

| Metoda | Ścieżka                 | Co robi                                | Statusy            |
| ------ | ----------------------- | -------------------------------------- | ------------------ |
| GET    | `/health`               | backend odpowiada                      | 200                |
| GET    | `/health/db`            | backend łączy się z bazą danych        | 200, 503           |
| GET    | `/health/ready`         | baza odpowiada i ma wszystkie migracje | 200, 503           |
| POST   | `/api/v1/auth/register` | utworzenie konta                       | 201, 400, 409      |
| POST   | `/api/v1/auth/login`    | logowanie i token JWT                  | 200, 400, 401, 403 |
| GET    | `/api/v1/auth/me`       | dane zalogowanego użytkownika          | 200, 401, 403      |

: Endpointy kontraktu HTTP API {#tbl:endpointy}

Każde body requestu i każda odpowiedź mają typ `application/json`.

#### Format błędów

Każda odpowiedź ze statusem 4xx albo 500 ma postać:

```json
{
  "detail": "Komunikat błędu"
}
```

Wartości `detail` są stałe, żeby testy mogły porównywać je dosłownie. Wymienione są w załączniku B.

Każda odpowiedź ze statusem 401 zawiera nagłówek `WWW-Authenticate: Bearer`.

Każdy endpoint może dodatkowo zwrócić status 500 z `detail` o wartości `Internal server error` dla nieobsłużonego błędu serwera. Kryteria akceptacyjne nie testują tej odpowiedzi.

#### Walidacja danych wejściowych

Naruszenie którejkolwiek z poniższych reguł daje status 400 z `detail` o wartości `Invalid request data`. Odpowiedź nie wskazuje, która reguła została naruszona, dlatego frontend stosuje te same reguły po swojej stronie.

- wymagane pola są podane i mają właściwy typ
- `email`: poprawny adres email, najwyżej 254 znaki
- `password`: od 8 do 128 znaków
- `username`: jeśli podany, od 3 do 64 znaków

Adres email jest zapisywany i porównywany małymi literami, więc adresy różniące się tylko wielkością liter oznaczają to samo konto.

Pola spoza kontraktu w body requestu są ignorowane, np. `is_active` wysłane przy rejestracji.

#### Obiekt użytkownika

Użytkownik jest zawsze zwracany w tym samym kształcie:

```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@example.com",
  "is_active": true
}
```

Pole `username` ma wartość `null`, gdy użytkownik nie podał go przy rejestracji. Hash hasła nigdy nie jest zwracany.

### 3.5 Kontrakt danych

Minimalny model użytkownika musi pozwalać na:

- jednoznaczną identyfikację użytkownika
- rejestrację i logowanie za pomocą emaila
- weryfikację hasła zapisanego jako hash
- oznaczenie użytkownika jako aktywnego lub nieaktywnego

Kontrakt danych nie wymaga takiej samej struktury tabel w każdym backendzie. Backend może mieć dodatkowe tabele techniczne wymagane przez framework.

### 3.6 Wymagania niefunkcjonalne

#### Idempotentność

Kilka uruchomień generatora dla tej samej konfiguracji musi dawać projekt o takiej samej strukturze jak jedno uruchomienie, niezależnie od tego, czy poprzednie się udało.

#### Atomowość

Nowy projekt musi pojawiać się w katalogu projektu w całości albo wcale.

#### Deterministyczność

Dla tej samej konfiguracji generator musi dobierać te same template packi i tworzyć taki sam układ plików i katalogów.

#### Rozszerzalność

Dodanie nowego frontendu albo backendu nie może wymagać zmian w istniejących template packach ani istotnych zmian w głównej logice generatora.

#### Niezależność wygenerowanego projektu od generatora

Wygenerowany projekt musi być możliwy do uruchomienia bez generatora.

#### Jakość wygenerowanego projektu

Kod wygenerowanego projektu musi być czytelny, zgodny z zasadami SOLID i DRY oraz opisany docstringami zamiast komentarzy linijkowych. Dokumentacja projektu musi opisywać, jak go rozszerzać i według jakich standardów powstał.

Użytkownik generatora musi móc rozszerzać projekt według wzoru istniejących modułów, bez wprowadzania nowych standardów.

## 4. Architektura generatora

### 4.1 Pojęcia

1. Template - pojedynczy szablon pliku albo fragmentu pliku używany podczas generacji projektu. Template może opisywać na przykład plik konfiguracyjny, plik źródłowy, test, fragment `README.md` albo fragment `docker-compose.yml`. Template nie powinien zawierać logiki wyboru technologii.

2. Template pack - zestaw template'ów i manifestu odpowiadający za wygenerowanie jednej albo kilku części projektu.

3. Manifest template packa - opis template packa zawierający informacje potrzebne generatorowi do jego użycia. Manifest określa między innymi typ template packa i obsługiwaną technologię.

4. Rejestr template packów (template registry) - lista dostępnych template packów, tworzona na początku każdego uruchomienia generatora. Rejestr template packów pozwala generatorowi sprawdzić, jakie template packi są dostępne, które technologie obsługują i czy mogą zostać użyte dla wybranej konfiguracji.

5. Core - główna część generatora odpowiedzialna za obsługę procesu generacji. Core nie powinien zawierać szczegółowej logiki konkretnych frameworków.

6. Pipeline - uporządkowana lista kroków generacji wykorzystywana przez core. Pipeline nie jest samodzielnym silnikiem wykonawczym. Nie obsługuje błędów i nie przechodzi przez własne kroki sam, robi to core.

7. Plan generacji (generation plan) - zbiór parametrów dla kroków pipeline'u, utworzony na podstawie konfiguracji i dobranych template packów. Określa, jakie template packi są używane, jakie pliki są renderowane na ich podstawie i jakie contributions trafiają do plików składanych.

8. Contribution - wkład template packa do pliku składanego, czyli pliku, który powstaje z fragmentów kilku template packów. Takimi plikami są `docker-compose.yml` oraz `README.md`.

9. Staging - katalog roboczy, w którym generator tworzy projekt przed zapisaniem go do katalogu docelowego. Staging chroni katalog docelowy przed częściowo wygenerowanym lub uszkodzonym wynikiem. Projekt trafia do katalogu docelowego dopiero po poprawnym zakończeniu wymaganych kroków pipeline'u.

10. Run - jedno uruchomienie generatora, od wczytania konfiguracji do finalizacji albo cleanupu. Wszystkie runy używają tego samego katalogu stagingu i tego samego projektu Docker Compose, więc generator wykonuje jeden run na raz.

### 4.2 Zasady architektoniczne

#### Frontend zależy wyłącznie od kontraktu HTTP API

Frontend nie wie nic o tym, jaki backend został wybrany. Dla frontendu istotne jest jedynie to, żeby backend wystawiał mu określone endpointy. Dzięki temu rozszerzanie generatora o kolejne frontendy jest bardzo proste, bo frontend pełni rolę warstwy prezentacji i klienta korzystającego z publicznego API backendu.

#### Backend i baza danych tworzą backend-db stack

W teorii wygodne byłoby rozdzielenie backendu i bazy danych, żeby tworzyć dowolne kombinacje. Zrezygnowałem z tego, bo backend ma zbyt duży wpływ na sposób działania bazy danych. Decyduje on o ORM, migracjach, modelach, uwierzytelnianiu i potrzebnej do niego strukturze danych, tabelach technicznych i testach backend-db. To wszystko sprawia, że obsługa takiej macierzy kombinacji szybko stałaby się nienatywna i pełna sztucznych warunków. Stąd decyzja o utrzymaniu backendu i bazy danych jako jednego backend-db stacka. Kosztem jest to, że kolejne stacki trzeba dodawać osobno, nawet jeśli różnią się jedynie bazą danych.

#### Kontrakty zamiast adapterów

Ta zasada chroni projekt przed sztuczną warstwą abstrakcji, jaką byłby dowolny adapter. Nie chcę, żeby projekt miał adaptery niepotrzebne z perspektywy użytkownika tylko dlatego, że generator obsługuje inne kombinacje. Spójność zapewniają dwa kontrakty:

- frontend jest kompatybilny z backendem, bo oba spełniają kontrakt HTTP API
- backend-db stack jest zgodny z wymaganiami projektu, bo spełnia kontrakt danych

#### Natywność template packów

Template pack zawiera kod naturalny dla danej technologii i zgodny z jej standardowymi wzorcami. Django nie jest wciskane w typową strukturę FastAPI, a Nuxt nie dostaje struktury Reacta. Przykład konwencji:

- Django: Django ORM, migracje i struktura Django
- FastAPI: struktura FastAPI, osobna konfiguracja aplikacji, osobne modele i schematy
- Nuxt: routing oparty na plikach, struktura typowa dla Nuxta

Wspólne są jedynie wymagania, a nie struktura kodu, więc projekt jest naturalny, pozbawiony antywzorców, złych nawyków i wymuszeń związanych z innymi frameworkami.

#### Kontrolowane powtórzenia zamiast sztucznych abstrakcji

W zwykłym projekcie często dąży się do DRY. W wypadku generatora na zbyt agresywnym DRY cierpią jednak generowane projekty. Współdzielenie jednej abstrakcji między różnymi frameworkami skończyłoby się strukturą nienaturalną dla żadnego z nich. Z tego powodu akceptuję pewne powtórzenia, jeśli są konieczne, żeby:

- template pack pozostał natywny
- wygenerowany kod pozostał czytelny
- framework działał zgodnie z typowymi dla siebie konwencjami
- nowa technologia nie wymagała modyfikowania starej

Wygenerowany projekt powinien być możliwie DRY, a kontrolowane powtórzenia dotyczą template packów.

#### Wygenerowany projekt nie zależy od generatora

Generator jest jedynie narzędziem do tworzenia projektu, a nie jego częścią. Wygenerowany projekt nie powinien importować bibliotek generatora ani wymagać go do uruchamiania, testowania lub dalszego rozwijania.

### 4.3 Przepływ generacji

Generacja składa się z siedmiu etapów. Przed nimi core tworzy rejestr template packów. Etapy 5-7 wykonuje pipeline jako ciąg kroków opisanych w 4.6.

#### 1. Pozyskanie danych wejściowych

Generator zaczyna od pozyskania danych wejściowych, czyli deklaracji użytkownika, co chce uzyskać. Są one opisane w 3.2.

#### 2. Normalizacja konfiguracji

Generator porządkuje i uzupełnia dane wejściowe, a wynikiem jest znormalizowana konfiguracja, na której podstawie powstaje projekt. Dzięki temu dane z kreatora i z pliku konfiguracyjnego są interpretowane tak samo.

#### 3. Walidacja

Generator sprawdza, czy z konfiguracji można bezpiecznie wygenerować projekt. Format danych oraz istnienie i typ template packów sprawdza już ładowanie konfiguracji.

#### 4. Stworzenie planu generacji

Generator tworzy plan generacji, który trafia do pipeline'u. Plan rozdziela pliki kopiowane w całości od plików składanych z kilku template packów.

#### 5. Generowanie w katalogu roboczym

Generator nie zapisuje projektu od razu w katalogu docelowym, ale tworzy go w stagingu. Na podstawie stałej listy kroków i planu generacji renderuje template'y, tworzy strukturę katalogów, zapisuje pliki i przygotowuje konteneryzację.

#### 6. Weryfikacja

Na tym etapie generator sprawdza, czy wygenerowany projekt rzeczywiście spełnia wymagania. To główna różnica między generatorem a prostym kopiowaniem template'ów. O poprawności projektu nie świadczy powstanie plików, tylko przejście wymaganych testów. Weryfikacja uruchamia projekt przez Docker Compose, czeka na gotowość backendu (`GET /health/ready`) i uruchamia testy kontraktu HTTP API, testy frontendu i backendu, testy integracyjne frontend-backend oraz test happy path.

#### 7. Finalizacja

Ostatni etap przenosi zweryfikowany projekt do katalogu docelowego. Jeśli weryfikacja się nie uda, nie dochodzi do niego.

### 4.4 Core i podział odpowiedzialności

#### 1. Odpowiedzialność core

Core odpowiada za przebieg całej generacji. Orkiestruje uruchomienie generatora, obsługę obu trybów pracy, wczytanie danych wejściowych, normalizację i walidację konfiguracji, budowanie planu generacji, wykonanie kroków pipeline'u, obsługę błędów i zebranie statystyk.

#### 2. Czego core nie powinien zawierać

Core nie może wiedzieć, co dokładnie orkiestruje, w szczególności nie powinien znać struktury katalogów i nazw plików frameworka, konkretnych zależności technologii, szczegółów migracji ani konkretnego frameworka testowego w wygenerowanym projekcie. To wszystko musi pozostać w template packach i ich manifestach.

#### 3. Obsługa CLI

CLI jest wejściem użytkownika do generatora. Jest podmodułem core i jego zadaniem jest pozyskanie ustrukturyzowanych danych wejściowych i przekazanie ich dalej. CLI obsługuje dwa tryby: kreatora i pliku konfiguracyjnego.

Po zakończeniu kreatora, przed normalizacją, CLI zapisuje odpowiedzi jako plik konfiguracyjny `<project.name>.yaml` w bieżącym katalogu i wypisuje jego ścieżkę. Jeśli taki plik już istnieje, CLI pyta, czy go nadpisać. Odmowa nadpisania albo nieudany zapis nie przerywa generacji. Sekrety podane przez użytkownika są w pliku zapisane jawnie, a wylosowanych w nim nie ma.

CLI wyświetla użytkownikowi postęp generacji, błędy, ostrzeżenia i statystyki. Przed każdym krokiem pipeline'u pokazuje jego numer i nazwę.

#### 4. Ładowanie konfiguracji

CLI przekazuje przygotowane dane wejściowe do core. Dane są sprawdzane pod kątem poprawności struktury i składni, w tym formatu nazwy projektu, portów oraz nazw i wartości zmiennych środowiskowych. Sprawdzane jest też, czy template packi wskazane jako frontend i backend istnieją w rejestrze template packów i mają właściwy typ. Następnie dane są przekazywane do modułu normalizacji konfiguracji.

#### 5. Normalizacja konfiguracji

Wynikiem normalizacji jest konfiguracja uporządkowana, uzupełniona o dane domyślne i poprawna semantycznie. Poprawność semantyczna oznacza tutaj spójne znaczenie danych, a nie potwierdzenie, że dana technologia lub kombinacja jest obsługiwana przez generator. Normalizacja obejmuje:

- uzupełnienie domyślnych portów
- wylosowanie brakujących sekretów wymaganych przez template packi
- nadanie tej samej wartości sekretowi wymaganemu w kilku częściach projektu
- pominięcie z ostrzeżeniem portów i zmiennych środowiskowych, których nie deklarują wybrane template packi

#### 6. Walidacja konfiguracji

Walidacja sprawdza, czy z konfiguracji można bezpiecznie wygenerować projekt:

- czy porty nie mają konfliktów
- czy porty nie są zajęte przez inne procesy
- czy katalog docelowy istnieje i pozwala na zapis, a katalog projektu nie istnieje albo jest pusty

#### 7. Zarządzanie wykonaniem kroków pipeline'u

Pipeline wykonuje kroki z parametrami z planu generacji. Core zarządza przebiegiem wykonania i decyduje, czy można przejść do kolejnego kroku. Krok jest uznawany za ukończony dopiero po pełnym sukcesie. W przeciwnym wypadku core przerywa generację i uruchamia cleanup. Wyjątkiem jest ostatni krok, bo projekt jest już wtedy w katalogu projektu. Core też uruchamia cleanup, ale generacja jest udana, a użytkownik dostaje ostrzeżenie tylko wtedy, gdy staging nie został usunięty.

#### 8. Obsługa błędów i przerwania generacji

Przy błędzie przewidzianym pipeline przekazuje do core numer i nazwę kroku oraz treść błędu, a błąd nieprzewidziany i przerwanie przepuszcza bez zmian. Core zatrzymuje przechodzenie do kolejnych kroków, przekazuje informację o błędzie do statystyk, uruchamia cleanup całego runa i zwraca błąd użytkownikowi. Tak samo core postępuje przy przerwaniu generacji przez użytkownika.

Błąd albo przerwanie przed pipeline'em, czyli przy tworzeniu rejestru template packów, wczytaniu danych, normalizacji, walidacji albo planowaniu, nie uruchamia cleanupu, bo nie ma czego sprzątać. Statystyki dostają wtedy etap, na którym wystąpił błąd.

Rodzaj błędu wpływa tylko na komunikat dla użytkownika, a nie na cleanup. Błąd przewidziany, np. nieudany build, test albo brak uprawnień do katalogu, kończy się komunikatem z przyczyną. Błąd nieprzewidziany, czyli błąd w kodzie generatora, kończy się komunikatem o błędzie wewnętrznym, a pełny ślad stosu trafia do pliku logu. Przerwanie przez użytkownika kończy się komunikatem o przerwaniu generacji.

Jeśli cleanup też się nie uda albo zostanie przerwany, użytkownik dostaje najpierw pierwotny błąd, a potem informację o cleanupie. Kod wyjścia wynika wtedy z pierwotnego błędu. Generator kończy działanie kodem wyjścia 0 po udanej generacji, 1 po błędzie, 2 po podaniu niepoprawnych argumentów w konsoli i 130 po przerwaniu przez użytkownika.

#### 9. Zbieranie statystyk

Core mierzy czas etapów i kroków pipeline'u i przekazuje go do statystyk.

### 4.5 Template packi i rejestr

#### 1. Rola template'ów

Template to pojedynczy plik, będący częścią template packa. Template całościowy staje się plikiem całościowym projektu, a template częściowy (contribution) staje się fragmentem pliku składanego. Renderowanie template'u całościowego sprowadza się do jego skopiowania w odpowiednie miejsce, a częściowego do dołożenia go do pliku składanego.

#### 2. Rola template packów

Każdy template pack ma manifest, katalog template z template'ami całościowymi i katalog contributions z template'ami częściowymi.
Nazwa template'u częściowego jest nazwą pliku składanego, do którego należy, np. contributions/docker-compose.yml trafia do docker-compose.yml w roocie projektu.

Katalog template ma strukturę roota projektu. Template pack frontendu ma w nim katalog /frontend, a template pack backend-db katalog /backend albo /backend i /database. Do projektu trafiają tylko pliki z katalogów części, więc ścieżka w template jest od razu ścieżką w projekcie.

Template zawiera też plik README.md w katalogu części, który jest zwykłym plikiem całościowym i powinien być pisany z myślą o generowanym projekcie. Do tego, docker-compose.yml generowanego projektu powstaje z /contributions, więc trzeba utrzymywać dwa pliki docker-compose.yml - wersja leżąca w katalogu template danej części jest tylko dla programisty rozszerzającego template pack i nie jest renderowana w generowanym projekcie.

#### 3. Template pack jako jednostka rozszerzalności

Rozszerzanie generatora o kolejne wspierane frameworki jest możliwe poprzez dodanie kolejnego template packa. Celem jest, aby nowa technologia nie wymagała zmiany istniejących template packów ani znaczącej zmiany kodu generatora.

#### 4. Manifest template packa

Manifest zawiera potrzebne informacje o template packu. To na podstawie manifestu zostaje dopasowany odpowiedni template pack.

Dane zawarte w manifeście (\* oznacza daną opcjonalną):

- `name` - wyświetlana nazwa template packa. Identyfikatorem template packa jest nazwa jego katalogu.
- `type` - typ template packa, frontend albo backend-db
- `version` - wersja template packa
- `framework` - nazwa i wersja implementowanego przez template pack frameworka
- `language` - nazwa i wersja języka programowania template packa
- `database` - \*silnik i wersja bazy danych
- `stability` - poziom stablności: alpha, beta albo stable
- `ports` - domyślny port hosta dla każdej części projektu
- `required_envs` - lista sekretów dla każdej części projektu

Właścicielem części projektu jest template pack, który deklaruje jej port. Każda część ma jednego właściciela. Template pack frontendu deklaruje tylko port frontendu, a template pack backend-db port backendu i opcjonalnie bazy danych.

Template pack ma w katalogu template katalog każdej swojej części. Template pack bez katalogu którejś z zadeklarowanych części jest niepoprawny, a tworzenie rejestru template packów kończy się błędem. Template pack może deklarować required_envs tylko dla części, których jest właścicielem.

Każdy template pack musi dostarczać makefile z targetem `test`, który uruchamia jego testy. Template pack frontendu dostarcza też dwa dodatkowe targety, które działają na uruchomionym projekcie: `test-integration` z testami integracyjnymi frontend-backend i `happy-path` z testem happy path. Wywoływane są wtedy przez główny docker compose.

Template pack deklaruje zależności w natywnym pliku swojej technologii, na przykład pyproject.toml albo package.json.

#### 5. Jakość template packa

Template pack powinien bazować na frameworku napisanym zgodnie z najlepszymi, standardowymi dla niego praktykami. Powinien być stworzony w sposób natywny i łatwo rozszerzalny dla użytkownika.

#### 6. Typy template packów

Wyróżniamy dwa type template packów. Frontend pack zawiera framework z frontendem. Backend-db pack zawiera framework z backend-db stackiem. Każdy projekt wymaga po jednym template packu każdego typu.

#### 7. Rejestr template packów

Rejestr template packów jest tworzony podczas każdego wykonania programu. Wszystkie dostępne template packi znajdujące się w katalogu template_packs są sprawdzane, a dane o nich są pobierane z ich manifestów. Na tej podstawie następuje kategoryzacja.

Identyfikatorem template packa jest nazwa jego katalogu. Template packiem jest każdy katalog z plikiem manifest.yaml, a katalog bez tego pliku jest pomijany z ostrzeżeniem. Template pack jest niepoprawny, jeśli brakuje w nim katalogu template, katalogu contributions, contribution do docker-compose.yml albo katalogu którejś z zadeklarowanych części.

#### 8. Dobór template packów

Projekt powstaje zawsze z dwóch template packów: jednego frontendu i jednego backend-db stacka. Każdy z nich dostarcza Dockerfile swojej części projektu i swój wkład do docker-compose.yml. Wkład do docker-compose.yml ma usługę o nazwie każdej części projektu, której template pack jest właścicielem: frontend, backend i database. Inne usługi, np. jednorazowa usługa migracji, mogą mieć dowolne nazwy.

### 4.6 Plan generacji i pipeline

#### 1. Budowanie planu generacji

Plan generacji przekłada język konfiguracji na docelowy plan wykonania, używający już konkretnych zasobów. Plan określa wybrane template packi, pliki całościowe, pliki składane z contributions i dane projektu.

#### 2. Pipeline jako podmoduł core

Pipeline jest stałą listą kroków wykonywanych po kolei. Plan generacji nie zmienia tej listy, tylko dostarcza krokom parametry.

### 4.7 Renderowanie

### 4.8 Weryfikacja

### 4.9 Finalizacja i cleanup

### 4.10 Odrzucone rozwiązania

## 5. Implementacja generatora

### 5.1 Technologie i organizacja kodu

### 5.2 Wybrane rozwiązania w kodzie

## 6. Template packi

### 6.1 FastAPI i SQLite

### 6.2 Nuxt

### 6.3 Django i PostgreSQL

## 7. Weryfikacja i wyniki

### 7.1 Metoda weryfikacji

### 7.2 Testy automatyczne

### 7.3 Spełnienie kryteriów akceptacyjnych

### 7.4 Rozszerzalność na przykładzie Django

### 7.5 Powtarzalność i czas generacji

## 8. Podsumowanie

### 8.1 Ocena realizacji celu

### 8.2 Ograniczenia rozwiązania

### 8.3 Kierunki dalszego rozwoju

## Bibliografia

## Wykaz symboli i skrótów

**AI** (Artificial Intelligence) - sztuczna inteligencja

**API** (Application Programming Interface) - interfejs programistyczny aplikacji

**CI/CD** (Continuous Integration / Continuous Delivery) - ciągła integracja i ciągłe dostarczanie

**CLI** (Command Line Interface) - interfejs wiersza poleceń

**CORS** (Cross-Origin Resource Sharing) - mechanizm udostępniania zasobów między różnymi domenami

**DRY** (Don't Repeat Yourself) - zasada unikania powtórzeń w kodzie

**HTTP** (Hypertext Transfer Protocol) - protokół komunikacji między klientem a serwerem

**JSON** (JavaScript Object Notation) - tekstowy format wymiany danych

**JWT** (JSON Web Token) - podpisany token używany do uwierzytelniania

**MFA** (Multi-Factor Authentication) - uwierzytelnianie wieloskładnikowe

**ORM** (Object-Relational Mapping) - mapowanie obiektowo-relacyjne

**PRD** (Product Requirements Document) - dokument wymagań produktu

**REST** (Representational State Transfer) - styl architektury API opartego na HTTP

**SOLID** (Single responsibility, Open/closed, Liskov substitution, Interface segregation, Dependency inversion) - pięć zasad projektowania obiektowego

**SSO** (Single Sign-On) - logowanie jednokrotne

**TLS** (Transport Layer Security) - protokół szyfrowania połączeń sieciowych

**YAML** (YAML Ain't Markup Language) - tekstowy format plików konfiguracyjnych

## Załącznik A. Deklaracja wykorzystania narzędzi generatywnej sztucznej inteligencji

Oświadczam, że podczas realizacji pracy dyplomowej korzystałem z narzędzi generatywnej sztucznej inteligencji wyłącznie w zakresie określonym poniżej. Wszystkie treści wytworzone przez narzędzia generatywnej sztucznej inteligencji zostały przeze mnie zweryfikowane i poddane krytycznej ocenie. Ponoszę odpowiedzialność za treść przedłożonego dokumentu.

| Obszar                        | Zakres i miejsce w pracy                                                    | Narzędzie (wersja)                       | Sposób weryfikacji                        |
| ----------------------------- | --------------------------------------------------------------------------- | ---------------------------------------- | ----------------------------------------- |
| Pozyskiwanie informacji       | wyjaśnianie zagadnień, wyszukiwanie źródeł (rozdział 2)                     | Claude Code (Opus 5, 5.5 i 5.6)          | porównanie ze źródłami i dokumentacją     |
| Rozwijanie pomysłów           | porównywanie wariantów rozwiązań (rozdziały 4 i 5), propozycja układu pracy | Claude Code (Opus 5.5)                   | własna ocena wariantów                    |
| Programowanie: template packi | packi Nuxt i Django z testami (6.2, 6.3), testy packa FastAPI (6.1)         | Claude Code (Opus 5.5, Django: Opus 5.6) | testy, code review, uruchomienie projektu |
| Programowanie: generator      | część docstringów i diagnostyka (rozdział 5)                                | Claude Code (Opus 5 i 5.5)               | testy, code review                        |
| Testowanie                    | większość testów generatora, testy kontraktowe (7.2)                        | Claude Code (Opus 5.5)                   | porównanie z dokumentacją, uruchomienie   |
| Workflow agentowy             | standardy, skille i hook (załącznik A)                                      | Claude Code (Opus 5.5)                   | code review, użycie przy dwóch packach    |
| Redakcja i edycja             | język, styl i struktura dokumentacji i pracy, skład w LaTeX                 | Claude Code (Opus 5.5 i 5.6)             | akceptacja każdej zmiany                  |

: Wykorzystanie narzędzi generatywnej sztucznej inteligencji {#tbl:genai}

Template packi powstawały na podstawie agentowego workflow. Workflow wymusza określoną kolejność planowania implementacji w zakresie danej inicjatywy. Każdy kolejny krok workflow musi zostać oceniony i zaakceptowany przez człowieka.

Pierwszym krokiem jest utworzenie przez użytkownika pliku SEED.md, w którym określa on zakres inicjatywy i swoje oczekiwania. Następnie za pomocą skilla /thesis-plan-shape powstaje plik SHAPE.md. W ramach tego etapu agent prowadzi wywiad i pyta o wszystko, co przy zadanej szczegółowości musi zdecydować użytkownik.

Później za pomocą fazy A skilla /thesis-plan-prd powstaje PRD.md, który jest czytelnym dla człowieka, biznesowo-domenowym, pozbawionym warstwy technicznej podsumowaniem tego, co agent określił w wywiadzie, jakie są wymagania, kryteria akceptacyjne i co pozostaje poza zakresem inicjatywy. Za pomocą fazy B skilla /thesis-plan-prd powstaje plik PLAN.md, który jest instrukcją krok po kroku dla agenta, co dokładnie musi zaimplementować i w jaki sposób.

Następnie skill /thesis-plan-implement implementuje plan. Na koniec skill /thesis-dod-review sprawdza, czy implementacja przebiegła poprawnie, a cały projekt działa i spełnia standardy. Na każdy etap powinna być wykorzystana nowa sesja ze świeżym kontekstem.

Standardy to zbiór czternastu plików określających, w jaki sposób agent ma podejść do uzupełniania swojej pamięci, wykonywania agentowego workflow, architektury, jakości kodu, konfiguracji, bazy danych, pisania dokumentacji, błędów, formatowania tekstu, logowania, nazewnictwa, recenzji, bezpieczeństwa i testów oraz używania narzędzi deterministycznych. Taki workflow redukuje prawdopodobieństwo halucynacji, gnicia kontekstu, problemów ze sterowaniem agentem oraz znacząco zwiększa zgodność z oczekiwaniami użytkownika i sprawdza jakość deterministycznymi narzędziami.

## Załącznik B. Kontrakt HTTP API

### GET /health

Endpoint służy do sprawdzenia, czy backend odpowiada. Nie sprawdza bazy danych.

#### Response 200

```json
{
  "status": "ok"
}
```

### GET /health/db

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

### GET /health/ready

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

### POST /api/v1/auth/register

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

### POST /api/v1/auth/login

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

### GET /api/v1/auth/me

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

## Załącznik C. Kryteria akceptacyjne i wyniki ich weryfikacji

## Załącznik D. Instrukcja użytkownika generatora

## Załącznik E. Instrukcja dodania template packa

> ## Pytania dla mnie do przygotowania się
>
> - czemu nie mam hooków
> - czemu nie korzystam z Jinja
> - skoro wygenerowałem template packi z czatem, czym to się różni od użycia czata (miałem mało czasu, jeden powstał ręcznie, do tego te wygenerowane spradziłem, wiec niedeterministyczność dla użtkownika znika)
> - czemu nie wspieram szablonów w repozytorium git
