# PRD: standard implementacji packa Nuxta

Stan dokumentu: 2026-12-15

## Cel

Agent, który będzie pisał pack frontendu, ma dostać jeden dokument z decyzjami, których nie ma w specyfikacji: z czego pack jest zbudowany, jak jest ułożony i jak zachowuje się w sytuacjach, których specyfikacja nie opisuje. Po tej inicjatywie implementację da się zaplanować bez kolejnego wywiadu o podstawy, a pack deklaruje wersje, które da się ze sobą uruchomić.

## Problem i jego skutki

Dokumenty fazy 1 mówią, co frontend ma robić, a nie mówią, czym i jak. Bez tego:

- agent wybiera narzędzia i układ kodu sam, w trakcie pisania, więc widzę te decyzje dopiero w gotowym kodzie,
- dwie inicjatywy przy tym samym packu mogą wybrać co innego,
- pack deklaruje wersję języka, z którą według dokumentacji frameworka nie działa sprawdzanie typów,
- frontend w kontenerze nie dostanie adresu backendu, bo jego usługa nie wczytuje pliku, w którym ten adres będzie.

## Zakres

1. Dokument z regułami implementacji packa frontendu, trzymany w packu.
2. Poprawienie wersji, które pack deklaruje.
3. Przekazanie adresu backendu do kontenera frontendu: pliki środowiskowe części i ich wczytanie w usłudze.
4. Sprawdzenie założeń o narzędziach na próbnym projekcie poza repozytorium. Lista założeń jest w `SHAPE.md`, w sekcji Reguły domenowe albo jawne TODO.
5. Gotowe zdania do dokumentów fazy 1 i opis zmian w generatorze, które wprowadzam sam.
6. Usunięcie z mapy standardów dwóch punktów, które ta inicjatywa rozstrzyga.

## Poza zakresem

- Kod aplikacji frontendu, jej obraz, makefile, testy i README. Powstaną w następnej inicjatywie.
- Healthcheck i usługi testowe w konfiguracji Dockera. Zależą od kodu, którego jeszcze nie ma.
- Zmiany w generatorze, kontraktach i dokumentach fazy 1. Agent je opisuje, a wprowadzam je ja.
- Nowe reguły w standardach repozytorium.
- Docelowy wygląd ekranów. Dopracują go późniejsze inicjatywy.
- Renderowanie po stronie serwera i testy w przeglądarce. Powody są w `SHAPE.md`.

## Wymagania funkcjonalne

### Treść dokumentu

- W-1. Dokument zawiera każdą decyzję z sekcji Wymagania funkcjonalne w `SHAPE.md`, zapisaną jako regułę, którą da się zastosować bez dopytywania.
- W-2. Każda pozycja z `2-specyfikacja.md` rozdz. 9.1 ma w dokumencie regułę, która mówi, jak powstaje, albo odwołanie do miejsca, które to mówi.
- W-3. Dokument opisuje zachowanie aplikacji w sytuacjach, których specyfikacja nie rozstrzyga: wygasła sesja, wyłączone konto, brak odpowiedzi backendu, odrzucone dane i koniec rejestracji. Przy każdej podaje, co widzi użytkownik i co dzieje się z tokenem.
- W-4. Dokument podaje dokładne wersje narzędzi i mówi, które polecenie developerskie czym jest wykonywane.
- W-5. Dokument pokazuje, jakie pliki dokłada nowa funkcja i gdzie one leżą, na jednym przykładzie.
- W-6. Dokument mówi, jakie są rodzaje testów, co sprawdza każdy z nich i czego żaden nie wykryje.

### Wiarygodność dokumentu

- W-7. Twierdzenie o narzędziu ma źródło: stronę dokumentacji albo wynik przebiegu z datą i wersją.
- W-8. Założenie, którego przebieg nie potwierdził, nie trafia do dokumentu jako reguła. Jeśli obala decyzję z wywiadu, wraca do mnie jako pytanie.
- W-9. Dokument nie przepisuje specyfikacji ani standardów, tylko do nich odsyła. Odstępstwo od standardu nazywa ten standard i podaje powód.

### Życie dokumentu

- W-10. Dokument mówi, kto i kiedy go czyta oraz kiedy się go zmienia: następna inicjatywa przy tym packu czyta go na początku, a gdy zmienia regułę, poprawia też dokument.
- W-11. Dokument nie trafia do wygenerowanego projektu.

### Pack

- W-12. Pack deklaruje wersje frameworka i języka zgodne z dokumentem.
- W-13. Po wygenerowaniu projektu część frontendu ma plik środowiskowy z adresem backendu na porcie z konfiguracji, a usługa frontendu ten plik wczytuje.

### Zmiany po mojej stronie

- W-14. Dla każdej zmiany poza packiem dostaję gotowe zdanie albo opis zmiany, miejsce, w które trafia, i powód.

## Kryteria akceptacji

- K-1 (W-1). Lista decyzji z `SHAPE.md` porównana z dokumentem punkt po punkcie nie ma braków ani różnic w treści.
- K-2 (W-2). Każda z 11 pozycji z `2-specyfikacja.md` rozdz. 9.1 ma wskazane miejsce w dokumencie.
- K-3 (W-1, W-3, W-5, W-6). Agent w świeżym kontekście, który ma tylko dokument, standardy i dokumenty fazy 1, odpowiada na pytania przygotowane przed napisaniem dokumentu. Pytania dotyczą m.in. miejsca pliku nowej funkcji, zachowania po wygaśnięciu sesji i tego, czym uruchomić testy. Każda odpowiedź zgadza się z `SHAPE.md` i wskazuje regułę, z której wynika.
- K-4 (W-4, W-7). Każda wersja z dokumentu istnieje w rejestrze paczek, a próbny projekt z tymi wersjami instaluje się i przechodzi sprawdzenie stylu, typów i budowanie.
- K-5 (W-7, W-8). Każde założenie z listy w `SHAPE.md` ma wynik przebiegu: potwierdzone albo obalone, z wersjami i datą.
- K-6 (W-9). Dokument nie jest sprzeczny ze specyfikacją, kryteriami akceptacyjnymi, architekturą ani standardami, a każde odstępstwo od standardu jest nazwane.
- K-7 (W-11, W-12, W-13). Generator wczytuje pack bez błędu. W wygenerowanych plikach frontend ma adres backendu z portem z konfiguracji, bez niepodmienionych tokenów, dokumentu w nich nie ma, a konfiguracja Dockera przechodzi sprawdzenie składni.
- K-8 (W-13). Dotychczasowe testy generatora przechodzą bez zmian.
- K-9 (W-14). Każda zmiana po mojej stronie wymieniona w `SHAPE.md` ma gotowe zdanie albo opis. Agent nie zmienił żadnego pliku z tej listy.
- K-10 (zakres). W repozytorium nie ma kodu aplikacji frontendu ani śladu po próbnym projekcie.
- K-11 (zakres). Mapa standardów nie wymienia już dwóch rozstrzygniętych spraw, a inne reguły w standardach są bez zmian.

## Reguły domenowe

- Kontrakt API, reguły pól i treści błędów są w `2-specyfikacja.md` rozdz. 10. Dokument ich nie zmienia i nie przepisuje.
- Dokument może wymagać od packa więcej niż kryteria akceptacyjne, ale nie mniej: KA-TEST-02, KA-TEST-04, KA-TEST-06 i KA-COMM-01 muszą dać się spełnić przez pack napisany według niego.
- Pack pozostaje niezależny od wybranego backendu (`4-architektura.md` rozdz. 4.1, KA-EXT-02 i KA-EXT-03).

## Zależności i wpływ na inne części

- Następna inicjatywa, czyli implementacja packa, zaczyna się od tego dokumentu i nie ma sensu przed jego akceptacją.
- Test happy path packa opiera się na wspólnym porcie backendu w sieci kontenerów. Każdy przyszły backend, w tym pack Django, będzie musiał tę regułę spełnić.
- Testy integracyjne wejdą do weryfikacji dopiero, gdy dopiszę ich uruchomienie w generatorze. Do tego czasu pack może je mieć, ale nikt ich nie odpali automatycznie.
- Dopóki pack nie ma kodu, projekt z tym frontendem się nie zbuduje. Ta inicjatywa tego nie zmienia.

## Ryzyka i uwagi

- Próbny projekt wymaga pobrania paczek z npm na mój komputer. Rozmiaru nikt nie zmierzył.
- Przebieg może obalić decyzję z wywiadu. Najdroższy przypadek to brak adresu backendu w serwowanej stronie, bo na nim opiera się część testu happy path. Wtedy ta część wymaga nowej decyzji.
- Wersje narzędzi są z 2026-12-15. Im później zacznie się implementacja, tym więcej z nich będzie nieaktualnych, więc przed startem trzeba je sprawdzić ponownie.
- Token w pamięci przeglądarki może odczytać cudzy skrypt uruchomiony na stronie. Ryzyko jest zaakceptowane i opisane w `SHAPE.md`.
- Dokument jest długi z natury, bo zbiera kilkadziesiąt decyzji. Ogranicza to W-9: wszystko, co jest już w standardach, zostaje tylko tam.
