# PLAN.md: projekt inteligentnego systemu internetowego

Dokument oddawany razem z kodem na checkpoint **CP-3** (Lab 10).

## 1. Cel i zakres

System odpowiada na cztery pytania klienta w jednym API (`app.py`):

1. "Co jeszcze obejrzę?" — rekomendacje content-based na podstawie opisu (`content_recommender.py`, Lab 2),
2. "Co polubili podobni do mnie?" — rekomendacje collaborative na podstawie ocen (`recommender.py`, Lab 3),
3. "Gdzie pisaliśmy o X?" — wyszukiwanie z rankingiem BM25 i filtrem kategorii (`search_engine.py`, Lab 6),
4. "Jaki sentyment ma ta opinia?" — klasyfikacja tekstu (`classifier.py`, Lab 8).

*(Dodatkowo w repo działają endpointy Lab 4–5 oraz Lab 9: `/api/metrics/deep`, `/api/predict`, `/api/classify/deep`.)*

## 2. Schemat blokowy

    KLIENT (curl / test_client / przeglądarka)
       │  żądanie HTTP
       ▼
    API · Flask (app.py)
       │  walidacja wejścia ──► ODRZUCENIE:
       │    • brak/pusty parametr, top_n poza 1–10, q > 200, zły JSON ──► 400
       │    • nieznany film / użytkownik                              ──► 404
       │    • opinia > 4000 znaków                                    ──► 413
       │
       ├─► GET  /api/health                  ─► liczniki rekordów (24 filmy, 12 użytkowników, 40 artykułów)
       ├─► GET  /api/catalog                 ─► listy tytułów filmów i użytkowników
       ├─► GET  /api/recommend/content       ─► TF-IDF + cosine (+ filtr genre) ─► movies.csv  (content_recommender.py)
       ├─► GET  /api/recommend/collaborative ─► sąsiedzi + średnia ważona      ─► ratings.csv (recommender.py)
       ├─► GET  /api/search                  ─► indeks odwrócony + BM25 (+ category) ─► articles.csv (search_engine.py)
       └─► POST /api/feedback                ─► TF-IDF + Logistic Regression   ─► etykieta    (classifier.py)
       │
       ▼
    JSON (query/results · label/probability_estimate · error)

## 3. Harmonogram

| Kiedy | Kamień milowy | Efekt w repo |
|---|---|---|
| Lab 1 | API i repozytorium | `app.py`, `.gitignore`, pierwszy commit |
| Lab 2–3 (**CP-1**) | rekomendacje | `content_recommender.py` (z historii `a8c5442`), `recommender.py` |
| Lab 4–5 | klastrowanie treści | `cluster.py`, `compare.py`, raport elbow/silhouette |
| Lab 6–7 (**CP-2**) | wyszukiwanie i ranking | `search_engine.py`, `search.py`, raport porównawczy 3 silników |
| Lab 8–9 | klasyfikacja | `classifier.py`, `compare_lab9.py`, macierze pomyłek, porównanie modeli |
| Lab 10 (**CP-3**) | integracja | wspólne API w `app.py` + `PLAN.md` + testy błędnych wejść |

## 4. Podział ról w parze

- **Filip (`FL/*`):** wyciągnięcie `content_recommender.py`, integracja endpointów Lab 10 w `app.py`, walidacje (`q` 1–200, `top_n` 1–10), testy API, `PLAN.md` i `README.md`; wcześniej m.in. Lab 2 i `compare_lab9.py`.
- **Konrad (`KF/*`):** silnik collaborative (`recommender.py`), endpointy Lab 9 (`/api/metrics/deep`, `/api/predict`, `/api/classify/deep`), niezależne uruchomienie na Windows 11 i przegląd kodu PR.

### Próba odbiorowa własnej zmiany

- **Co zmieniamy:** integracja Lab 2 z filtrem gatunku (`?genre=`) w `/api/recommend/content`, ujednolicenie limitów w `/api/search` (`q` 1–200, `top_n`/`top_k` 1–10 z zachowaniem filtra `category`) oraz zestaw 17 automatycznych testów API przez `app.test_client()`.
- **Jakie dane wpisuje osoba sprawdzająca:**
  - `GET /api/recommend/content?title=Inception&top_n=3&genre=sci-fi`
  - `GET /api/recommend/content?title=Inception&top_n=3&genre=nieistniejacy`
  - `GET /api/recommend/content?title=Nieznany`
  - `GET /api/search?q=procesor&top_n=3` oraz `top_n=0` i `q` długości 201 znaków
  - `POST /api/feedback` dla poprawnej opinii, pustego tekstu, uszkodzonego JSON (`{`) i 4001 znaków
- **Oczekiwana odpowiedź:** `200` z listą filmów `sci-fi`, `200` z pustą listą `[]` dla nieistniejącego gatunku, `404` dla nieznanego filmu, `400` dla `top_n=0` / `q>200` / uszkodzonego JSON, `413` dla 4001 znaków.
- **Wynik próby:** wszystkie 17 sprawdzeń zaliczone (`health` 200: 24 filmy / 12 użytkowników / 40 artykułów; `content` `genre=sci-fi` → Blade Runner 2049 `0.091`, The Matrix `0.037`, Mad Max: Fury Road `0.034`; `content` `genre=nieistniejacy` → `[]`; `collab` `Ania` → Fight Club `4.31`, because: `Celina`, `Jacek`, `Kasia`; `search` `procesor` → `Nowy procesor dla laptopów`, score `4.4108`; `feedback` → `positive`, `probability_estimate: 0.456`).
- **Uwagi drugiej pary i poprawka po review:** Niezależne uruchomienie przez Konrada na Windows 11 (Python `3.13.5`, Werkzeug `3.1.9`): `GET /api/health` → `200` (`movies: 24`, `users: 12`, `articles: 40`), `GET /api/recommend/content?title=Inception&top_n=3` → `200` (`Blade Runner 2049`, `score: 0.091`), `GET /api/recommend/content?title=Nieznany` → `404` (`{"error": "nie znam takiego filmu"}`). Poprawka środowiskowa: w PowerShell 5.1 zamiast nieobsługiwanego `-SkipHttpErrorCheck` użyto `curl.exe -i`. `[do dopisania po review drugiej pary na zajęciach]`

## 5. Wybory modeli i uzasadnienie

| Decyzja | Wybór | Uzasadnienie (metryka) |
|---|---|---|
| Reprezentacja tekstu | TF-IDF | Prosta i szybka baza dla małych, syntetycznych zbiorów bez potrzeby GPU |
| Rekomendacje | content-based (TF-IDF + cosine) + collaborative (sąsiedzi) | Content-based działa bez ocen użytkowników; collaborative wykorzystuje `ratings.csv` i zwraca listę sąsiadów w polu `because` |
| Wyszukiwanie | BM25 (`search_engine.py`) vs Elasticsearch vs MiniLM (`search.py`) | Lab 6 (`k1=1.2`, `b=0.75`): dla `procesor` (`df=1`, `tf=2`, `idf≈3.31`) BM25 ≈ `4.41`. Lab 7: na parafraza `komputer przenośny` BM25 i Elasticsearch zwracają `[]`, a MiniLM trafia `id: 1` (`0.4909`), choć na 2. miejscu daje nietrafny *Robot w magazynie* (`0.4457`). Skale są nieporównywalne liczbowo — dla dosłownych zapytań sprawdza się Elasticsearch (`fuzziness: AUTO`), dla parafraz podejście hybrydowe |
| Klasyfikacja | Naive Bayes / Logistic Regression / Linear SVM / MiniLM + LR | Lab 8 (pełne opinie): `accuracy=0.929`, `macro_f1=0.922`; bez końcówek (`strip_cues=True`, 14 testowych): NB/LR/Linear SVM `accuracy=0.286` (4/14), `macro_f1=0.299`, macierz `[[1, 2, 1], [3, 2, 0], [4, 0, 1]]`. Lab 9 (14 testowych): NB `0.286`/`0.299`, EmbeddingBag `0.357`/`0.366`, MiniLM + LR `0.714`/`0.715` |

## 6. Ograniczenia i ryzyka

- **Małe, syntetyczne dane:** 24 filmy, 12 użytkowników, 40 artykułów, 54 opinie, 40 wiadomości — nie dowodzą jakości produkcyjnej. Krótkie angielskie opisy filmów dają niskie podobieństwa kosinusowe (np. `Inception` → `Blade Runner 2049`: `score = 0.091`).
- **Nieskalibrowane oszacowania prawdopodobieństwa i wrażliwość na dane:** dla wyraźnie pozytywnej opinii *„Produkt działa szybko i stabilnie”* `Logistic Regression` zwrócił `probability_estimate = 0.456`. W Lab 8–9 powtarzalne końcówki potrafiły sztucznie zawyżać trafność.
- **Zimny start i brak warstwy produkcyjnej:** collaborative nie obsłuży nowego użytkownika ani filmu bez ocen; brak bazy danych, trwałego zapisu opinii, cache, monitoringu, uwierzytelniania i serwera WSGI. Modele i indeks ładują się przy starcie procesu.

## 7. Co dalej

- [ ] własne dane testowe (nowe źródło opinii, nowe produkty),
- [ ] pomiar pełnej ścieżki żądania (reprezentacja + predykcja) na rozgrzanych modelach,
- [ ] test A/B lub offline na odłożonym zbiorze z ustaloną metryką biznesową.