---
name: thesis-plan-implement
description: Implementuje zaakceptowany PLAN.md inicjatywy w repozytorium pracy inżynierskiej. Przed startem sprawdza, czy plan jest kompletny i czy jego fakty są nadal prawdziwe, braki uzupełnia pytaniem do użytkownika, przebieg zapisuje w REVIEW.md, a na końcu sam wywołuje thesis-dod-review i aktualizuje PROMPTS.md. Trzeci skill łańcucha thesis-plan-shape -> thesis-plan-prd -> thesis-plan-implement. Użyj, gdy użytkownik chce zrealizować zaakceptowany plan.
---

# Wykonanie planu

Cel: zaimplementować dokładnie to, co jest w zaakceptowanym `PLAN.md`, bez zgadywania tego, czego plan nie precyzuje.

Cały łańcuch opisuje `docs/standards/standard_agentic_workflow.md`. Numery rozdziałów poniżej odnoszą się do niego.

## Warunek startu

Nie zmieniaj żadnego pliku kodu przed akceptacją `PLAN.md`. Wywołanie tego skilla przez użytkownika na planie jest akceptacją. Plan z `plans_finished/` wymaga najpierw wznowienia inicjatywy (rozdz. 3).

## Przebieg

1. Wczytaj plan i pliki, na które wskazuje. Otwórz dokumenty wskazane dla tego zadania w `docs/standards/README.md`.
2. Sprawdź plan, zanim napiszesz kod:
   - każdy krok ma konkretne nazwy oraz jednoznaczne wejście i wyjście,
   - nie ma TODO ani otwartych pytań, a `SHAPE.md` nie ma pytania `Block: yes`,
   - `## Miejsce poprawki` jest wypełnione,
   - fakty są nadal prawdziwe: porównaj pliki zmienione od daty planu z plikami, które plan cytuje, i sprawdź treść w miejscach, na które wskazuje. Nieaktualny fakt popraw w planie przed startem i powiedz o tym.
3. Przy braku przerwij i zapytaj, po jednym pytaniu na raz. Odpowiedź dopisz do właściwej sekcji planu. Ile braków rozstrzygasz sam, ustala regulator z nagłówka `SHAPE.md`, a w trybie skróconym `PLAN.md` (rozdz. 2.4). Kategorii ryzyka blokującego i nieznanego kontraktu nie rozstrzygasz sam przy żadnej wartości.
4. Implementuj krok po kroku, w kolejności z planu. Zmianę wprowadzaj w miejscu z `## Miejsce poprawki`, razem z usunięciem warstw, które plan tam oznacza do usunięcia.
5. Gdy trafisz na coś, czego plan nie przewidział, albo potrzebna jest zmiana poza katalogiem packa, zatrzymaj się i zapytaj. Zapisz to w `REVIEW.md`, nie w planie.
6. Rozlicz `## Definition of Done` przebiegiem: testy, build, podniesione środowisko. Odczyt kodu nie zastępuje przebiegu, jeśli przebieg jest możliwy.
7. Oceń, czy z zadania zostaje wiedza warta zapisania w `agent_docs/memory/` (`docs/standards/standard_agent_docs.md`, sekcja Pamięć). Jeśli nie, nic nie dopisuj.
8. Wywołaj `thesis-dod-review` na wprowadzonych zmianach, bez czekania na polecenie.
9. Zapisz wynik review w `REVIEW.md`, razem z zakresem werdyktu. Problem zastany poza zakresem zaproponuj użytkownikowi jako pozycję do sekcji Odłożone w `BACKLOG.md`.
10. Uzupełnij `PROMPTS.md` skillem `thesis-prompts`.
11. Jeśli cały zakres inicjatywy jest zrobiony, a `REVIEW.md` nie ma otwartych pozycji, zamknij ją według rozdz. 3. Gdy masz wątpliwość, katalog zostaje w `plans/`, a Ty pytasz.

## Zapis przebiegu

`REVIEW.md` zakładasz przy pierwszym zdarzeniu, które warto zapisać:

```text
# Review: <tytuł zadania>

## YYYY-MM-DD, <czego dotyczy wpis>

<co się stało, jaka decyzja zapadła i kto ją podjął>
```

`PLAN.md` jest zamiarem i po akceptacji rośnie tylko o odpowiedzi na braki. `REVIEW.md` jest dziennikiem: wpisy się dopisuje, a wcześniejszych nie zmienia.

## Praca na wspólnym drzewie

Nad repozytorium może równolegle pracować użytkownik albo druga sesja. Gdy testy albo lint są czerwone w miejscu, którego nie zmieniałeś, zacznij od `git status` i czasu modyfikacji plików (rozdz. 5). Cudzych zmian nie naprawiasz i nie cofasz.
