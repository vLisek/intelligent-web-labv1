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
