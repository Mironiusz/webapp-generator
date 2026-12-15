---
name: thesis-dod-review
description: Ocenia gotowość zmiany względem Definition of Done i standardów repozytorium pracy inżynierskiej. Odpala narzędzia przypisane do standardów dotkniętych zmianą i oddaje raport z blokerami, ryzykami i werdyktem, bez poprawiania kodu. Użyj po implementacji planu, przed oddaniem zmiany użytkownikowi albo gdy prosi o sprawdzenie gotowości packa Nuxta lub Django.
---

# Review zmiany

Oceń gotowość zmiany. Niczego nie poprawiaj i niczego nie przenoś.

Kryteria, poziomy przebiegu, mapa sprawdzeń i opis werdyktów są w `docs/standards/standard_review.md`. Otwórz go na początku.

## Zakres

- Zakresem jest aktualny diff razem z plikami nieśledzonymi (`git status --short`, `git diff HEAD`) albo pliki wskazane przez użytkownika.
- Zmiana z inicjatywy ma `PLAN.md`. Porównaj z nim diff: co zrobiono, co pominięto i co wyszło poza plan.
- Plik zmieniony przez kogoś innego w tym samym drzewie nie należy do zakresu. Gdy nie wiadomo, czyja jest zmiana, napisz to w raporcie.

## Przebieg

1. Z mapy w `standard_review.md` wybierz standardy, których zmiana dotyka. Pozostałe wymień jedną linią z powodem, żeby było widać, że wybór był świadomy.
2. Odpal przebieg na poziomie, którego wymaga zmiana: samą część albo też wygenerowany projekt.
3. Dla każdego wybranego standardu przejdź jego checklistę na zmienionych plikach i zrób to, co dochodzi w mapie. Ocena na oko nie zastępuje komendy.
4. Rozlicz kryteria z `## Definition of Done` planu przebiegiem, jeśli jest możliwy.
5. Sprawdź, czy zmiana nie usunęła po drodze istniejącego testu, docstringa albo fragmentu dokumentacji.
6. Sprawdź, czy diff nie wychodzi poza katalog packa bez zgody zapisanej w `REVIEW.md`.

## Raport

Układ raportu, rodzaje ustaleń, werdykty i to, czego review nie zgłasza, są w `standard_review.md`. Trzymaj się ich bez skracania.

Brakujący plik, test albo dokument nazwij wprost brakiem, nie domyślaj się jego treści.
