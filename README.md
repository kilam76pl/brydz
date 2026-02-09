# Brydż Online

Aplikacja webowa do gry w brydża przeciwko zaawansowanemu AI opartemu na sieciach neuronowych.

## Funkcje

- ✓ Pełna gra w brydża z licytacją i rozgrywką
- ✓ Zaawansowane AI (Ben Engine) z sieciami neuronowymi
- ✓ Trzy poziomy trudności (Easy, Medium, Hard)
- ✓ System podpowiedzi dla graczy
- ✓ Intuicyjny interfejs użytkownika

## Technologie

- **Backend:** Python 3.9+, Flask 3.0
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **AI Engine:** Ben (oddzielny serwis)
- **Biblioteka:** bridgebots (struktury danych brydżowych)

## Instalacja

### 1. Sklonuj repozytorium

```bash
git clone <repository-url>
cd brydz
```

### 2. Stwórz wirtualne środowisko

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Zainstaluj zależności

```bash
pip install -r requirements.txt
```

### 4. Skonfiguruj zmienne środowiskowe

Edytuj plik `.env` i ustaw zmienne (jeśli potrzebne):

```
SECRET_KEY=your-secret-key
BEN_API_URL=http://localhost:8085
```

### 5. Uruchom aplikację

```bash
# Development mode
flask run

# Lub bezpośrednio
python app.py
```

Aplikacja będzie dostępna pod adresem: http://localhost:5000

## Ben Engine Setup (AI)

Ben Engine to zaawansowany silnik AI oparty na sieciach neuronowych. Jest wymagany dla pełnej funkcjonalności aplikacji.

### Szybkie sprawdzenie statusu

```bash
python3 check_ben.py
```

Ten script sprawdzi czy Ben Engine jest uruchomiony i dostępny.

### Instalacja Ben Engine

**Wymagania:**
- Python 3.9+ (osobne środowisko od aplikacji Flask)
- TensorFlow 2.16+
- ~2GB RAM dla modeli
- Conda (rekomendowane) lub venv

**Krok 1: Sklonuj repozytorium Ben**

```bash
git clone https://github.com/lorserker/ben.git
cd ben
```

**Krok 2: Stwórz dedykowane środowisko Python**

Opcja A - Conda (rekomendowane):
```bash
conda create -n ben python=3.9
conda activate ben
```

Opcja B - venv:
```bash
python3.9 -m venv ben_env
# Windows
ben_env\Scripts\activate
# Linux/Mac
source ben_env/bin/activate
```

**Krok 3: Zainstaluj zależności**

```bash
# TensorFlow
pip install tensorflow==2.16.1

# Inne wymagane biblioteki (sprawdź requirements.txt w repo Ben)
pip install -r requirements.txt
```

**Krok 4: Pobierz modele AI**

Ben wymaga wstępnie wytrenowanych modeli. Sprawdź dokumentację Ben dla szczegółów:
- Modele są dostępne w publicznym GCP bucket
- Lub możesz użyć domyślnych modeli dołączonych do repo

**Krok 5: Uruchom Ben API server**

```bash
python gameapi.py
```

Ben powinien uruchomić się na `http://localhost:8085`

Powinieneś zobaczyć:
```
* Running on http://0.0.0.0:8085/
```

### Weryfikacja instalacji

W osobnym terminalu (z aktywowanym środowiskiem aplikacji Flask):

```bash
python3 check_ben.py
```

Jeśli Ben działa poprawnie, zobaczysz:
```
[+] Ben Engine is RUNNING and accessible!
[SUCCESS] Ben Engine integration is ready!
```

### Troubleshooting

**Problem: Ben nie startuje**
- Sprawdź czy masz zainstalowany TensorFlow 2.16+
- Upewnij się że używasz Python 3.9+
- Sprawdź logi błędów w konsoli

**Problem: Connection refused na porcie 8085**
- Sprawdź czy Ben faktycznie działa (`ps aux | grep gameapi`)
- Sprawdź czy firewall nie blokuje portu 8085
- Spróbuj użyć `http://127.0.0.1:8085` zamiast localhost

**Problem: Brak modeli AI**
- Pobierz modele według instrukcji w repo Ben
- Upewnij się że są w odpowiednim katalogu

### Praca bez Ben Engine

Aplikacja **będzie działać** nawet jeśli Ben nie jest uruchomiony. W takim przypadku:
- AI gracze będą używać prostych fallback ruchów
- Funkcja podpowiedzi będzie ograniczona
- Nie będzie zaawansowanej analizy pozycji

Ben jest rekomendowany dla pełnego doświadczenia gry.

## Struktura Projektu

```
brydz/
├── app.py                  # Entry point
├── config.py               # Konfiguracja
├── requirements.txt        # Zależności Python
├── app/
│   ├── __init__.py        # Flask app factory
│   ├── models/            # Modele danych
│   ├── services/          # Logika biznesowa
│   ├── routes/            # Flask routes/blueprints
│   ├── templates/         # Szablony HTML
│   ├── static/            # CSS, JS, obrazy
│   └── utils/             # Narzędzia pomocnicze
└── tests/                 # Testy
```

## Status Rozwoju

### ✅ Etap 1: Fundament (Zakończony)
- Struktura projektu
- Flask app factory
- Podstawowe templates i routing
- Session management (filesystem)

### ✅ Etap 2: Modele i Generator (Zakończony)
- GameState model - kompletne zarządzanie stanem gry
- Player model - gracze i karty
- Scoring utilities - Rubber Bridge scoring
- Deal generator - losowe rozdania
- 14 testów jednostkowych

### ✅ Etap 3: Integracja Ben Engine (Zakończony)
- BenClient service - komunikacja z Ben API
- Error handling i retry logic
- Fallback behavior gdy Ben niedostępny
- Health check i monitoring
- check_ben.py helper script
- 10 testów jednostkowych

### 🚧 Etap 4: Serwisy Gry (Następny)
- BiddingService - zarządzanie licytacją
- PlayService - zarządzanie rozgrywką
- HintService - system podpowiedzi
- DifficultyService - poziomy trudności AI

### ⏳ Kolejne Etapy
- Etap 5: UI Licytacji
- Etap 6: UI Rozgrywki
- Etap 7: Styling i UX
- Etap 8: Testy i Deployment

## Testowanie

```bash
# Uruchom testy
pytest

# Z coverage
pytest --cov=app tests/
```

## Licencja

Projekt edukacyjny

## Autorzy

Utworzone przy pomocy Claude Code
