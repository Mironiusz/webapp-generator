# Prompty: nuxt_template_pack_base

Moje prompty do agenta z łańcucha tej inicjatywy, zapisane dosłownie z transkryptów Claude Code skillem `thesis-prompts`. Czas jest lokalny.

## 2026-12-15 17:44:55.135+01:00

Etap: shape. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: 5bd91f33.

```text
zróbmy C:\wju\Thesis\plans\nuxt_template_pack_base
```

## 2026-12-15 17:51:41.131+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: 5bd91f33.

```text
Pytanie: Pułapka w sesji (standard_nuxt.md rozdz. 10-11). 1) Jan jest zalogowany, a GET /api/v1/auth/me stale zwraca dla niego 500. 2) Na / widzi błąd i przycisk 'Spróbuj ponownie', a przycisku wylogowania nie ma, bo strona pokazuje się dopiero po sukcesie. 3) Wpisuje /login, ale strażnik guest widzi token i cofa go na /. 4) Na inne konto wejdzie dopiero po zamknięciu karty. Gdzie ma stać wylogowanie?
Odpowiedź: Pasek w layoucie (Recommended)

Pytanie: Rejestracja ma jedno zamaskowane pole hasła, a resetu hasła specyfikacja nie przewiduje. Jan chce wpisać 'tajnehaslo1', wpisuje 'tajnehalso1', konto powstaje i już się na nie nie zaloguje, a email jest zajęty (409). Jak go przed tym chronić?
Odpowiedź: Pokaż hasło (Recommended)

Pytanie: Zakończenie README wygenerowanego projektu (README_OUTRO w generator/settings/readme.py) nie wymienia 'make test-integration', a wymaga tego KA-TEST-05. Gotowy tekst jest w AUTHOR_CHANGES.md poprzedniej inicjatywy, punkt 10. To plik generatora, więc bez Twojego polecenia go nie ruszam. Kto to dopisuje?
Odpowiedź: Ja, przed sprawdzeniem (Recommended)

Pytanie: Sesja wygasa Janowi na /notes, więc trafia na /login?redirect=/notes. Zamiast się logować, klika link do rejestracji, zakłada nowe konto, wraca na /login i loguje się. Gdzie ma wylądować?
Odpowiedź: Na / (Recommended)
```

## 2026-12-15 17:53:38.127+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: 5bd91f33.

```text
Pytanie: Standard ustala tylko, że ekrany mają być proste, bez motywu i własnych kolorów. Tekstów poza komunikatami błędów nie ma nigdzie. Jaki układ i jakie teksty bierzemy? Szkice pokazują /login, /register, / i 404 z dosłownymi napisami.
Odpowiedź: Karta na środku (Recommended)

Pytanie: Seed każe sprawdzać przez zwykłe wywołanie generatora. Domyślny port frontendu na hoście to 3000, a w kontenerze też 3000 (backend tak samo 8000), więc na domyślnych portach nie widać portu wpisanego na sztywno. Ile projektów ma wygenerować agent?
Odpowiedź: Dwa projekty (Recommended)

Pytanie: Pack to kilkadziesiąt nowych plików, a Ty zapowiedziałeś w dzienniku dokładne code review i commitujesz sam. Jak ma iść implementacja?
Odpowiedź: Trzy przystanki (Recommended)

Pytanie: Pack FastAPI ma w projekcie katalog .vscode/ (polecane rozszerzenia i formatowanie przy zapisie). Czy frontend też ma go dostać?
Odpowiedź: Tak, jak FastAPI (Recommended)
```

## 2026-12-15 18:01:16.348+01:00

Etap: shape. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: 5bd91f33.

```text
kontnyuuj
```

## 2026-12-15 18:08:59.625+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: 5bd91f33.

```text
Pytanie: Manifest packa Nuxta ma dziś version 0.0.1 i stability alpha, a kreator pokazuje to przy wyborze jako 'Nuxt (alpha)'. Gotowy pack FastAPI też ma 0.0.1 i alpha. Co wpisujemy po implementacji?
Odpowiedź: 0.0.1 i alpha (Recommended)

Pytanie: Gdzie mają powstać dwa projekty do sprawdzenia? Hook nie pozwala mi kasować plików .env, więc katalogów projektów sam nie posprzątam. Kontenery, obrazy i wolumeny usunę w obu wariantach.
Odpowiedź: C:\wju\MyProjects (Recommended)

Pytanie: Tytułu karty przeglądarki i ikony nie opisuje żaden dokument. Bez ikony przeglądarka pokazuje domyślną i nic się nie psuje. Co bierzemy?
Odpowiedź: Tytuł strony, bez ikony (Recommended)

Pytanie: Standard wymaga review przez thesis-dod-review w sesji, która pisała kod. Dopuszcza też niezależnego agenta thesis-dod-reviewer, który nie zna uzasadnień tej sesji. Jak kończymy inicjatywę?
Odpowiedź: Oba (Recommended)
```

## 2026-12-15 18:56:08.667+01:00

Etap: shape. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: 5bd91f33.

```text
Tak, rób PRD
```

## 2026-12-15 19:00:13.186+01:00

Etap: PRD i plan. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: b3a9fb26.

```text
napisz plan dla C:\wju\Thesis\plans\nuxt_template_pack_base
```

## 2026-12-15 19:12:41.186+01:00

Etap: PRD i plan. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: b3a9fb26.

```text
Pytanie: PRD (W-18) daje do pierwszego przystanku klienta HTTP, a sesję i ekrany do drugiego. Sprawdziłem to na próbnym projekcie: klient, którego nie woła jeszcze aplikacja, jest dla Knipa martwym plikiem, więc `make deadcode`, a z nim `make full-check`, jest czerwony. K-1 wymaga, żeby na przystanku był zielony. Jak dzielimy etapy?
Odpowiedź: Sesja do etapu 1 (Recommended)

Pytanie: Logowanie i rejestracja robią to samo: sprawdzają pola schematem, pokazują błąd przy polu, czyszczą go po poprawce, blokują przycisk i zamieniają błąd API na komunikat. Trzeci taki formularz napisze właściciel projektu. `standard_nuxt.md` nie mówi, gdzie ma stać ta logika. Jak ją układamy?
Odpowiedź: useForm i komponenty (Recommended)
```

## 2026-12-15 23:30:35.300+01:00

Etap: implementacja. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: 82a7b66f.

```text
zaimplementuj C:\wju\Thesis\plans\nuxt_template_pack_base
```

## 2026-12-18 20:04:15.369+01:00

Etap: implementacja. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: 82a7b66f.

```text
Ruszaj z poprawką
```

## 2026-12-19 11:11:14.665+01:00

Etap: implementacja. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: 82a7b66f.

```text
Podnieś paczki
```

## 2026-12-19 11:23:27.319+01:00

Etap: implementacja. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: 1ec13fe3.

```text
implemnentuj etap 3 C:\wju\Thesis\plans\nuxt_template_pack_base
```

## 2026-12-19 11:35:50.770+01:00

Etap: implementacja. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-5. Sesja: 1ec13fe3.

```text
Pytanie: Przed wygenerowaniem projektów (krok 15) w README_OUTRO w generator/settings/readme.py nadal brakuje `make test-integration`, a wymaga tego KA-TEST-05. To Twój plik, więc sam go nie ruszam. Gotowy tekst jest w punkcie 10 AUTHOR_CHANGES.md poprzedniej inicjatywy: dochodzi wiersz w tabeli testów i zmienione zdanie pod nią. Jak robimy?
Odpowiedź: kontynuuj pracę, ja to zaraz wpiszę sam, uznaj za wpisane
```

## 2026-12-19 12:08:07.168+01:00

Etap: implementacja. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: 1ec13fe3.

```text
Rób review
```

## 2026-12-19 12:32:24.430+01:00

Etap: review. Rodzaj: wiadomość. Model: claude-opus-5-5. Sesja: 1ec13fe3.

```text
posprzątaj i zamknij inicjatywę
```
