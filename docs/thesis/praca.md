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
  - 3.4 Kontrakt HTTP API i kontrakt danych
  - 3.5 Wymagania niefunkcjonalne i ograniczenia
- Rozdział 4. Architektura generatora
  - 4.1 Pojęcia i założenia
  - 4.2 Przepływ generacji i podział odpowiedzialności
  - 4.3 Backend i baza danych jako jeden stack
  - 4.4 Kontrakty zamiast adapterów
  - 4.5 Template pack jako jednostka rozszerzalności
  - 4.6 Staging, finalizacja i cleanup
  - 4.7 Odrzucone rozwiązania
- Rozdział 5. Implementacja generatora
  - 5.1 Technologie i organizacja kodu
  - 5.2 Interfejs wiersza poleceń i konfiguracja
  - 5.3 Rejestr template packów i plan generacji
  - 5.4 Renderowanie plików projektu
  - 5.5 Weryfikacja w Docker Compose
  - 5.6 Finalizacja, obsługa błędów i statystyki
- Rozdział 6. Template packi
  - 6.1 Budowa template packa
  - 6.2 FastAPI i SQLite
  - 6.3 Nuxt
  - 6.4 Django i PostgreSQL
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

Większość kodu generatora i dokumentacji oraz template pack FastAPI (bez testów) napisałem sam. Generatywna sztuczna inteligencja (zawsze Claude Opus 5 i 5.5 xhigh) napisała niektóre docstringi funkcji, około 3/4 testów generatora, wszystkie testy template packów oraz template packi Nuxt i Django. Korzystałem z niej też przy nawigowaniu po repozytorium i dokumentacji oraz przy redakcji dokumentów.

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

### 3.2 Wymagania wobec generatora

### 3.3 Wymagania wobec wygenerowanego projektu

### 3.4 Kontrakt HTTP API i kontrakt danych

### 3.5 Wymagania niefunkcjonalne i ograniczenia

## 4. Architektura generatora

### 4.1 Pojęcia i założenia

### 4.2 Przepływ generacji i podział odpowiedzialności

### 4.3 Backend i baza danych jako jeden stack

### 4.4 Kontrakty zamiast adapterów

### 4.5 Template pack jako jednostka rozszerzalności

### 4.6 Staging, finalizacja i cleanup

### 4.7 Odrzucone rozwiązania

## 5. Implementacja generatora

### 5.1 Technologie i organizacja kodu

### 5.2 Interfejs wiersza poleceń i konfiguracja

### 5.3 Rejestr template packów i plan generacji

### 5.4 Renderowanie plików projektu

### 5.5 Weryfikacja w Docker Compose

### 5.6 Finalizacja, obsługa błędów i statystyki

## 6. Template packi

### 6.1 Budowa template packa

### 6.2 FastAPI i SQLite

### 6.3 Nuxt

### 6.4 Django i PostgreSQL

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

## Załącznik A. Deklaracja wykorzystania narzędzi generatywnej sztucznej inteligencji

Template packi powstawały na podstawie agentowego workflow. Workflow wymusza określoną kolejność planowania implementacji w zakresie danej inicjatywy. Każdy kolejny krok workflow musi zostać oceniony i zaakceptowany przez człowieka.

Pierwszym krokiem jest utworzenie przez użytkownika pliku SEED.md, w którym określa on zakres inicjatywy i swoje oczekiwania. Następnie za pomocą skilla /thesis-plan-shape powstaje plik SHAPE.md. W ramach tego etapu agent prowadzi wywiad i pyta o wszystko, co przy zadanej szczegółowości musi zdecydować użytkownik.

Później za pomocą fazy A skilla /thesis-plan-prd powstaje PRD.md, który jest czytelnym dla człowieka, biznesowo-domenowym, pozbawionym warstwy technicznej podsumowaniem tego, co agent określił w wywiadzie, jakie są wymagania, kryteria akceptacyjne i co pozostaje poza zakresem inicjatywy. Za pomocą fazy B skilla /thesis-plan-prd powstaje plik PLAN.md, który jest instrukcją krok po kroku dla agenta, co dokładnie musi zaimplementować i w jaki sposób.

Następnie skill /thesis-plan-implement implementuje plan. Na koniec skill /thesis-dod-review sprawdza, czy implementacja przebiegła poprawnie, a cały projekt działa i spełnia standardy. Na każdy etap powinna być wykorzystana nowa sesja ze świeżym kontekstem.

Standardy to zbiór czternastu plików określających, w jaki sposób agent ma podejść do uzupełniania swojej pamięci, wykonywania agentowego workflow, architektury, jakości kodu, konfiguracji, bazy danych, pisania dokumentacji, błędów, formatowania tekstu, logowania, nazewnictwa, recenzji, bezpieczeństwa i testów oraz używania narzędzi deterministycznych. Taki workflow redukuje prawdopodobieństwo halucynacji, gnicia kontekstu, problemów ze sterowaniem agentem oraz znacząco zwiększa zgodność z oczekiwaniami użytkownika i sprawdza jakość deterministycznymi narzędziami.

## Załącznik B. Kontrakt HTTP API

## Załącznik C. Kryteria akceptacyjne i wyniki ich weryfikacji

## Załącznik D. Instrukcja użytkownika generatora

## Załącznik E. Instrukcja dodania template packa

> ## Pytania dla mnie do przygotowania się
>
> - czemu nie mam hooków
> - czemu nie korzystam z Jinja
> - skoro wygenerowałem template packi z czatem, czym to się różni od użycia czata (miałem mało czasu, jeden powstał ręcznie, do tego te wygenerowane spradziłem, wiec niedeterministyczność dla użtkownika znika)
> - czemu nie wspieram szablonów w repozytorium git
