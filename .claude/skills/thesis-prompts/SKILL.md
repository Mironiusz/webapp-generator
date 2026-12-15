---
name: thesis-prompts
description: Dopisuje do PROMPTS.md inicjatywy prompty użytkownika z lokalnych transkryptów Claude Code, dosłownie, z datą, modelem i etapem łańcucha. Dokumentuje część pracy inżynierskiej zrobioną z agentem. Użyj na koniec każdej fazy łańcucha thesis-plan-shape -> thesis-plan-prd -> thesis-plan-implement i zawsze, gdy użytkownik prosi o zapisanie albo uzupełnienie promptów.
---

# Zapis promptów

Cel: uzupełnić `plans/<INICJATYWA>/PROMPTS.md` o prompty z łańcucha tej inicjatywy. Zasady są w `docs/standards/standard_agentic_workflow.md` rozdz. 4.

## Przebieg

1. Uruchom skrypt z roota repozytorium:

```bash
venv/Scripts/python -X utf8 .claude/skills/thesis-prompts/scripts/export_prompts.py plans/<INICJATYWA>
```

Bez dodatkowych argumentów bierze bieżącą sesję. Gdy inicjatywa była robiona w kilku sesjach, podaj każdą osobnym `--session <pełny identyfikator>`. Gdy w tej samej sesji szedł wcześniej łańcuch innej inicjatywy, odetnij go przez `--since <data i godzina>`.

2. Przeczytaj nowe wpisy i wypisz użytkownikowi miejsca, w których widzisz sekret, dane osobowe, nazwę firmy albo cudzy tekst. Niczego sam nie usuwaj. O redakcji decyduje użytkownik.
3. Gdy zdecyduje, zastąp wskazany fragment notką `[usunięte: <powód>]`. Nagłówka wpisu nie zmieniaj, bo po nim skrypt poznaje, że wpis już jest.

## Czego skrypt nie robi

- Nie poprawia treści i nie zmienia istniejących wpisów. Ty też ich nie poprawiaj.
- Nie rozpoznaje tematu pobocznego (użycie skilla /btw), który wszedł w środek łańcucha. Gdy widzisz taki wpis wśród nowych, wskaż go użytkownikowi w kroku 2.
- Nie widzi komentarza, który użytkownik wpisał przy odrzuceniu narzędzia. Jeśli taki padł w tej sesji, powiedz o tym.
- Nie widzi promptów, które agent wysyłał subagentom. To nie są prompty użytkownika.

Wpisu nie dopisuj z pamięci ani ze streszczenia rozmowy. Gdy transkryptu nie ma, powiedz to wprost.
