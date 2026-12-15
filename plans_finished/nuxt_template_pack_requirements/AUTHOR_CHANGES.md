# Zmiany po mojej stronie

Stan dokumentu: 2026-12-15

Zmiany, których agent nie wprowadza, bo leżą poza packiem. Wynikają z dwóch decyzji z `SHAPE.md`: każdy backend słucha w kontenerze na porcie 8000, a testy integracyjne frontendu mają osobny cel `test-integration` i są częścią weryfikacji.

Numery linii są z 2026-12-15. Teksty w blokach można wkleić w całości.

## Co i kiedy

| Nr  | Plik                             | Kiedy                                         |
| --- | -------------------------------- | --------------------------------------------- |
| 1-7 | `4-architektura.md`              | przed implementacją packa                     |
| 8-9 | `3-kryteria-akceptacyjne.md`     | przed implementacją packa                     |
| 10  | `generator/settings/readme.py`   | razem z packiem, bo opisuje cel, którego brak |
| 11  | `generator/pipeline/pipeline.py` | razem z implementacją kroku 10                |

Punkty 1-9 wchodzą razem. Wprowadzone częściowo mówiłyby w jednym miejscu o testach integracyjnych, a w drugim nie.

## 1. `4-architektura.md` rozdz. 13.7.2, port backendu w kontenerze

Nowy akapit na końcu rozdziału, po linii 760:

```text
Backend każdego template packa backend-db słucha w kontenerze na porcie 8000, niezależnie od portu hosta z konfiguracji. Testy frontendu działają w sieci Dockera i wołają backend pod adresem http://backend:8000, więc ten sam test działa z każdym backend-db stackiem.
```

Powód: w kontenerze testu `localhost` to sam ten kontener, więc portu hosta nie da się użyć. Bez wspólnego portu test frontendu musiałby wiedzieć, z którym packiem działa. Pack FastAPI już słucha na 8000.

## 2. `4-architektura.md` rozdz. 13.4, cel `test-integration`

Linia 730, ostatnie zdanie akapitu:

```text
Template pack frontendu dostarcza też target happy-path, który uruchamia test happy path na działającym projekcie.
```

Zamiast niego:

```text
Template pack frontendu dostarcza też dwa targety, które działają na uruchomionym projekcie: test-integration z testami integracyjnymi frontend-backend i happy-path z testem happy path.
```

Powód: testy integracyjne wołają prawdziwy backend i zakładają konta, więc nie mogą być częścią `make test`. Generator musi znać nazwę celu.

## 3. `4-architektura.md` rozdz. 15, miejsce w weryfikacji

Linia 875:

```text
- uruchomienie testu happy path
```

Zamiast niej:

```text
- uruchomienie testów integracyjnych frontend-backend przez make test-integration
- uruchomienie testu happy path przez make happy-path
```

Powód: KA-TEST-04 ma weryfikację automatyczną, a bez tego kroku nikt tych testów nie uruchamia.

## 4. `4-architektura.md` rozdz. 2.20, definicja weryfikacji

Linia 163, pierwsze zdanie:

```text
Proces sprawdzania w stagingu, czy wygenerowany projekt działa: uruchomienie przez Docker Compose, testy kontraktu HTTP API, testy frontendu i backendu, testy integracyjne frontend-backend oraz test happy path.
```

Powód: ta sama lista co w rozdz. 15.

## 5. `4-architektura.md` rozdz. 3.1, etap 6

Linia 218:

```text
Weryfikacja uruchamia projekt przez Docker Compose, czeka, aż backend będzie gotowy (GET /health/ready), i uruchamia testy kontraktu HTTP API, testy frontendu i backendu, testy integracyjne frontend-backend oraz test happy path.
```

Powód: ta sama lista co w rozdz. 15.

## 6. `4-architektura.md` rozdz. 7.2 i 19.4, krok 10

Rozdz. 7.2, linia 480:

```text
10. Uruchomienie testów integracyjnych frontend-backend i testu happy path.
```

Rozdz. 19.4, linia 990, której nie ma w planie:

```text
Testy kontraktu sprawdzają w weryfikacji, czy backend spełnia kontrakt HTTP API, testy integracyjne backendu, czy backend komunikuje się z bazą danych, testy integracyjne frontendu, czy klient HTTP frontendu rozumie odpowiedzi backendu, a test happy path, czy działa przepływ rejestracji, logowania i pobrania danych aktualnego użytkownika.
```

Powód: testy integracyjne potrzebują działającego projektu, tak samo jak happy path, więc trafiają do tego samego kroku, a numeracja pozostałych się nie zmienia.

## 7. `4-architektura.md` rozdz. 14.3, zakończenie README

Linia 803:

```text
- zakończenie opisuje testy, czyli `make test` w katalogach frontendu i backendu oraz `make test-integration` i `make happy-path` w katalogu frontendu na działającym projekcie (13.4)
```

Powód: opis ma się zgadzać z treścią z punktu 10.

## 8. `3-kryteria-akceptacyjne.md` KA-EXT-05

Linia 502:

```text
Kryterium jest spełnione, jeśli nowa technologia dostarcza manifest ze wszystkimi danymi wymaganymi przez architekturę (13.4), makefile z targetem `test`, który uruchamia jej testy, a frontend dodatkowo z targetami `test-integration` i `happy-path`, oraz deklaruje swoje zależności w natywnym pliku zależności.
```

Powód: generator będzie wołał ten cel w każdym packu frontendu, więc musi on być wymaganiem.

## 9. `3-kryteria-akceptacyjne.md` KA-TEST-05

Linia 382:

```text
Kryterium jest spełnione, jeśli README.md wygenerowanego projektu opisuje, jak uruchomić testy frontendu i backendu, testy integracyjne frontend-backend oraz test happy path.
```

Powód: właściciel projektu ma się dowiedzieć z README o każdej komendzie z testami.

## 10. `generator/settings/readme.py`, zakończenie README

W `README_OUTRO` tabela i zdanie pod nią:

```text
| Komenda                 | Katalog    | Co robi                                                              |
| ----------------------- | ---------- | -------------------------------------------------------------------- |
| `make test`             | `frontend` | uruchamia testy frontendu                                            |
| `make test`             | `backend`  | uruchamia testy backendu                                             |
| `make test-integration` | `frontend` | sprawdza, czy klient HTTP frontendu rozumie odpowiedzi backendu      |
| `make happy-path`       | `frontend` | rejestruje użytkownika, loguje go i pobiera jego dane przez frontend |

Testy integracyjne i happy path działają na uruchomionym projekcie, więc przed nimi uruchom `docker compose up -d --build`. Zakładają w bazie konta testowe z adresami w domenie `example.com`.
```

Powód: KA-TEST-05 i `SHAPE.md`. Testy kroku 4 biorą treść z tej stałej, więc nie wymagają zmiany. Ostatnie zdanie jest propozycją, bo właściciel projektu zobaczy te konta w swojej bazie.

## 11. `generator/pipeline/pipeline.py`, krok 10

Dziś krok 10 tylko pisze do logu. Docelowo:

1. Uruchamia `make test-integration` w katalogu `frontend` stagingu, a po sukcesie `make happy-path`.
2. Niezerowy kod wyjścia którejkolwiek komendy kończy krok błędem.
3. Obie komendy dostają ten sam projekt Docker Compose stagingu, w którym projekt działa. Makefile packa ma na to zmienną `COMPOSE`, tak samo jak pack FastAPI. Bez tego `docker compose run` uruchomi test w innej sieci i nie znajdzie usługi `backend`.
4. Opis kroku w docstringu klasy, nazwa w `PipelineStep` i docstring metody mówią o obu rodzajach testów.

Powód: `SHAPE.md`, Testy. Kolejność jest taka, bo czerwony test integracyjny dokładniej pokazuje przyczynę niż czerwony happy path.

## Przy okazji

`standard_tests.md` ma w tabeli rodzajów testów wpis ustala plan packa przy testach integracyjnych frontendu. Po zmianie z punktu 2 nazwa celu wynika z architektury, więc wpis i zdanie o celach w `standard_code_quality.md` można zastąpić przez `make test-integration`. Agent tego nie zmienił, bo ta inicjatywa nie rusza reguł w standardach.
