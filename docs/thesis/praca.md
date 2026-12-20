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

### 2.2 Silniki szablonów

### 2.3 Generatory i szablony aplikacji fullstack

### 2.4 Asystenci programowania oparci na modelach językowych

### 2.5 Porównanie i wnioski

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
