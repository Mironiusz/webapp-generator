# Standard formatowania

Stan dokumentu: 2026-12-15

## Po co ten dokument

Ustala jeden kształt dla rzeczy, które nie zmieniają zachowania programu, a kosztują uwagę przy review: długości linii, cudzysłowów, tabel i znaków. Większość robi narzędzie, więc ręcznie pilnuje się tylko reszty.

## Zakres i granice

Obowiązuje w każdym packu objętym standardami, niezależnie od technologii, oraz w dokumentach agentowych. Które to packi, mówi `docs/standards/README.md`.

Czego tu nie ma:

- komentarze w kodzie - to `standard_code_quality.md`,
- treść docstringów i README - to `standard_documentation.md`,
- nazwy - to `standard_naming.md`,
- wybór formatera i jego konfiguracja - to plan packa.

## Reguła odstępstwa

Obowiązuje reguła z `docs/standards/README.md`. Tam, gdzie formatuje narzędzie, dostosowanie polega na jego uruchomieniu.

## Kod

- Każdy język programowania w packu ma jeden formater, ustawiony w konfiguracji części. `make format` poprawia pliki, a `make lint` je sprawdza. Dwa narzędzia formatujące ten sam plik cofają sobie nawzajem zmiany.
- Linia ma najwyżej 200 znaków, a pliki mają końce linii LF. Resztę, np. cudzysłowy i wcięcia, ustalają domyślne ustawienia formatera, bo tak wygląda kod w innych projektach w tej technologii.
- Wywołanie, które mieści się w limicie, stoi w jednej linii. Dłuższe ma każdy parametr w osobnej linii. Formater robi to sam, więc nie łamie się linii na zapas.
- Formater zwykle nie łamie długich napisów i docstringów. Ich długość sprawdza linter, jeśli ma taką regułę.
- Wyłączenie formatera dla fragmentu kodu wymaga powodu w planie.

## Markdown

Pliki `.md` formatuje prettier z ustawieniami z `.prettierrc`: LF, szerokość 200 znaków, bez zawijania prozy. W katalogu głównym repozytorium sprawdza to `make lint`, a poprawia `make format`.

`.prettierignore` pomija `template_packs/` i `plans_finished/`, więc markdown packa sprawdza się osobno:

```text
npx --no-install prettier --check --ignore-path .gitignore "template_packs/<pack>/**/*.md"
```

Nazwa techniczna z podkreśleniami stoi w backtickach. Bez nich prettier czyta podkreślenia jako znaczniki i zapisuje `__init__` jako `**init**`.

Tekst dosłowny, np. seed albo prompt, stoi w bloku `text`. Poza blokiem `make format` zmieniłby w nim listy, numerację i podkreślenia.

## Tabele

Tabela zestawia krótkie, równoległe fakty. Komórka to fraza albo jedno krótkie zdanie. Prettier wyrównuje kolumnę do najdłuższej komórki, więc jedna rozwlekła komórka rozciąga całą tabelę. Gdy wiersze potrzebują uzasadnień, lepsza jest lista albo nagłówki.

## Wyróżnienia i cudzysłowy

- Proza nie ma pogrubień, ani w zdaniu, ani jako etykieta na początku akapitu lub punktu. Osobna część dokumentu dostaje nagłówek, a najważniejsza rzecz stoi na początku.
- Cudzysłów w prozie oznacza dosłowny cytat albo nazwę. Nie służy do podkreślania.

## Znaki zakazane

Kod i dokumentacja nie zawierają znaków z tabeli ani emotek. Część to typografia wstawiana przez czat, część wygląda jak zwykłe znaki, ale nimi nie jest, więc psuje wyszukiwanie i kompilację. Tabela podaje punkt kodowy zamiast samego znaku.

| Znak                           | Punkt kodowy           | Zamiast niego     |
| ------------------------------ | ---------------------- | ----------------- |
| myślnik długi, półpauza, minus | U+2014, U+2013, U+2212 | `-`               |
| cudzysłowy drukarskie          | U+201C, U+201D, U+201E | `"`               |
| apostrofy drukarskie           | U+2018, U+2019, U+02BC | `'`               |
| wielokropek                    | U+2026                 | `...`             |
| strzałki                       | U+2192, U+2190, U+2194 | `->`, `<-`, `<->` |
| znak mnożenia                  | U+00D7                 | `x` albo `*`      |
| kropka środkowa                | U+00B7                 | `-` albo kropka   |
| cyrylickie a                   | U+0430                 | łacińskie `a`     |
| grecki znak zapytania          | U+037E                 | `;`               |
| ukośnik dzielenia              | U+2215                 | `/`               |

Wyjątkiem jest tekst dosłowny: seed, prompt i dane testowe, które sprawdzają obsługę takich znaków.

Linter łapie najwyżej część tych znaków, a w markdownie żadnego. Wszystkie znajduje ta komenda, odpalona w katalogu głównym repozytorium. Brak wyniku znaczy, że jest czysto:

```text
git grep -nIP --untracked "[\x{2010}-\x{2027}\x{2190}-\x{21FF}\x{2212}\x{2215}\x{00D7}\x{00B7}\x{02BC}\x{037E}\x{0400}-\x{04FF}\x{2600}-\x{27BF}\x{1F300}-\x{1FAFF}]" -- <katalogi ze zmianami>
```

## Checklista

- Czy każdy język programowania w packu ma jeden formater, a `make lint` przechodzi w katalogu części?
- Czy markdown przechodzi przez prettiera, także ten w packu?
- Czy napisy i docstringi mieszczą się w limicie 200 znaków?
- Czy nazwy z podkreśleniami są w backtickach, a tekst dosłowny w bloku `text`?
- Czy komórki tabel są krótkie?
- Czy proza nie ma pogrubień ani cudzysłowów dla podkreślenia?
- Czy komenda szukająca znaków zakazanych nic nie zwraca poza tekstem dosłownym?
