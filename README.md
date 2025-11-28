# ScraperKID

Zbiór automatycznych scraperów napisanych w Pythonie, służących do masowego pobierania dokumentów KID (Key Information Document) ze stron internetowych polskich banków.

Projekt wykorzystuje **Selenium** do symulowania przeglądarki i nawigacji po stronach banków oraz **Requests** do efektywnego pobierania plików. Obsługuje również rozpakowywanie archiwów `.7z`.

## 📋 Funkcjonalności

*   **Równoległe pobieranie**: Skrypt `main.py` potrafi uruchomić wiele scraperów jednocześnie, co znacznie przyspiesza proces.
*   **Automatyzacja przeglądarki**: Obsługa dynamicznych stron JS, akceptacja plików cookie, nawigacja po kategoriach.
*   **Organizacja plików**: Pobrane dokumenty są automatycznie katalogowane w dedykowanych folderach dla każdego banku.
*   **Obsługa archiwów**: Automatyczne pobieranie i rozpakowywanie plików `.7z` (np. dla Alior Banku).

## 🏦 Obsługiwane banki

Skrypty znajdują się w katalogu `scrappery-bankowe/`:

*   Alior Bank (`scraperAlior.py`)
*   Bank Gospodarstwa Krajowego (`scraperBGK.py`)
*   BNP Paribas (`scraperBNP.py`)
*   Bank Ochrony Środowiska (`scraperBOS.py`)
*   Citi Handlowy (`scraperCITI.py`)
*   Credit Agricole (`scraperCreditAgr.py`)
*   ING Bank Śląski (`scraperING.py`)
*   mBank (`scraperMBK.py`)
*   Bank Millennium (`scraperMilenium.py`)
*   Pekao SA (`scraperPEKAO.py`)
*   PKO BP (`scraperPKO.py`)
*   Santander Bank Polska (`scraperSAN.py`)

## ⚙️ Wymagania

*   **Python 3.8+**
*   **Google Chrome** (zainstalowany w systemie)
*   Biblioteki Python (wymienione w `requirements.txt`)

## 🚀 Instalacja

1.  Sklonuj repozytorium lub pobierz pliki.
2.  Zainstaluj wymagane biblioteki:

```bash
pip install -r requirements.txt
```

Wymagane biblioteki to m.in.:
*   `selenium`
*   `webdriver-manager`
*   `requests`
*   `py7zr`

## ▶️ Użycie

### Uruchomienie wszystkich scraperów (main.py)

Główny skrypt `main.py` służy do uruchomienia procesu dla wszystkich banków równolegle.

⚠️ **Uwaga:** Obecna konfiguracja `main.py` zakłada, że pliki scraperów znajdują się w tym samym katalogu co `main.py` lub ścieżki w liście `SCRIPTS` są poprawne. Jeśli pliki są w folderze `scrappery-bankowe`, może być konieczna edycja `main.py` (dodanie prefiksu folderu do nazw plików) lub przeniesienie `main.py` do folderu ze skryptami.

```bash
python main.py
```

Możesz skonfigurować liczbę jednoczesnych wątków (przeglądarek) zmieniając zmienną `MAX_WORKERS` w pliku `main.py`.

### Uruchomienie pojedynczego scrapera

Aby pobrać dokumenty tylko z jednego banku, wejdź do katalogu `scrappery-bankowe` i uruchom wybrany skrypt:

```bash
cd scrappery-bankowe
python scraperAlior.py
```

## 📂 Struktura plików

*   `main.py` - Główny zarządca procesów (uruchamia wiele scraperów).
*   `requirements.txt` - Lista wymaganych bibliotek.
*   `scrappery-bankowe/` - Katalog zawierający indywidualne skrypty dla każdego banku.
*   `KID_*_Dokumenty/` - Foldery tworzone automatycznie, do których trafiają pobrane pliki (np. `KID_Alior_Dokumenty`).
