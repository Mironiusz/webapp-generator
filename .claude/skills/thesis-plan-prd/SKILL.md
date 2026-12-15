---
name: thesis-plan-prd
description: Zamienia zamknięty shape w PRD, a potem w plan implementacji, w dwóch fazach rozdzielonych akceptacją użytkownika. PRD mówi co i dlaczego, bez decyzji technicznych. Plan mówi jak, z faktami sprawdzonymi w repozytorium i ze źródłem przy każdym. Drugi skill łańcucha thesis-plan-shape -> thesis-plan-prd -> thesis-plan-implement w repozytorium pracy inżynierskiej. Użyj na pliku SHAPE.md po zamknięciu wywiadu albo na samym SEED.md, gdy fakty są już sprawdzone (tryb skrócony).
---

# Od shape'a do PRD i planu

Cel: napisać `PRD.md` i `PLAN.md` w dwóch rozdzielonych fazach. Pisanie obu na raz zamraża decyzje techniczne, zanim wiadomo, co ma powstać.

Cały łańcuch opisuje `docs/standards/standard_agentic_workflow.md`. Numery rozdziałów poniżej odnoszą się do niego.

## Wznowienie

Nazwę inicjatywy odczytaj ze ścieżki pliku, na którym jesteś wołany. Jest `PRD.md`, a nie ma `PLAN.md`: przejdź do fazy B. Są oba: zapytaj, co ma się zmienić. Pliki w `plans_finished/` wymagają najpierw wznowienia inicjatywy na polecenie użytkownika (rozdz. 3).

## Regulator

Wartość `C:N` czytaj z nagłówka `SHAPE.md`, a w trybie skróconym z nagłówka `PLAN.md`. W fazie A zmienia głębokość pytań o zakres, w fazie B liczbę decyzji technicznych, o które pytasz. Progi są w rozdz. 2.4. Decyzję podjętą bez pytania oznacz w `## Decyzje` znacznikiem `[agent, C:N]`.

## Tryb skrócony

Gdy przyczyna problemu albo zestaw faktów są już sprawdzone i zapisane w repozytorium, pomiń shape i PRD i napisz `PLAN.md` od razu z `SEED.md`, krokami fazy B. Warunki i sposób zapisu kategorii ryzyka są w rozdz. 2.5. Powiedz na początku, że idziesz tym trybem. Gdy w trakcie okaże się, że któryś fakt nie jest potwierdzony, wróć do pełnej ścieżki.

## Faza A: PRD

1. Wczytaj `SEED.md` i `SHAPE.md`.
2. Jeśli shape ma pytanie `Block: yes`, zadaj je i dopisz odpowiedź do shape'a. Nie rozstrzygaj go domysłem.
3. Napisz `PRD.md`:

```text
# PRD: <tytuł zadania>

Stan dokumentu: YYYY-MM-DD

## Cel

## Problem i jego skutki

## Zakres

## Poza zakresem

## Wymagania funkcjonalne

## Kryteria akceptacji

## Reguły domenowe

## Zależności i wpływ na inne części

## Ryzyka i uwagi
```

PRD nie zawiera modeli danych, listy kolumn, migracji, ścieżek plików, nazw funkcji, wyboru bibliotek ani sekretów. To materiał do planu. Przy wymaganiu albo kryterium, które wynika ze specyfikacji, podaj jego identyfikator albo rozdział z `docs/phase-1-docs/`, zamiast je przepisywać.

4. Pokaż PRD i poczekaj na akceptację. Bez niej nie zaczynaj fazy B, chyba że użytkownik wprost polecił przejść dalej bez zatrzymania.

## Faza B: plan

5. Otwórz dokumenty wskazane dla tego zadania w `docs/standards/README.md`. Sprawdź w kodzie, w `docs/phase-1-docs/` i w oficjalnej dokumentacji frameworka wszystko, co PRD zakłada. Każde ustalenie zapisz w `## Fakty` ze źródłem: plik i linia, komenda z wynikiem, rozdział dokumentu albo adres strony dokumentacji z wersją. Ustalenie bez źródła nazwij założeniem.
6. Wypisz, czego zmiana dotyka pośrednio: pliki czytane przez generator (manifest, contributions, cele makefile, tokeny portów, usługi compose), kontrakt API, testy, dokumentację. Jeśli lista wychodzi poza zakres PRD albo poza katalog packa, zatrzymaj się i zapytaj. Poprawka u źródła jest wtedy wariantem rekomendowanym.
7. Wybierz miejsce zmiany według rozdz. 2.6 i zapisz je w `## Miejsce poprawki`. Przy nowym kodzie wpisz jedną linię `nie dotyczy: nowa funkcjonalność`.
8. Napisz `PLAN.md`:

```text
# Plan: <tytuł zadania>

Stan dokumentu: YYYY-MM-DD

## Cel

## Fakty

## Miejsce poprawki

## Decyzje

## Zakres zmian

## Kolejność wdrożenia

## Definition of Done

## Ryzyka

## Otwarte pytania

## Pliki uzupełniające
```

- Każdy krok w `## Zakres zmian` ma konkretne nazwy plików i funkcji oraz jednoznaczne wejście i wyjście.
- Decyzja, w której architektura albo natywny sposób frameworka wygrywa ze standardem, nazywa ten standard.
- W `## Definition of Done` każde kryterium z PRD ma komendę albo przebieg, który je sprawdza.
- Człowiekowi zostaw tylko to, czego agent nie może zrobić: commit, instalację aplikacji, zmianę ustawień systemu. Zbierz te kroki na końcu `## Kolejność wdrożenia`.

9. Jeśli sprawdzenie z kroku 5 obala założenie z PRD, wróć do fazy A. PRD jest uzgodnieniem, więc nie obchodź go po cichu w planie.
10. Skończ, gdy plan nie ma TODO ani otwartych pytań. Pokaż go i poproś o akceptację. Ta bramka obowiązuje zawsze, także przy poleceniu przejścia bez zatrzymania. Przy prośbie wymień na początku decyzje oznaczone kategorią ryzyka. Po akceptacji uzupełnij `PROMPTS.md` skillem `thesis-prompts` i powiedz, że można wołać `thesis-plan-implement`.
