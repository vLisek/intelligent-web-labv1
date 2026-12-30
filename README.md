# Moduł 01 (Rekomendacje)
### Co robi moduł rekomendacji:
System sugeruje filmy w dwóch trybach. Pierwszy analizuje treść i opisy (TF-IDF), proponując tytuły o podobnej tematyce. Drugi wykorzystuje filtrowanie zespołowe (Collaborative Filtering), przewidując oceny na podstawie podobieństwa gustów użytkowników (odchyleń od ich średnich ocen).

### Jak go uruchomić:
Upewnij się, że masz aktywne środowisko wirtualne.
1. Zainstaluj biblioteki komendą `pip install -r requirements.txt`.
2. Następnie uruchom serwer poleceniem `python app.py`.

### Przykładowa odpowiedź API:
Dla zapytania `GET /api/recommend?user=Ania` API zwraca kod `200` oraz JSON: 
`[{"because": ["Klara", "Bartek"], "predicted": 4.31, "title": "Inception"}]`

<hr>

## Exit ticket:

### Laboratorium 1:
**1. Co zrobiliśmy sami?**
Skonfigurowaliśmy środowisko wirtualne, napisaliśmy nową logikę w Pythonie i fizycznie zarządzaliśmy repozytorium w modelu Git Flow (tworzenie branchy z inicjałami, robienie commitów, łączenie kodu przez Pull Requesty). Sami testowaliśmy działanie API w przeglądarce i generowaliśmy pliki instalacyjne (requirements.txt).

**2. W czym pomogło AI?** 
AI pełniło rolę nawigatora przy troubleshootingu – tłumaczyło niezrozumiałe błędy w terminalu (np. brakujące pakiety, błędy środowiska) oraz podpowiadało, jak poprawnie zsynchronizować lokalne repozytorium, gdy utworzyliśmy brancha w złym momencie. Dodatkowo AI pokazało, jak użyć modułu request z Flaska do obsługi parametrów URL.

**3. Czego jeszcze nie rozumiemy?**
Jak dokładnie działa pamięć podręczna w takim środowisku – co stałoby się ze słownikiem PRODUCTS, gdyby dwóch klientów wywołało metodę POST dodającą nowy produkt w dokładnie tej samej mikrosekundzie?

<hr>

### Laboratorium 2:
**JEDNO, CO DZIAŁA:**
Zamiana tekstu (opisów filmów) na wektory liczb za pomocą TfidfVectorizer oraz precyzyjne odnajdywanie kątów między nimi (cosine similarity), co dało wiarygodne wyniki podobieństwa.

**JEDNO, CO NIE DZIAŁA:**
Błąd ModuleNotFoundError: No module named 'pandas' przy odpaleniu kodu u drugiej osoby, wynikający z braku synchronizacji lokalnych paczek, oraz konflikt wersji numpy ze starszym Pythonem. Rozwiązaliśmy to przez ręczną doinstalację kompatybilnych bibliotek z requirements.txt.

**JEDEN POMYSŁ:**
Polecanie ofert pracy na portalach rekrutacyjnych – system mógłby szukać podobnych ogłoszeń na podstawie samego opisu stanowiska i wymaganych umiejętności (TF-IDF z tekstów ofert).

<hr>

### Laboratorium 3:
1. **Filtrowanie zespołowe (CF)** bada podobieństwo między ludźmi poprzez ich oceny, całkowicie ignorując cechy przedmiotu, podczas gdy metoda content-based patrzy tylko na cechy przedmiotu (treść, opisy), ignorując gusta innych ludzi.
2. **Centrowanie ocen** (odejmowanie średniej) sprowadza oceny do wspólnego mianownika – bada, czy film podobał się bardziej niż zwykle, dzięki czemu system poprawnie widzi podobieństwo między surowym krytykiem (średnia 2.0) a łagodnym entuzjastą (średnia 4.5).
3. **Problem (Cold Start):** Algorytm CF jest całkowicie bezużyteczny dla nowo zarejestrowanego użytkownika, który nie wystawił jeszcze żadnej oceny; Netflix naprawia to, prosząc na starcie o wyklikanie kilku ulubionych filmów lub używając metod hybrydowych.

<hr>

### Laboratorium 4 (TF-IDF + K-Means)

**Wybrane ustawienia i wyniki (`eksperyment.py`):**

| `max_features` | `min_df` | Rzeczywisty kształt macierzy | ARI | Inercja |
| :---: | :---: | :---: | :---: | :---: |
| 100 | 2 | (40, 100) | 1.000 | 26.663 |
| 300 | 2 | (40, 119) | 0.875 | 27.644 |
| 300 | 1 | (40, 300) | 0.591 | 31.713 |

* Parametr `max_features` to górny limit, nie gwarantowana liczba cech: przy `min_df=2` słownik miał tylko 119 słów spełniających warunek, więc limit 300 dał macierz `(40, 119)`.
* Zejście do `min_df=1` dodało rzadkie słowa występujące w pojedynczych artykułach, co obniżyło zgodność z działami (`ARI = 0.591`).
* Między różnymi słownikami nie porównuje się bezpośrednio inercji, bo zmienia się przestrzeń cech.
* Różnica inercji dla `k=5` (`27.031` w `/api/elbow` vs `26.663` w `eksperyment.py`) wynika z różnej liczby startów: `elbow()` używa `n_init=10`, a model główny `n_init=20`.

**Wybór `k = 5` i wykres łokcia (`/api/elbow`):**
* Spadki inercji są prawie równe: `k=2→3` (`-2.511`), `k=3→4` (`-2.256`), `k=4→5` (`-2.554`), `k=5→6` (`-2.147`), `k=6→7` (`-1.667`), `k=7→8` (`-2.100`). Brak ostrego załamania, więc sam wykres nie rozstrzyga wyboru.
* Grupy z `cluster.py` (po 8 artykułów w każdej) dają czytelne tematy: `0` Technologia, `1` Sport, `2` Kultura, `3` Ekonomia/Biznes, `4` Ekologia/Środowisko.

**Endpointy Lab 4 (w `app.py`):**
* `GET /api/clusters` – lista 5 klastrów z 6 słowami kluczowymi i artykułami
* `GET /api/clusters/0` – szczegóły klastra (`200`)
* `GET /api/clusters/99` – błąd w JSON (`404`)
* `GET /api/elbow` – 7 par `k` (`2–8`) i `inertia`

<hr>

### Laboratorium 5 (K-Means vs DBSCAN vs Agglomerative)

**Wpływ parametru `EPS` w DBSCAN (`MIN_SAMPLES = 3`, `metric="cosine"`):**

| `EPS` | Grupy | Szum (`-1`) | Ocenione teksty | Silhouette (cosine) | Artykuły w szumie |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0.70 | 5 | 12 | 28 / 40 | 0.313 | 4 z kultury i 8 ze środowiska (m.in. *Premiera filmu na festiwalu*, *Monitoring jakości powietrza*, *Czysta energia na osiedlu*) |
| 0.74 | 6 | 2 | 38 / 40 | 0.262 | *Monitoring jakości powietrza*, *Czysta energia na osiedlu* |
| 0.79 | 5 | 0 | 40 / 40 | 0.208 | brak |

* Przykład zmiany statusu artykułu: **„Premiera filmu na festiwalu”** jest szumem przy `EPS = 0.70`, a przy `EPS = 0.74` trafia już do grupy; **„Monitoring jakości powietrza”** i **„Czysta energia na osiedlu”** pozostają w szumie przy `0.70` i `0.74`, a przy `0.79` zostają wchłonięte do grup.
* W finalnym `compare.py` zostaje ustawienie `EPS = 0.74` i `MIN_SAMPLES = 3`.

**Porównanie trzech algorytmów (`EPS = 0.74`, `MIN_SAMPLES = 3`, ta sama macierz TF-IDF `(40, 100)`):**

| Algorytm | Grupy | Szum (`-1`) | Ocenione teksty | Silhouette (cosine) |
| :--- | :---: | :---: | :---: | :---: |
| K-Means | 5 | 0 | 40 / 40 | 0.218 |
| DBSCAN | 6 | 2 | 38 / 40 | 0.262 |
| Agglomerative | 5 | 0 | 40 / 40 | 0.218 |

* Pojedynczy czas `elapsed_ms` dla 40 wierszy nie jest porównywany jako wiarygodny benchmark wydajności.
* Wyższego wyniku `silhouette_cosine` dla DBSCAN (`0.262` vs `0.218`) nie można porównywać wprost, bo DBSCAN pominął 2 teksty szumu i liczył średnią na **38/40** artykułach zamiast **40/40** (na tych samych 38 tekstach K-Means daje `0.222`).

**Decyzja dla redakcji:**
* Jeśli redakcja woli oddzielną kolejkę tekstów do ręcznego przejrzenia zamiast wpychania wszystkiego na siłę do 5 działów, lepszym wyborem jest **DBSCAN (`EPS = 0.74`, `MIN_SAMPLES = 3`)**. Artykuły takie jak **„Monitoring jakości powietrza”** czy **„Czysta energia na osiedlu”** są wyłapywane jako wyjątki (`-1`), a pozostałe **38/40** tekstów osiąga `silhouette_cosine = 0.262` (vs `0.222` dla K-Means na tym samym podzbiorze).
* Jeśli proces wymaga sztywno 5 działów bez listy wyjątków (pokrycie `40/40`), wygrywa **K-Means** (`silhouette_cosine = 0.218`).

**Endpointy Lab 5 (w `app.py`):**
* `GET /api/compare` – porównanie 3 metod dla `EPS = 0.74`, `MIN_SAMPLES = 3`.
* `GET /api/noise` – lista artykułów z etykietą `-1`.
* `POST /api/cluster/assign` – przypisanie nowego tekstu regułą `nearest_core_within_eps`:
  * poprawny tekst → `200`, `cluster_id: 0`, `noise: false`
  * słowo spoza słownika (np. `kalafior`) → `200`, `cluster_id: -1`, `distance_to_core: null`, `reason: "out_of_vocabulary"`
  * pusty tekst → `400` (`podaj niepusty tekst w polu text`)
  * tekst > 4000 znaków → `413` (`tekst jest za długi (maks. 4000 znaków)`)

<hr>

### Laboratorium 6 (Indeks odwrócony + BM25)

**Korpus i indeks (`search_engine.py`):**
* **40 dokumentów**, **516 unikalnych haseł**, średnia długość dokumentu **18.9 tokenów**.
* Tokenizacja: małe litery, wzorzec `[^\W_]+`, odrzucenie tokenów krótszych niż 2 znaki i polskiej listy `STOP` (m.in. `i`, `w`, `na`, `do`, `z`, `oraz`, `się`, `jest`).
* Indeks odwrócony przechowuje mapowanie `token -> {doc_id: tf}`.
* Ścieżka do danych zmieniona z `parents[1] / "lab4" / "articles.csv"` na `Path(__file__).with_name("articles.csv")` (płaski układ projektu).

**Indeks dla hasła `technologia`:**
* `index['technologia'] = {1: 1, 4: 1, 5: 1, 8: 1}` (`df = 4`, `tf = 1` w każdym z czterech artykułów).
* W mini-indeksie demonstracyjnym na stronie kursu były tylko dokumenty `001, 002, 004, 005` — brakowało artykułu **`008`** (*Badanie wydajności kart graficznych*).

**Ranking BM25 (`k1 = 1.2`, `b = 0.75`, wariant Lucene IDF):**
* Sortowanie odbywa się malejąco po pełnym wyniku przed zaokrągleniem (do 4 miejsc po przecinku), remisy rozstrzyga mniejsze `id`.
* Wyniki z `python search_engine.py` dla zapytania **`technologia urządzenia`**:

| Pozycja | Wynik BM25 | Tytuł |
| :---: | :---: | :--- |
| 1 | `3.957` | *Bezpieczeństwo haseł w chmurze* |
| 2 | `3.875` | *Nowy procesor dla laptopów* |
| 3 | `2.253` | *Aktualizacja systemu mobilnego* |
| 4 | `2.071` | *Badanie wydajności kart graficznych* |
| 5 | `1.921` | *Robot w magazynie* |

* **Wpływ rzadkości (`df` / IDF):** hasło `procesor` (`df = 1`, `tf = 2`) ma wyższe IDF (`≈ 3.31`) niż `technologia` (`df = 4`, `idf ≈ 2.21`), dlatego daje znacznie wyższy wkład punktowy (wkład `procesor` wynosi ok. `4.41`, co pokazuje też, że BM25 to nie prawdopodobieństwo z przedziału `0–1`).
* **Wpływ długości dokumentu (`b = 0.75`):** dla samego hasła `technologia` (`df = 4`, `tf = 1` w każdym dokumencie) artykuły o długościach `18, 20, 21, 22` tokenów (przy średniej `18.9`) dostają odpowiednio: `004` (`2.253`), `005` (`2.158`), `001` (`2.113`), `008` (`2.071`). Krótszy tekst zajmuje wyższe miejsce.

**Ograniczenia indeksu odwróconego:**
* Brak obsługi odmian: `urządzenia` (`df = 6`) i `urządzeń` (`df = 3`) to dwa osobne hasła.
* Brak synonimów i wyszukiwania semantycznego: zapytanie o `smartfon` nie znajdzie artykułu `002`, który używa słowa `telefon`.
* Literówki: nieistniejące hasło (np. `procezor`) zwraca pustą listę wyników i nie jest po cichu podmieniane — API podaje podpowiedź w polu `suggestions` (`get_close_matches`, `cutoff = 0.72`).

**Endpointy Lab 6 (w `app.py`):**
* `GET /api/search?q=procesor&top_k=3` – wyszukiwanie BM25 (obsługuje opcjonalny filtr `category`, zwraca `query`, `count`, `results` i `suggestions`).
* `GET /api/index/<term>` – lista wystąpień (`term`, `df`, `postings` z `id`, `tf`, `title`).
* Walidacja i przypadki brzegowe:
  * puste `q`, niepoprawne `top_k` (`< 1` lub niecałkowite) albo nieznana `category` → **`400`** z JSON błędu
  * nieistniejące słowo (np. `q=procezor` lub `/api/index/procezor`) → **`200`** z pustą listą wyników / `postings: []` (dla `/api/search` dodatkowo `suggestions`)
* Bezpieczeństwo po stronie frontendu: wyróżnianie trafień przez `<mark>` tworzy węzły DOM (`textContent`), a nie `innerHTML`, żeby dane z API nie były interpretowane jako HTML/kod.

<hr>

### Laboratorium 7 (BM25 vs Elasticsearch vs MiniLM)

**Konfiguracja i integracja:**
* Wszystkie 3 silniki działają na tym samym korpusie **40 artykułów** (`articles.csv`).
* `search.py` (import poprawiony na `from search_engine import documents, search as bm25_search`), `check_index.py` (test mockowany OK), `compose.yaml` (Elasticsearch `9.5.4` lokalnie na `127.0.0.1:9207`, bez auth/TLS — tylko do ćwiczenia, indeks `isi_articles_v1`), `requirements-lab7.txt` (`sentence-transformers>=6.0,<7`).
* Model semantyczny: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (CPU, 384 wymiary, limit 128 tokenów, `normalize_embeddings=True`, iloczyn skalarny jako podobieństwo kosinusowe).
* Endpointy w `app.py` (bez nadpisywania `/api/compare` z Lab 5):
  * `GET /api/status` – stan usług (`elastic: true`)
  * `GET /api/search/compare?q=...&top_k=...&fuzzy=0|1` – porównanie 3 silników; walidacja: `q` (1–200 znaków), `top_k` (1–10), `fuzzy` (`0` lub `1`) → **`400`** dla błędnych parametrów, **`503`** przy braku połączenia z Elasticsearch.

**Porównanie wyników (pozycja i wynik):**

| Zapytanie | BM25 | Elasticsearch | MiniLM |
| :--- | :--- | :--- | :--- |
| `komputer przenośny` (`top_k=3`) | brak (`[]`) | brak (`[]`) | 1. `id: 1` *Nowy procesor dla laptopów* (`0.4909`), 2. `id: 6` *Robot w magazynie* (`0.4457`), 3. `id: 4` *Aktualizacja systemu mobilnego* (`0.4281`) |
| `procesor laptopów` (`top_k=3`) | 1. `id: 1` *Nowy procesor dla laptopów* (`8.8216`) | 1. `id: 1` *Nowy procesor dla laptopów* (`13.6872`) | 1. `id: 1` *Nowy procesor dla laptopów* (`0.7659`), 2. `id: 2` *Telefon z aparatem nocnym* (`0.2907`), 3. `id: 8` *Badanie wydajności kart graficznych* (`0.2891`) |
| `procezor` (`fuzzy=0`) | brak (`[]`) | brak (`[]`) | — (nie dotyczy `fuzzy`) |
| `procezor` (`fuzzy=1`, `top_k=5`) | brak (`[]`) | 1. `id: 1` *Nowy procesor dla laptopów* (`5.9881`) | 1. `id: 6` *Robot w magazynie* (`0.2871`), 2. `id: 14` *Kolarski etap w górach* (`0.2436`), 3. `id: 11` *Turniej tenisowy w hali* (`0.1766`), 4. `id: 15` *Koszykarze awansują do finału* (`0.175`), 5. `id: 35` *Las wraca po pożarze* (`0.1703`) |

**Wnioski:**
* **Parafraza (`komputer przenośny`):** BM25 i Elasticsearch zwracają `[]` (w korpusie nie ma słów `komputer` ani `przenośny`, jest tylko `laptopów`). MiniLM trafia poprawnie w `id: 1` (`0.4909`), ale na 2. miejscu zwraca nietrafny artykuł *Robot w magazynie* (`0.4457`) — prawdopodobnie przez powtarzalne zdanie redakcyjne o technologii i urządzeniach.
* **Literówka (`procezor`):** Elasticsearch z `fuzziness: AUTO` zwraca wyłącznie trafny artykuł `id: 1` (`5.9881`) bez fałszywych trafień. MiniLM gubi sens przekręconego tokenu i zwraca niepowiązane artykuły ze sportu i środowiska (`0.17–0.29`).
* **Nieporównywalność skal:** surowych punktów BM25, Elasticsearch (`title^2`, `multi_match`, osobne pola) i podobieństwa kosinusowego MiniLM nie porównuje się liczbowo — oceniamy pozycję i trafność na tym samym pytaniu.
* **Reguła produktowa (szkic):** dla zapytań dosłownych (nazwy własne, kody, literówki) sprawdza się Elasticsearch z `fuzziness: AUTO`; dla parafraz/opisu intencji — wyszukiwanie hybrydowe (BM25/Elastic + MiniLM).

**Ewaluacja `recall@3` (5 pytań z góry oznaczonych przed testem, `top_k=3`):**

| Kategoria | Zapytanie | Cel (`id`) | BM25 | Elasticsearch | MiniLM |
| :--- | :--- | :---: | :--- | :--- | :--- |
| Tech | `komputer przenośny` | `1` | brak (`[]`) | brak (`[]`) | **#1** (`0.4909`), #2 `id: 6` (`0.4457`), #3 `id: 4` (`0.4281`) |
| Sport | `wyścig rowerowy góry` | `14` | brak (`[]`) | brak (`[]`) | **#1** (`0.6017`), #2 `id: 10` (`0.5138`), #3 `id: 16` (`0.2239`) |
| Biznes | `kredyt hipoteczny niższe raty` | `18` | **#1** (`3.301`) | **#1** (`3.3596`) | **#1** (`0.6118`), #2 `id: 22` (`0.4718`), #3 `id: 21` (`0.2751`) |
| Kultura | `przekład powieści nagroda` | `32` | **#1** (`9.9029`) | **#1** (`7.1003`) | **#1** (`0.5513`), #2 `id: 28` (`0.4609`), #3 `id: 25` (`0.3304`) |
| Środowisko | `fotowoltaika oszczędność prądu` | `38` | brak (`[]`) | brak (`[]`) | **#1** (`0.574`), #2 `id: 2` (`0.4819`), #3 `id: 8` (`0.372`) |
| **Wynik `recall@3`** | | | **`2/5 = 0.40`** | **`2/5 = 0.40`** | **`5/5 = 1.00`** |

* Uwaga do korpusu: w `articles.csv` każdy z 40 artykułów kończy się jednym szablonowym zdaniem redakcyjnym powtórzonym w parze w obrębie kategorii (20 zdań × 2). W wynikach MiniLM dla `fotowoltaika oszczędność prądu` na #2 pojawił się nietrafny *Telefon z aparatem nocnym* (`id: 2`, `0.4819`), a dla `komputer przenośny` dystans między #1 (`0.4909`) i nietrafnym #2 (`0.4457`) wynosi tylko `0.0452`.

<hr>

### Laboratorium 8 (Klasyfikacja spamu i sentymentu)

**Dane i procedura (`classifier.py`):**
* `emails.csv`: 40 wiadomości (20 `spam`, 20 `ham`, brak duplikatów) → 30 train / **10 test** (po 5 na klasę).
* `reviews.csv`: 54 opinie (po 18 `negative`, `neutral`, `positive`, brak duplikatów) → 40 train / **14 test** (4 `negative`, 5 `neutral`, 5 `positive`).
* Podział: `train_test_split(..., test_size=0.25, random_state=42, stratify=labels)`. Słownik `TfidfVectorizer(ngram_range=(1, 2))` uczony w `Pipeline` wyłącznie na części treningowej.
* Modele: `MultinomialNB`, `LogisticRegression(max_iter=1000)`, `LinearSVC`. API korzysta z `LogisticRegression` (ma `predict_proba`; `LinearSVC` jej nie posiada — `probability_estimate` nie jest skalibrowane).

**Wyniki porównania (wszystkie trzy modele osiągnęły identyczne metryki w każdym wariancie):**

| Zbiór / wariant | `test_size` | Modele | `accuracy` | `macro_f1` | Macierz pomyłek (wiersz = prawda, kol. = predykcja) |
| :--- | :---: | :--- | :---: | :---: | :--- |
| Spam (`emails.csv`) | `10` | NB / LR / Linear SVM | **`0.800`** (8/10) | **`0.800`** | `[[4, 1], [1, 4]]` (`ham`, `spam`) |
| Opinie — pełne (`reviews.csv`) | `14` | NB / LR / Linear SVM | **`0.929`** (13/14) | **`0.922`** | `[[3, 0, 1], [0, 5, 0], [0, 0, 5]]` (`negative`, `neutral`, `positive`) |
| Opinie — bez końcówek (`strip_cues=True`) | `14` | NB / LR / Linear SVM | **`0.286`** (4/14) | **`0.299`** | `[[1, 2, 1], [3, 2, 0], [4, 0, 1]]` (`negative`, `neutral`, `positive`) |

* **Analiza pomyłek (`errors`):**
  * **Opinie pełne** (komórka `[0][2] = 1`, `negative` → `positive`): *„Aktualizacja zepsuła działającą wcześniej funkcję. Oceniam zakup negatywnie.”* (`LR`: `positive 0.415`, `negative 0.342`, `neutral 0.243`). W treningu bigram `oceniam zakup` wystąpił 2 razy przy `positive` i tylko raz przy `negative`, a słowa `zepsuła`, `działającą` i `funkcję` były poza słownikiem.
  * **Spam** (`[0][1] = 1`, `ham` → `spam`): *„Nowa wersja umowy czeka na komentarze”* (`LR`: `spam 0.542`, `ham 0.458`).
  * **Spam** (`[1][0] = 1`, `spam` → `ham`): *„Odbierz darmowy bon po wpłacie opłaty aktywacyjnej”* (`LR`: `ham 0.503`, `spam 0.497`).

**Eksperyment z końcówkami (`strip_cues=True`):**
* Po ucięciu tekstu po pierwszej kropce trafność `LogisticRegression` spada z **`13/14` (`0.929`)** do **`4/14` (`0.286`)** — o **9 trafień mniej** (`64.3` p.p.). Przy 14 próbkach pojedynczy błąd przesuwa wynik o `7.14` p.p. (przy 10 mailach o `10` p.p.).
* W `reviews.csv` występują 24 unikalne końcówki (po 8 na klasę, 0 wspólnych między klasami), a wszystkie 12 końcówek ze zbioru testowego pojawia się również w treningu — np. *„Polecam ten zakup.”*, *„To była dobra decyzja.”* (`positive`), *„Nie polecam tego zakupu.”*, *„To był zły wybór.”* (`negative`), *„To opis cechy.”*, *„Podaję informację bez oceny.”* (`neutral`).
* **Wniosek:** wynik `0.929` nie jest uczciwą podstawą wdrożenia. Trzeba zebrać większy, zróżnicowany zbiór rzeczywistych opinii bez szablonowych zakończeń i pilnować, by bliskie duplikaty trafiały po jednej stronie podziału (a nie dzieliły się między train i test).
* **Dodatkowo (`CountVectorizer` zamiast TF-IDF):** pełne opinie bez zmian (`0.929` / `0.922`); na spamie `NB` `0.800`, ale `LR` spada do `0.500` (`macro_f1: 0.451`), a `Linear SVM` do `0.600` (`0.583`); bez końcówek `NB` `0.357` (`0.344`), `LR` `0.286` (`0.299`), `Linear SVM` `0.286` (`0.283`). Zmiana wektoryzatora nie naprawia słabych danych.

**Endpointy API (`app.py`):**
* `GET /api/metrics` → `200` (raport metryk, macierze pomyłek, `test_size` i listy `errors`)
* `POST /api/classify/spam` i `POST /api/classify/sentiment` → `200` (poprawny JSON), `400` (pusty tekst), `404` (nieznane zadanie), `413` (`> 4000` znaków)

<hr>

### Laboratorium 9 (Naive Bayes vs EmbeddingBag PyTorch vs MiniLM + LR)

**Konfiguracja i wspólny podział (`compare_lab9.py`):**
* Dane: `reviews.csv` bez powtarzalnych końcówek (`strip_cues=True` — tekst ucięty przed pierwszą kropką).
* Podział: `train_test_split(..., test_size=0.25, random_state=42, stratify=labels)` → 40 train / **14 test** (4 `negative`, 5 `neutral`, 5 `positive`).
* Trzy podejścia na tym samym podziale:
  * **Naive Bayes (`MultinomialNB`):** `TfidfVectorizer(ngram_range=(1, 2))` uczony wyłącznie na treningu.
  * **EmbeddingBag PyTorch:** słownik z tokenizacji `\w+` wyłącznie na treningu, `EMBEDDING_DIM = 64`, `mode="mean"`, `padding_idx=0`, warstwa `Linear(64, 64) + ReLU + Linear(64, 3)`, `Adam(lr=0.01)`, `CrossEntropyLoss`, 60 epok, `torch.manual_seed(42)`. *(Wariant `EMBEDDING_DIM = 16` pominięty.)*
  * **MiniLM + LR:** zamrożony encoder `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384 wymiary, limit 128 tokenów, `normalize_embeddings=True`); uczona wyłącznie głowica `LogisticRegression(max_iter=1000)`.

**Wyniki na 14 opiniach testowych (`EMBEDDING_DIM = 64`):**

| Model | Trafienia (`test_size=14`) | `accuracy` | `macro_f1` | Macierz pomyłek (`neg`, `neu`, `pos`) | `inference_ms` |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **Naive Bayes** | `4/14` | **`0.286`** | **`0.299`** | `[[1, 2, 1], [3, 2, 0], [4, 0, 1]]` | `0.2 ms` |
| **EmbeddingBag PyTorch** | `5/14` | **`0.357`** | **`0.366`** | `[[1, 1, 2], [2, 3, 0], [4, 0, 1]]` | `1.8 ms` |
| **MiniLM + LR** | `10/14` | **`0.714`** | **`0.715`** | `[[3, 1, 0], [0, 3, 2], [1, 0, 4]]` | `21.5 ms` |

* **Uwaga o czasie predykcji (`inference_ms`):** pomiar nie obejmuje identycznego zakresu — dla `MiniLM + LR` zawiera kodowanie 14 tekstów i klasyfikację, a dla `Naive Bayes` i `EmbeddingBag` wyłącznie predykcję na przygotowanych już cechach/tensorach (pomiar jednorazowy, bez pobierania i pierwszego ładowania wag).
* **Wnioski i rozbieżności:**
  * Kolejność modeli nie zmienia się po przejściu z `accuracy` na `macro_f1`. Przy `14` próbkach jedna pomyłka to **`7.14` p.p.** — `MiniLM + LR` wygrywa o **5 trafień** z siecią (`+35.7` p.p.) i o **6** z Bayesem (`+42.9` p.p.), ale jest ok. **`11.9×`** wolniejszy niż sama predykcja sieci i ok. **`107.5×`** niż Bayesa.
  * Przykłady rozbieżności (gdzie NB i EmbeddingBag trafiły, a MiniLM się pomylił): *„Obsługa rozwiązała problem przy pierwszym kontakcie”* (`positive` → `negative`) oraz *„Klawiatura ma układ polski”* (`neutral` → `positive`).
  * Błędy wspólne wszystkich 3 modeli: *„Cena jest za wysoka jak na tę jakość”* (`negative` → `neutral`) oraz *„Aktualizacja pojawiła się w czwartek”* (`neutral` → NB/sieć `negative`, MiniLM `positive`).
  * Sieć `EmbeddingBag` z `mode="mean"` ignoruje kolejność słów (*„produkt dobry, serwis kiepski”* i *„produkt kiepski, serwis dobry”* dają identyczną średnią wektorów). Dla *„Bateria szybko się wyczerpuje”* zwróciła `score: 1.0` — wyniki `score` nie są skalibrowane i nie porównuje się ich liczbowo między metodami.

**Plan większego testu:**
* **Źródło danych:** niezależny zbiór rzeczywistych opinii klientów (bez szablonowych końcówek) z podziałem wg czasu/źródła, obejmujący nowe kategorie produktów spoza treningu.
* **Liczebność:** minimum kilkaset przykładów na klasę w zbiorze testowym (tak by jedna pomyłka nie zmieniała wyniku o `7.14` p.p.).
* **Metryka decyzyjna dla obsługi:** `macro_f1` oraz `recall` klasy `negative` (priorytet: nie przeoczyć reklamacji/skarg) mierzone razem z opóźnieniem p95 pełnego żądania API (łącznie z tokenizacją/kodowaniem i rozgrzaniem modeli).

**Endpointy API (`app.py`):**
* `GET /api/metrics/deep` → `200` (rozdzielone od `/api/metrics` z Lab 8)
* `POST /api/predict` oraz alias `POST /api/classify/deep` → `200` (JSON z predykcjami 3 modeli), `400` (pusty tekst), `413` (`> 4000` znaków)

<hr>

### Laboratorium 10 (Integracja systemu + CP-3)

**Integracja (`app.py`, płaska struktura repo):**
* Wyciągnięto `content_recommender.py` (TF-IDF + cosine z filtrem `genre`) z commitu `a8c5442`, bez nadpisywania `recommender.py` z Lab 3.
* Rozbudowano `/api/health` (`movies=24`, `users=12`, `articles=40`, `services`) oraz dodano limity Lab 10 do `/api/search` (`q` 1–200 znaków, `top_n`/`top_k` 1–10 z zachowaniem filtra `category`).
* Nowe endpointy: `GET /api/catalog`, `GET /api/recommend/content` (+ opcjonalny `genre`), `GET /api/recommend/collaborative` (z polem `because`), `POST /api/feedback`.

**Wyniki testów API (17/17 przez `app.test_client()`):**
* `GET /api/health` → `200` (`movies: 24, users: 12, articles: 40`)
* `GET /api/catalog` → `200` (`24` filmy, `12` użytkowników)
* `GET /api/recommend/content?title=Inception&top_n=3` → `200` (Blade Runner 2049 `0.091`, The Dark Knight `0.063`, The Shining `0.059`)
* `GET /api/recommend/content?title=Inception&top_n=3&genre=sci-fi` → `200` (Blade Runner 2049 `0.091`, The Matrix `0.037`, Mad Max: Fury Road `0.034`)
* `GET /api/recommend/content?title=Inception&top_n=3&genre=nieistniejacy` → `200` (`results: []`)
* `GET /api/recommend/collaborative?user=Ania&top_n=3` → `200` (Fight Club `4.31`, because: Celina/Jacek/Kasia)
* `GET /api/search?q=procesor&top_n=3` → `200` (`count: 1`, `Nowy procesor dla laptopów`, score `4.4108`)
* `POST /api/feedback` (*„Produkt działa szybko i stabilnie”*) → `200` (`positive`, `Logistic Regression`, `probability_estimate: 0.456`)
* **Błędne wejścia:** pusty `title` (`400`), nieznany film (`404`), `top_n=0` (`400`), nieznany użytkownik (`404`), `q` > 200 znaków (`400`), pusty `text` / uszkodzony JSON (`400`), `text` > 4000 znaków (`413`).