# Log implementacji

## Po co ten dokument

Ten dokument pokazuje, co powstało danego dnia i krótki opis moich uczuć z tym związany.

## Log

### 16.05.2026

Mam zaawansowanę pracę nad pierwszymi trzema dokumetami i rozpocząłem pracę nad architekturą.

### 18.05.2026

Pracowałem nad architekturą rdzenia.

### 28.05.2026

Zrobiłem architekturę pipeline, ukończyłem dokumentację 1,2,3.

### 07.06.2026

Zakończyłem pracę nad architekturą. Wysłałem dokumentację do zatwierdzenia promotorowi.

### 19.07.2026

Po długim czasie od ostatniej pracy ułożyłem całą strukturę repo. Wykorzystałem logger z innego projektu, poukładałem foldery i jestem gotowy do pisania kodu.

### 29.08.2026, 30.08.2026

Po sześciu tygodniach w końcu zabieram się z powrotem za pracę.

Przemyślałem sobie kolejność i uważam, że jednak zanim zacznę cokolwiek generować, to muszę mieć działający frontend i backend. Dlatego zaczynam od FastAPI, i w zasadzie stworzę z niego pierwszy template pack.

Gdy zacząłem pisać backend, zdałem sobie sprawę, że brakuje mi jeszcze trochę narzędzi i infrastruktury. Dodałem je.

Stworzyłem plan implementacji backendu i rozpocząłem implementację. Idzie całkiem nieźle.

### 19.09.2026, 20.09.2026

Większość czasu poświęciłem na doprowadzenie backendu do działania - teraz można tworzyć użytkowników, działa hashowanie hasła, oraz dopiąłem kilka wcześniejszych błędów.

Zmieniłem plan na najbliższy czas - wyznaczyłem minimum, po jakim porzucam backend i zrobię frontend. Potem, mając dwa minimalne template packi, zabiorę się za generator, a packi będę uzupełniał z czasem. Gdy generator będzie w pełni sprawny, dopiero wtedy zabiorę się za kolejne packi.

### 26.09.2026, 27.09.2026

Dokończyłem cały backend fastapi w wersji 1.0 (jeszcze bez testów i niektórych featurów). Stworzyłem wstępny docker. Kolejnego dnia planuję stworzyć docelowy już docker oraz rozpocząć pracę nad frontendem.

### 17.10.2026, 18.10.2026

Skończyłem podstawową wersję backendu, jeszcze bez dokłądniejszych zabezpieczeń i bez testów. Doszedł za to docker i user friendly readme.

Okazuje się, że implementując backend, trochę rozjechałem się z moimi docsami specyfikacji. Jako że bardziej podoba mi się to, co wyszło mi w praktyce, po prostu zaktualizuję te docsy.

Odłożę też na jakiś czas template pack frontendu - chcę zrobić w końću coś z właściwego generatora.

### 31.10.2026

Podczas planowania dużej prezentacji zauważyłem, że moja architektura wymaga przeglądu i uspójnienia. Zajęło mi to cały dzień, ale w przyszłości już nie powinno sprawiać problemów. Czat potwierdził mi też, że dokumenty nie mają żadnych sprzeczności i niespójności.

### 01.11.2026

Planem na dzisiaj jest ukończenie normalizacji, walidacji, szkielet przebiegu całej procedury ze strukturami danych oraz rozpoczęcie pisania testów. Udało się właśnie dokończyć normalizację i walidację, co uważam za sukces.

### 07.11.2026, 08.11.2026

Przez ten weekend postanowiłem dopiąć generation plan i postawić szkielet pipelinu. Przy okazji zaktualizowałem backlog.

Kolejnym krokiem jest dla mnie rozpoczęcie pisania testów generatora.

## 21.11.2026, 22.11.2026

Przez ten weekend ukończyłem wszystkie brakujące testy i mogę w kolejny kontynuować zwykłą implementację. Od teraz testy będą w moim DoD i będę je pisał na bieżąco.

## 28.11.2026, 29.11.2026

Przez ten weekend zrobiłem trzy pierwsze kroki pipelinu. W tygodniu muszę zająć się przygotowaniem repo FastAPI, by było gotowe na krok czwarty.

## 30.11.2026 - 03.12.2026

W tym tygodniu zrobiłem wszystkie poprawki w kodzie FastAPI i uzupełniłem tam testy. Teraz jestem gotowy, by zająć się już krokiem 4 pipelinu.

## 12.12.2026, 13.12.2026

Ukończyłem wszystkie budujące kroki pipelinu - 4, 11, 12, 13, 14. Teraz pora na generację repo nuxta.

## 15.12.2026

Dzisiaj niestety musiałem skazić moje repo agentowymi worflowami i standardami. Skoro już mam generować coś z agentami i powinienem dokumentować prompty, można zrobić to porządnie.

Workflow to chain SEED -> SHAPE -> PRD -> PLAN -> REVIEW. Standardy pilnują, by kod był wysokiej jakości. Wszystko zaimplementuję z regulatorem C=100, by mieć największą kontrolę nad kodem.

Oczywiście po implementacji z agentem zrobię dokładne code review.

Dodaję też dzisiaj całe CLI.
