# Prompty: django_template_pack

Moje prompty do agenta z łańcucha tej inicjatywy, zapisane dosłownie z transkryptów Claude Code skillem `thesis-prompts`. Czas jest lokalny.

## 2026-12-24 12:08:15.126+01:00

Etap: shape. Rodzaj: wiadomość. Model: claude-opus-5-6. Sesja: 93fba11e.

```text
zróbmy C:\wju\Thesis\plans\django_template_pack
```

## 2026-12-24 12:15:51.188+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-6. Sesja: 93fba11e.

```text
Pytanie: Na czym ma stać API w packu Django? Samo Django nie ma walidacji JSON-a ani formatu błędów API, więc przy trzecim wariancie piszemy to ręcznie. Token w każdym wariancie robi PyJWT, tak jak w FastAPI, bo simplejwt nie ogłasza wsparcia dla Django 6.x i dokłada do tokena pola, których zabrania standard bezpieczeństwa.
Odpowiedź: Django REST Framework (Recommended)

Pytanie: Czy pack ma mieć panel administracyjny Django pod /admin? Specyfikacja go nie wymienia. Decyzja zmienia model użytkownika i pierwszą migrację, więc później trudno ją cofnąć.
Odpowiedź: Bez panelu (Recommended)

Pytanie: Pack FastAPI ma Swaggera pod /docs i na nim opiera się 'Szybkie sprawdzenie' w README. Django sam z siebie tego nie ma, a specyfikacja nie wymaga. Co robimy?
Odpowiedź: Bez Swaggera (Recommended)

Pytanie: Manifest ma Django 6.1.2 i PostgreSQL 18.6. Django 6.1.4 z 02.12.2026 łata dwie podatności o wadze high, w tym SQL injection, więc na 6.1.2 'make audit' powinien zgłosić podatności. Podbijamy?
Odpowiedź: 6.1.4 i 18.7 (Recommended)
```

## 2026-12-24 12:16:55.100+01:00

Etap: shape. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-6. Sesja: 93fba11e.

```text
Pytanie: Kontrakt mówi tylko 'poprawny adres email'. Sprawdziłem trzy walidatory: adres jan@firma.local przepuszcza frontend i Django, a FastAPI odrzuca (400). Adres jan@localhost przepuszcza samo Django. Czym pack Django ma sprawdzać email?
Odpowiedź: Walidator Django (Recommended)

Pytanie: W packu FastAPI użytkownik ma w bazie kolumny created_at i updated_at. Kontrakt ich nie wymaga, a API ich nie zwraca. Czy użytkownik w Django też ma je mieć?
Odpowiedź: Tak, jak FastAPI (Recommended)

Pytanie: Przy Nuxcie były trzy przystanki na Twój przegląd i commit, a na końcu review w sesji plus niezależny agent. Ten pack planowałeś skończyć do 25.12. Jak idziemy tym razem?
Odpowiedź: Bez przystanków

Pytanie: Pack Nuxta ma własny dokument standard_nuxt.md, który powstał w osobnej inicjatywie. Twój seed nie wspomina o takim dla Django. Robimy standard_django.md?
Odpowiedź: Nie (Recommended)
```

## 2026-12-24 12:17:48.793+01:00

Etap: shape. Rodzaj: wiadomość. Model: claude-opus-5-6. Sesja: 93fba11e.

```text
Tak, rób PRD
Piszę PRD.md na podstawie shape'a i czekam na Twoją akceptację, bez planu i kodu
```

## 2026-12-24 12:35:43.863+01:00

Etap: PRD i plan. Rodzaj: wiadomość. Model: claude-opus-5-6. Sesja: 2fcaca21.

```text
zrób plan C:\wju\Thesis\plans\django_template_pack
```

## 2026-12-24 13:00:32.851+01:00

Etap: PRD i plan. Rodzaj: odpowiedź na pytania. Model: claude-opus-5-6. Sesja: 2fcaca21.

```text
Pytanie: Czym backend Django ma czytać zmienne środowiskowe i pliki .env? Django samo ich nie wczytuje, a błąd ma podać nazwę zmiennej bez jej wartości.
Odpowiedź: pydantic-settings (Recommended)

Pytanie: Czym pack Django ma hashować hasła?
Odpowiedź: PBKDF2, domyślny w Django (Recommended)

Pytanie: Jakie wersje narzędzi (ruff, mypy, pytest) przypiąć w packu Django?
Odpowiedź: Najnowsze z 24.12.2026 (Recommended)

Pytanie: Skąd wziąć nagłówki CORS w packu Django? Bez nich frontend nie odczyta odpowiedzi backendu.
Odpowiedź: django-cors-headers (Recommended)
```

## 2026-12-24 13:58:13.667+01:00

Etap: PRD i plan. Rodzaj: wiadomość. Model: claude-opus-5-6. Sesja: 2fcaca21.

```text
Akceptuję plan
Uzupełnię PROMPTS.md, a kodu packa jeszcze nie ruszę
```

## 2026-12-24 14:02:30.549+01:00

Etap: implementacja. Rodzaj: wiadomość. Model: claude-opus-5-6. Sesja: b65cbb82.

```text
zaimplementuj C:\wju\Thesis\plans\django_template_pack
```
