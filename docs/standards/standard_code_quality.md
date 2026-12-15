# Standard jakości kodu

Stan dokumentu: 2026-12-15

## Po co ten dokument

Mówi, jakie sprawdzenia przechodzi kod packa i czego nie wolno zrobić, żeby je przejść. Zielony wynik narzędzia coś znaczy tylko wtedy, gdy nikt po cichu nie poluzował reguł.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii. Które to packi, mówi `docs/standards/README.md`. Narzędzia konkretnego packa wybiera jego plan, a opisuje README części.

Czego tu nie ma:

- długość linii, cudzysłowy i znaki zakazane - to `standard_formatting.md`,
- styl docstringów i README - to `standard_documentation.md`,
- podział kodu i dobór bibliotek - to `standard_architecture.md`,
- czego szukają skany bezpieczeństwa i podatności - to `standard_security.md`,
- testy - to `standard_tests.md`.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`.

## Te same komendy w każdym packu

Makefile w katalogu części ma w każdym packu te same cele. Kto zna jeden pack, umie sprawdzić drugi, a review nie musi pamiętać nazw narzędzi.

| Cel         | Co sprawdza                        |
| ----------- | ---------------------------------- |
| `lint`      | błędy, styl i formatowanie         |
| `typecheck` | typy                               |
| `deps`      | zgodność zależności z importami    |
| `deadcode`  | nieużywany kod                     |
| `security`  | niebezpieczne konstrukcje w kodzie |
| `audit`     | znane podatności zależności        |

- `make check` odpala `lint`, `typecheck` i `deps`. Jest szybki, więc przechodzi po każdym kroku planu.
- `make full-check` dokłada `deadcode`, `security`, `audit` i `test`. Musi przejść przed review.
- `make format` poprawia to, co narzędzia umieją poprawić same.

Narzędzie dla każdego celu ustala plan. Jeśli inny pack w tym samym języku ma już narzędzie dla danego celu, nowy pack używa tego samego.

Cele `test`, `test-integration` i `happy-path` wynikają z `4-architektura.md` rozdz. 13.4. Jeśli technologia nie ma sensownego narzędzia dla któregoś celu, plan pomija ten cel i podaje powód.

Wersje narzędzi są przypięte w pliku zależności packa, żeby ten sam kod dawał zawsze ten sam wynik.

## Konfiguracja narzędzi

Źródłem prawdy o regułach jest konfiguracja w packu, dlatego ten dokument nie przepisuje ich listy.

Nowy pack startuje od konfiguracji istniejącego packa w tym samym języku. Jeśli takiego nie ma, startuje od konfiguracji zalecanej przez framework.

Zaostrzyć konfigurację wolno zawsze. Poluzowanie, czyli usunięcie reguły, wykluczenie pliku, wyższy próg albo nowa nazwa na liście pomijanych, wymaga powodu w `## Decyzje` planu. Gdy potrzeba wyjdzie dopiero przy implementacji, agent pyta i zapisuje odpowiedź w `REVIEW.md`.

## Bez wyciszeń w kodzie

Kod nie zawiera komentarzy, które wyłączają narzędzie dla linii, bloku albo pliku, np. `noqa`, `type: ignore`, `eslint-disable` i `@ts-ignore`. Zakaz dotyczy każdego narzędzia z makefile, także pokrycia testami. Zgłoszenie narzędzia poprawia się w kodzie.

Fałszywy alarm trafia do konfiguracji packa, na zasadach z poprzedniej sekcji. Tam widać wszystkie wyjątki w jednym miejscu, a wyciszenie przy linii ginie w pliku i zostaje po zmianie, która usunęła jego powód.

## Typy

Kod ma pełne adnotacje i przechodzi sprawdzanie w trybie strict. Typ, który wyłącza sprawdzanie, np. `Any`, i rzutowanie typu są dopuszczalne tylko tam, gdzie wymusza je framework albo biblioteka. W pozostałych miejscach ukrywają błąd, który sprawdzanie typów miało złapać.

## Komentarze

Kod nie ma komentarzy linijkowych (`2-specyfikacja.md` rozdz. 14). To, czego nie widać w nazwach i typach, mówi docstring. Fragment, który bez komentarza jest niezrozumiały, dzieli się na nazwane funkcje.

Wyjątkiem są komentarze, które framework sam wstawia do generowanych plików, np. do migracji.

## Złożoność

Złożoność cyklomatyczna funkcji nie przekracza 10. Pilnuje tego reguła lintera włączona w konfiguracji packa.

Funkcję powyżej progu dzieli się na nazwane kroki. Progu nie podnosi się dla jednego przypadku.

## Martwy kod i zależności

Pack nie ma nieużywanych funkcji, zmiennych ani importów. Skan obejmuje kod aplikacji bez testów, bo funkcja używana tylko w teście jest dla aplikacji martwa.

Na listę pomijanych trafiają wyłącznie nazwy, które czyta framework, i punkty rozszerzenia opisane w README packa.

Zależności z pliku packa odpowiadają importom w kodzie. Biblioteka importowana, ale niezadeklarowana, działa tylko dopóty, dopóki przyciąga ją inna paczka. Narzędzia deweloperskie są oddzielone od zależności aplikacji.

## Checklista

- Czy makefile packa ma wszystkie cele z tabeli, a `make full-check` przechodzi?
- Czy każde poluzowanie konfiguracji ma zapisany powód?
- Czy w kodzie nie ma wyciszeń narzędzi?
- Czy typy wyłączające sprawdzanie i rzutowania są tylko tam, gdzie wymusza je framework albo biblioteka?
- Czy w kodzie nie ma komentarzy linijkowych poza wstawionymi przez framework?
- Czy próg złożoności wynosi 10 i żadna funkcja go nie przekracza?
- Czy lista pomijanych nazw zawiera tylko to, co czyta framework, i opisane punkty rozszerzenia?
