# Raport porównawczy — Moduł 03 (CP-2): Wyszukiwanie i ranking

**Autorzy:** FL & KF  
**Korpus:** `articles.csv` (40 artykułów, 5 kategorii po 8 tekstów: Tech, Sport, Biznes, Kultura, Środowisko)  
**Kod:** `search_engine.py`, `search.py`, `check_index.py`, `compose.yaml`, `app.py`

---

## 1. Porównanie metod

| Cecha | Własny BM25 (`search_engine.py`) | Elasticsearch 9.5.4 (`compose.yaml`) | MiniLM (`search.py`) |
| :--- | :--- | :--- | :--- |
| **Zasada działania** | Indeks odwrócony + BM25 (`k1=1.2`, `b=0.75`, Lucene IDF) | `multi_match` (`best_fields`) na osobnych polach `title^2` i `text` | Embeddingi 384-D (`paraphrase-multilingual-MiniLM-L12-v2`), podobieństwo kosinusowe |
| **Indeksowane pola** | `title + text` jako jeden dokument | `title` (waga `^2`), `text`, `source` (`keyword`) | `title + ". " + text` (CPU, limit 128 tokenów, normalizacja L2) |
| **Odmiany i parafrazy** | Brak (ścisłe tokeny, `urządzenia` ≠ `urządzeń`) | Brak w domyślnym analizatorze | Tak (zwraca bliskie semantycznie dokumenty mimo 0 wspólnych słów) |
| **Tolerancja literówek** | Brak (sugestie `get_close_matches`, `cutoff=0.72`) | Tak, opcjonalne `fuzziness: AUTO` | Słaba (literówka rozbija token i zwraca przypadkowe `top_k`) |
| **Skala wyniku** | Nieograniczona (nie jest prawdopodobieństwem) | Nieograniczona (zależna od wag pól i IDF) | `[-1, 1]` (kosinus po normalizacji) |
| **Koszt / zależności** | Python stdlib, uruchamia się natychmiast | Kontener Docker (`127.0.0.1:9207`, limit 1 GB RAM, lokalnie bez TLS/auth) | Ok. 470 MB wag (pobierane raz), `sentence-transformers` na CPU |

> **Uwaga metodologiczna:** surowych punktów BM25, Elasticsearch i MiniLM **nie można porównywać liczbowo**, ponieważ każdy silnik ma inną reprezentację pól, tokenizację i funkcję punktującą. Porównujemy wyłącznie **pozycję i trafność** na tym samym zapytaniu.

---

## 2. Jedno zapytanie w trzech silnikach i literówka

**Parafraza — `komputer przenośny` (`top_k=3`, cel: `id: 1` *Nowy procesor dla laptopów*):**

| Pozycja | BM25 | Elasticsearch (`fuzzy=0`) | MiniLM |
| :---: | :--- | :--- | :--- |
| 1 | brak (`[]`) | brak (`[]`) | `id: 1` *Nowy procesor dla laptopów* (`0.4909`) |
| 2 | — | — | `id: 6` *Robot w magazynie* (`0.4457`) — **nietrafny** |
| 3 | — | — | `id: 4` *Aktualizacja systemu mobilnego* (`0.4281`) — luźno powiązany |

W korpusie nie występują słowa *komputer* ani *przenośny* (jest wyłącznie forma *laptopów*), więc BM25 i Elasticsearch zwracają puste listy. MiniLM poprawnie umieszcza `id: 1` na 1. miejscu, jednak różnica do nietrafnego #2 (*Robot w magazynie*) wynosi zaledwie **`0.0452`**.

**Zapytanie dosłowne — `procesor laptopów` (`top_k=3`):** wszystkie 3 silniki stawiają `id: 1` na 1. miejscu (BM25: `8.8216`, Elastic: `13.6872`, MiniLM: `0.7659`, gdzie #2 to `id: 2` z `0.2907`).

**Literówka — `procezor` (`top_k=5`):**
* **`fuzzy=0`:** BM25 `[]`, Elasticsearch `[]`.
* **`fuzzy=1` (`fuzziness: AUTO`):** Elasticsearch trafia bezbłędnie w `id: 1` *Nowy procesor dla laptopów* (`5.9881`) bez fałszywych trafień (*„procezor”* ma 8 znaków, więc `AUTO` pozwala na 2 zmiany; ta literówka to 1 zamiana). MiniLM dla tego samego hasła zwraca losowe artykuły (*Robot w magazynie* `0.2871`, *Kolarski etap w górach* `0.2436`, *Turniej tenisowy w hali* `0.1766`, *Koszykarze awansują do finału* `0.175`, *Las wraca po pożarze* `0.1703`).

---

## 3. Ewaluacja `recall@3` (5 pytań ustalonych przed uruchomieniem)

| Kategoria | Zapytanie | Cel (`id`) | BM25 | Elastic | MiniLM (top 3: `#1`, `#2`, `#3`) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Tech | `komputer przenośny` | `1` | 0 (`[]`) | 0 (`[]`) | **1** (`#1: id 1` `0.4909`, `id 6` `0.4457`, `id 4` `0.4281`) |
| Sport | `wyścig rowerowy góry` | `14` | 0 (`[]`) | 0 (`[]`) | **1** (`#1: id 14` `0.6017`, `id 10` `0.5138`, `id 16` `0.2239`) |
| Biznes | `kredyt hipoteczny niższe raty` | `18` | **1** (`#1: 3.301`) | **1** (`#1: 3.3596`) | **1** (`#1: id 18` `0.6118`, `id 22` `0.4718`, `id 21` `0.2751`) |
| Kultura | `przekład powieści nagroda` | `32` | **1** (`#1: 9.9029`) | **1** (`#1: 7.1003`) | **1** (`#1: id 32` `0.5513`, `id 28` `0.4609`, `id 25` `0.3304`) |
| Środowisko | `fotowoltaika oszczędność prądu` | `38` | 0 (`[]`) | 0 (`[]`) | **1** (`#1: id 38` `0.574`, `id 2` `0.4819`, `id 8` `0.372`) |
| **Średnia `recall@3`** | | | **`2/5 = 0.40`** | **`2/5 = 0.40`** | **`5/5 = 1.00`** |

**Obserwacje:**
* BM25 i Elastic odzyskały `id: 18` wyłącznie dzięki jednemu wspólnemu tokenowi (*raty*; *kredyt* ≠ *kredytów*).
* MiniLM osiągnął `1.00` na małym, czysto podzielonym korpusie, lecz zawsze zwraca `top_k` wyników — stąd nietrafiony `id: 2` (*Telefon z aparatem nocnym*, `0.4819`) na #2 dla *„fotowoltaika oszczędność prądu”*.
* Każdy artykuł w `articles.csv` zawiera 1 powtarzalne zdanie redakcyjne (20 zdań × 2 w obrębie kategorii), co sztucznie zbliża pary artykułów (np. `14/10`, `18/22`, `32/28`). Po każdej zmianie korpusu indeksy są migawką i wymagają przebudowy (restart procesu + usunięcie `isi_articles_v1` w Elasticsearch).

---

## 4. Schemat systemu i decyzja produktowa

```text
                      ┌──────────────────────────┐
                      │       articles.csv       │
                      │  (40 artykułów, źródło)  │
                      └─────────────┬────────────┘
             ┌──────────────────────┼──────────────────────┐
             ▼                      ▼                      ▼
  ┌───────────────────┐  ┌─────────────────────┐  ┌───────────────────┐
  │ Indeks odwrócony  │  │   Elasticsearch     │  │ Wektory MiniLM    │
  │   (BM25, RAM)     │  │ (isi_articles_v1,   │  │ (384-D, CPU,      │
  │                   │  │  title^2, fuzzy)    │  │  norm. L2, RAM)   │
  └─────────┬─────────┘  └──────────┬──────────┘  └─────────┬─────────┘
            │                       │                       │
            └───────────────┬───────┴───────┬───────────────┘
                            ▼               ▼
                  GET /api/search     GET /api/search/compare?q=...&fuzzy=0|1
                  (BM25 + sugestie)   (walidacja 400 / brak ES -> 503)
                            │               │
                            └───────┬───────┘
                                    ▼
                        Fuzja rankingu (np. RRF)
                        + próg podobieństwa cosinusowego
                        (opcjonalnie: PageRank jako sygnał globalny)
```

**Rekomendacja (wyszukiwanie hybrydowe):**
1. **Dokładne słowa, kody modeli, nazwy własne, literówki** → **Elasticsearch (`multi_match`, `fuzziness: AUTO`)** lub BM25 (bez fałszywych dopasowań na literówkach typu `procezor`, `id: 1` na #1 bez szumu).
2. **Parafrazy i opis intencji** → **MiniLM** (`recall@3 = 1.00` vs `0.40` dla metod leksykalnych), ale **z progiem odcięcia** podobieństwa kosinusowego i połączeniem z wynikiem leksykalnym, żeby wyeliminować losowe trafienia z końca listy.
3. **Sygnał autorytetu (PageRank):** w systemie produkcyjnym PageRank liczy się raz dla całego grafu linków (niezależnie od zapytania) i można go łączyć z trafnością BM25/hybrydową dopiero na etapie końcowego sortowania.