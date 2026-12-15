# Standard dokumentacji

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, jakie pliki dokumentacji ma pack, dla kogo są i co w nich jest. Dokumentacja ma szybko wyjaśniać, jak coś działa i jak to rozwinąć. Nie zastępuje czytania kodu.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii. Które to packi, mówi `docs/standards/README.md`. Sekcje o tonie prozy i o stanie obecnym dotyczą też dokumentów w `docs/standards/` i `agent_docs/`.

Czego tu nie ma:

- dokumenty w `docs/phase-1-docs/` - piszę je sam i ten standard ich nie zmienia,
- artefakty inicjatywy - to `standard_agent_docs.md`,
- zakaz komentarzy linijkowych - to `standard_code_quality.md`,
- znaki zakazane, tabele i formatowanie - to `standard_formatting.md`.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`.

## Dwa README packa

| Plik                         | Czytelnik                               | Rola                                   |
| ---------------------------- | --------------------------------------- | -------------------------------------- |
| `contributions/README.md`    | ktoś, kto pierwszy raz otworzył projekt | skrót, który trafia do głównego README |
| `template/<część>/README.md` | ktoś, kto rozwija tę część              | szczegóły                              |

README ma katalog każdej części, także takiej bez kodu aplikacji, np. samej bazy danych (`4-architektura.md` rozdz. 14.3).

Contribution opisuje technologię, strukturę katalogu, rozszerzanie i komendy developerskie. Zaczyna się od nagłówka drugiego poziomu, a ścieżki i linki podaje względem roota projektu. Uruchomienie projektu, pliki środowiskowe i testy tłumaczą już wstęp i zakończenie, które dokłada generator.

Oba pliki mówią częściowo o tym samym, jeden krótko, a drugi dokładnie. Ścieżki, nazwy i komendy muszą się w nich zgadzać, więc zmiana w jednym oznacza sprawdzenie drugiego.

Oba są pisane pod wygenerowany projekt:

- Nie odsyłają do plików repozytorium generatora, bo w projekcie ich nie ma.
- Opisują lokalne uruchomienie i rozwijanie projektu. Nie opisują, co zrobić z nim dalej, np. jak go wdrożyć.

## Co jest w README części

- Opis i stack: co ta część robi i z jakich technologii korzysta.
- Uruchomienie i krótki sposób sprawdzenia, że część działa.
- Struktura katalogu.
- Rozszerzanie: kolejne kroki dodania nowego zasobu na konkretnym przykładzie, razem z każdym plikiem, w którym trzeba coś zarejestrować. Na tej sekcji opiera się test rozszerzalności ze `standard_architecture.md`.
- Zasady kodu: według jakich reguł część jest napisana i jakich trzymać się przy rozszerzaniu, np. gdzie zapadają decyzje, jak powstaje odpowiedź z błędem i co ma mieć test. Wymaga tego `2-specyfikacja.md` rozdz. 14. Reguły są wypisane wprost, bo `docs/standards/` nie trafia do projektu.
- Konfiguracja: zmienne środowiskowe opisane tak, jak każe `standard_config.md`.
- Dane, jeśli część je przechowuje: gdzie leżą, co je kasuje i co się z nimi dzieje po ponownym wygenerowaniu projektu (`standard_database.md`).
- Testy i spis komend z makefile.

Część bez kodu aplikacji ma tylko te sekcje, które jej dotyczą. Kolejność i nagłówki bierze się z istniejącego packa, żeby README wszystkich części czytało się tak samo.

Osobny dokument powstaje wtedy, gdy rozwiązanie jest nieoczywiste, a jego wyjaśnienie rozsadziłoby README. Leży obok kodu, który opisuje, a README do niego odsyła.

## Docstringi

Każda nazwana funkcja i klasa ma docstring, także w testach (`2-specyfikacja.md` rozdz. 14). W języku, który nie ma docstringów, jest nim komentarz dokumentacyjny nad deklaracją.

- Zwykle wystarcza jedno krótkie zdanie po polsku, zakończone kropką, które po ludzku mówi, co to jest albo co robi.
- Docstring nie powtarza nazwy innymi słowami. Mówi to, czego nazwa nie mówi, np. co wraca przy braku wyniku albo po co funkcja istnieje.
- Dłuższy docstring ma sens tylko przy regule, której nie widać w nazwach i typach. Pierwsza linia jest wtedy podsumowaniem, a potem idzie kilka krótkich zdań.
- Docstring nie ma sekcji z listą parametrów i zwracanych wartości. Opisują je nazwy i typy.

Słabo:

```python
def get_user_by_id(user_id: int) -> User | None:
    """Funkcja get_user_by_id przyjmuje user_id i zwraca użytkownika."""
```

Dobrze:

```python
def get_user_by_id(user_id: int) -> User | None:
    """Zwraca użytkownika o podanym id albo None, gdy go nie ma."""
```

## Ton prozy

- Zdanie nazywa mechanizm wprost. Bez metafor, reklamy i puent.
- Powód jest przyczyną techniczną, a nie oceną. Zamiast tak jest lepiej: co się psuje, gdy zrobi się inaczej.
- Ogólnik zastępuje konkret: nazwa, warunek, liczba albo przykład.
- Przykład w dokumentacji jest prawdziwą komendą albo prawdziwym fragmentem kodu packa.

## Dokument opisuje stan obecny

Dokumentacja nie opowiada, jak było wcześniej i co zostało usunięte. Historia zmian jest w gicie, w `REVIEW.md` inicjatywy, a zmiany zakresu pracy w `docs/phase-1-docs/5-zmiany.md`.

Przy przepisywaniu istniejącego tekstu nie może zginąć żaden fakt: przed zmianą i po niej porównuje się nazwy, liczby i odwołania.

## Checklista

- Czy każda część ma README, a pack ma contribution do głównego README?
- Czy ścieżki, nazwy i komendy w obu plikach się zgadzają?
- Czy README części ma wszystkie sekcje, które jej dotyczą, w tym zasady kodu?
- Czy każda komenda z README została uruchomiona?
- Czy żaden link ani opis nie prowadzi do plików, których nie ma w wygenerowanym projekcie?
- Czy dokument opisuje stan obecny, bez śladów poprzednich wersji?
- Czy każda nazwana funkcja i klasa ma docstring, który mówi coś ponad jej nazwę i typy?
