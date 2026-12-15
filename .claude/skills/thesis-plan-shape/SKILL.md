---
name: thesis-plan-shape
description: Zamienia surowe zgłoszenie (seed) w doprecyzowany zakres (shape) przez wywiad z użytkownikiem. Zapisuje seed dosłownie w niemodyfikowalnym pliku, a odpowiedzi z wywiadu w SHAPE.md, razem z otwartymi pytaniami oznaczonymi kategorią ryzyka blokującego. Pierwszy skill łańcucha thesis-plan-shape -> thesis-plan-prd -> thesis-plan-implement w repozytorium pracy inżynierskiej. Użyj na początku nowego zadania przy template packu Nuxta albo Django.
---

# Od seeda do shape'a

Cel: zbudować `SHAPE.md` na bazie surowego zgłoszenia, prowadząc wywiad, który wyłapuje niejasności, zanim powstanie PRD.

Cały łańcuch opisuje `docs/standards/standard_agentic_workflow.md`. Numery rozdziałów poniżej odnoszą się do niego.

## Nazwa i wznowienie

Nazwą zadania jest katalog `plans/<INICJATYWA>/`. Jeśli użytkownik jej nie podał, zaproponuj ją i poczekaj na potwierdzenie. Przed potwierdzeniem nie twórz niczego na dysku.

Sprawdź `plans/` i `plans_finished/`:

- `plans/<INICJATYWA>/SHAPE.md` istnieje: to wznowienie, wczytaj seed i shape i przejdź do wywiadu,
- nazwa jest w `plans_finished/`: zapytaj, czy to wznowienie tej samej pracy, czy nowy zakres pod nową nazwą (rozdz. 3).

## Seed

Istniejącego `SEED.md` nigdy nie nadpisuj, tylko go wczytaj. Użytkownik mógł napisać go sam, w dowolnym układzie, i to wystarcza. Pusty plik to powód do pytania.

Jeśli seeda nie ma, zapisz go przed pierwszym pytaniem. Treść dosłowna stoi w bloku `text`, bo poza nim `make format` by ją zmienił:

````text
# Seed: <jednozdaniowy tytuł>

Źródło: <rozmowa | notatka | pozycja z BACKLOG.md>
Data: YYYY-MM-DD

## Treść dosłowna

```text
<dokładnie to, co napisał użytkownik, bez redakcji i poprawiania literówek>
```
````

Po zapisaniu plik jest niemodyfikowalny. Zmiana zakresu idzie do `SHAPE.md`.

## Regulator szczegółowości

Liczba `C:N` z zakresu 0-100 w seedzie mówi, ile decyzji użytkownik chce podjąć sam: niżej mniej pytań, wyżej więcej. Brak znaczy 80. Przepisz wartość do nagłówka `SHAPE.md` i dalej czytaj ją stamtąd. Progi są w rozdz. 2.4. Pozycję rozstrzygniętą bez pytania oznacz w jej miejscu `[agent, C:N]`.

## Zanim zapytasz

Sprawdź, czy odpowiedzi nie ma w `docs/phase-1-docs/`, w `docs/standards/`, w kodzie albo w `agent_docs/memory/`. Znalezioną odpowiedź zapisz w shapie ze źródłem, zamiast o nią pytać.

Pytanie pada mimo znalezionej odpowiedzi, gdy:

- dwa źródła mówią co innego,
- temat jest wpisany w `docs/standards/README.md`, sekcja Granice nierozstrzygnięte,
- odpowiedź stoi tylko w artefakcie zamkniętej inicjatywy,
- po napisaniu dokumentu zaszło konkretne zdarzenie, które mogło go unieważnić.

Powiedz wtedy, który z tych powodów je wywołał.

## Szkielet `SHAPE.md`

```text
# Shape: <tytuł zadania>

Stan dokumentu: YYYY-MM-DD, wywiad w toku | wywiad zamknięty
Regulator: C:N

## Problem

## Odbiorca i wyzwalacz

## Stan obecny

## Przyczyna źródłowa i historia łatek

## Najmniejszy sensowny zakres

## Poza zakresem

## Wymagania funkcjonalne

## Scenariusze: wejście, przebieg, oczekiwany stan na końcu

## Podważenie własnych założeń

## Reguły domenowe albo jawne TODO

## Uwagi o danych, wydajności i bezpieczeństwie

## Otwarte pytania
```

Na starcie wypełnij tylko to, co wynika wprost z seeda.

- Odbiorca to w tym repozytorium dwie różne osoby: ktoś, kto uruchamia generator, i ktoś, kto rozwija wygenerowany projekt. Napisz, której dotyczy zmiana.
- `## Przyczyna źródłowa i historia łatek` jest obowiązkowa, gdy zgłoszenie opisuje zły wynik istniejącego kodu (rozdz. 2.6). Przy nowym kodzie wpisz `nie dotyczy: nowa funkcjonalność`.
- `## Podważenie własnych założeń` nie może zostać puste. Zapisz pytania, które zadałeś sobie o własne rozumienie problemu, i to, co z nich wyszło.
- Shape jest nietechniczny. Wybór biblioteki, struktury katalogów albo funkcji należy do planu.

## Wywiad

Zadawaj jedno pytanie na raz. Niezależne pytania zamknięte wolno połączyć w jednym `AskUserQuestion`, do czterech na raz. Po każdej odpowiedzi dopisz krótką notatkę do właściwej sekcji, usuń pytanie z `## Otwarte pytania` i zapisz plik, żeby wywiad dało się przerwać w każdej chwili.

Pytanie, które dotyka jednej z dziewięciu kategorii ryzyka blokującego, oznacz:

```text
1. <pytanie> `Block: yes` (kategoria: <nazwa>)
2. <pytanie> `Block: no`
```

Kategorie: kontrakt HTTP API, kontrakt danych i migracje, token i sesja użytkownika, walidacja po obu stronach, sekrety i pliki środowiskowe, format template packa, wyjście poza pack, zależności i wersje, dane osobowe i hasła. Opis i sposób sprawdzenia każdej są w rozdz. 2.3. Pytania blokujące muszą być rozstrzygnięte przed PRD.

Jak pytać:

- o zachowanie pytaj na konkretnym przebiegu, od trzech do sześciu kroków ze stanem po każdym, a nie na nazwach mechanizmów,
- skutek podawaj liczbą albo przykładem, nie przymiotnikiem,
- gdy pytanie odwołuje się do pliku, przytocz jego fragment, bo sama ścieżka nie wystarcza,
- odpowiedź, którą da się sprawdzić w kodzie, sprawdź przed zapisaniem i pokaż wynik,
- niejednoznaczną odpowiedź dopytaj wariantami, zamiast wybierać wariant za użytkownika.

Gdy odpowiedź wycina coś z zakresu, usuń to z wymagań, przenumeruj listę i opisz powód w `## Poza zakresem`. Potem sprawdź, czy każda pozycja z seeda nadal jest albo w zakresie, albo w `## Poza zakresem`.

## Zakończenie

Skończ, gdy wszystkie sekcje są wypełnione i nie ma pytania `Block: yes`. Zmień stan na `wywiad zamknięty`, uzupełnij `PROMPTS.md` skillem `thesis-prompts` i powiedz, że można wołać `thesis-plan-prd`. Sam go nie wołaj, chyba że użytkownik wprost polecił przejść dalej bez zatrzymania.
