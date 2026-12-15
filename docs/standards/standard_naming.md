# Standard nazw

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, skąd biorą się nazwy w packu i jak nazywać to, czego nie narzuca nic innego. Nazwa jest pierwszą rzeczą, po której ktoś szuka kodu w cudzym projekcie, a wygenerowany projekt jest dla jego właściciela właśnie cudzy.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii. Które to packi, mówi `docs/standards/README.md`. Konwencje konkretnego frameworka, z których pack korzysta, opisuje plan packa i README części.

Czego tu nie ma:

- gdzie w kodzie stoi dana odpowiedzialność - to `standard_architecture.md`,
- nazwy artefaktów inicjatywy i skilli - to `standard_agentic_workflow.md`.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`. Nazwy z kontraktu i z architektury nie podlegają odstępstwu, bo czyta je generator, testy kontraktu albo druga część projektu.

## Skąd bierze się nazwa

| Co się nazywa                                | Skąd nazwa                                                             |
| -------------------------------------------- | ---------------------------------------------------------------------- |
| ścieżki, pola i wartości w API               | dosłownie z `2-specyfikacja.md` rozdz. 10                              |
| usługi części projektu w compose             | `frontend`, `backend` i `database` (`4-architektura.md` rozdz. 13.7.2) |
| zmienne z portami                            | `<CZĘŚĆ>_PORT` (`4-architektura.md` rozdz. 14.5)                       |
| pozostałe zmienne środowiskowe               | `standard_config.md`                                                   |
| cele w makefile                              | `standard_code_quality.md`                                             |
| tabele, kolumny i indeksy                    | `standard_database.md`                                                 |
| katalogi, pliki, klasy, funkcje i komponenty | konwencja języka i frameworka, z której korzysta jego dokumentacja     |

Nazwy z konwencji frameworka nie zmienia się na własną. Framework często szuka plików po nazwie, a osoba, która go zna, szuka ich właśnie po niej.

Pola z kontraktu mają w kodzie tę samą pisownię co w API, np. `access_token` i `is_active`, także w języku, który zwykle pisze nazwy inaczej. Tłumaczenie pisowni byłoby dodatkową warstwą, w której łatwo zgubić pole.

## Pisownia

| Co                              | Python                   | TypeScript                         |
| ------------------------------- | ------------------------ | ---------------------------------- |
| zmienna, parametr, funkcja      | `user_email`             | `userEmail`                        |
| klasa i typ                     | `UserProfile`            | `UserProfile`, bez przedrostka `I` |
| stała z wartością wpisaną w kod | `MAX_LENGTH`             | `MAX_LENGTH`                       |
| klasa błędu                     | `InvalidTokenError`      | `InvalidTokenError`                |
| element wewnętrzny modułu       | `_parse_token`           | bez `export`, zwykła nazwa         |
| plik z kodem                    | `access_token.py`        | `accessToken.ts`                   |
| plik z testem                   | `test_access_token.py`   | `accessToken.test.ts`              |
| nazwa testu                     | `test_rejects_bad_token` | `'rejects bad token'`              |

Gdy framework ma własną pisownię, np. nazw plików albo komponentów, wygrywa framework. Pack w innym języku bierze pisownię z konwencji tego języka.

Pole obiektu z API zostaje w pisowni z kontraktu, a zmienna, do której trafia jego wartość, ma pisownię języka.

## Język

- Identyfikatory są po angielsku: pliki, klasy, funkcje, zmienne i testy. Stoją obok nazw z bibliotek, które i tak są angielskie, a nie odmieniają się przez przypadki, więc łatwiej je znaleźć.
- Nazwa testu jest po angielsku także wtedy, gdy jest zwykłym napisem, a nie nazwą funkcji.
- Docstringi, wpisy w logu i dokumentacja są po polsku.
- `detail` w odpowiedzi API jest po angielsku, dokładnie jak w kontrakcie.

## Nazwa mówi, co to jest

- To samo pojęcie ma w całym packu jedną nazwę, taką jak w kontrakcie. Użytkownik jest wszędzie `user`, a nie raz `user`, raz `account`.
- Funkcja ma w nazwie czasownik, a ta sama czynność wszędzie ten sam. Odczyt użytkownika to nie raz `get`, a raz `fetch`. Przedrostek narzucony przez framework ma pierwszeństwo.
- Nazwa nie ukrywa skutku. Funkcja, która coś zapisuje, nie nazywa się jak odczyt albo sprawdzenie.
- Funkcja, której nazwa potrzebuje słowa `and`, zwykle robi dwie rzeczy i nadaje się do podziału.
- Wartość logiczna brzmi jak pytanie, np. `is_active` albo `isLoading`.
- Liczba z jednostką ma ją w nazwie, np. `timeout_seconds`.
- Skróty są tylko powszechnie znane, np. `id`, `url` albo `db`.
- Nazwa testu mówi, jaka sytuacja jest sprawdzana i co ma się stać, np. że logowanie odrzuca nieaktywnego użytkownika.

Nazwy, które pasują do wszystkiego, są zakazane: `utils`, `helpers`, `common`, `misc`, `manager`, `process_data`. Plik o takiej nazwie zbiera wszystko, co nie miało miejsca. Katalog `utils` jest w porządku, jeśli przewiduje go framework, ale pliki w nim mają nazwy od tematu.

## Pliki na różnych systemach

Wielkość liter w importach i ścieżkach zgadza się z nazwą pliku. Windows i macOS zwykle wybaczają różnicę, a kontener z Linuksem nie, więc błąd wychodzi dopiero przy budowaniu obrazu. Z tego samego powodu dwie nazwy w jednym katalogu nie różnią się samą wielkością liter.

## Nazwy w Dockerze i w generatorze

- Dwa packi nie mogą zdefiniować w compose tej samej usługi, wolumenu ani sieci, bo generator kończy się wtedy błędem (`4-architektura.md` rozdz. 14.3). Nazwa pomocnicza zaczyna się więc od nazwy części, np. `backend-data`.
- Budowany obraz nie ma stałej nazwy, bo kolidowałaby między projektami (`4-architektura.md` rozdz. 8.3). Z tego samego powodu nie ma jej kontener.
- Katalog packa ma nazwę `<część>_<technologie>`, małymi literami i z podkreśleniami. Jest ona identyfikatorem packa w konfiguracji użytkownika, więc jej zmiana psuje istniejące konfiguracje.

## Checklista

- Czy pola z API mają w kodzie dokładnie taką pisownię jak w kontrakcie?
- Czy pisownia nazw jest zgodna z tabelą, a nazwy plików i katalogów z konwencją frameworka?
- Czy identyfikatory i nazwy testów są po angielsku, a docstringi i logi po polsku?
- Czy to samo pojęcie i ta sama czynność mają w całym packu jedną nazwę?
- Czy żadna nazwa nie ukrywa zapisu ani nie pasuje do wszystkiego?
- Czy wielkość liter w importach zgadza się z nazwami plików?
- Czy nazwy pomocnicze w compose zaczynają się od nazwy części, a obrazy i kontenery nie mają stałych nazw?
