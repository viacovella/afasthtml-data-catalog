# FastHTML Dashboard PoC
Proof of concept per un data-catalog interattivo usando fastHTML

## 🤖 AI Disclaimer
Nota sulla generazione del codice: Questo progetto è stato sviluppato con il supporto di Google Gemini in qualità di AI Thought Partner. Il codice è stato ideato, revisionato e validato da un essere umano, ma parti dell'implementazione e della documentazione sono state co-create o suggerite dall'intelligenza artificiale per esplorare le capacità del framework FastHTML.


## 🎯 Goal
L'applicazione simula una dashboard per sfogliare esperimenti di psicologia cognitiva.

* Generazione Dati: Simula dataset di esperimenti (Reaction Times & Accuracy) con Pandas/Numpy.

* Dashboard Interattiva: Visualizza tabelle riassuntive e boxplot globali.

* Dettaglio Partecipante: Drill-down sui singoli soggetti con visualizzazioni temporali (Plotly) e metadati.

* Export: Funzionalità per scaricare i dati grezzi in CSV.

## 🛠 Tech Stack
* Framework Web: FastHTML (basato su Starlette/Uvicorn)

* Frontend Engine: HTMX (gestito automaticamente da FastHTML)

* Styling: Pico.css (integrato)

* Data Manipulation: Pandas, Numpy

* Visualization: Plotly Express

* Deployment: Docker

## 🚀 Quick Start
1. Esecuzione Locale (Python)

```Bash
# 1. Clona il repository
git clone https://github.com/tuo-username/fasthtml-psych-ds.git
cd fasthtml-psych-ds

# 2. Crea un virtual environment
python -m venv venv
source venv/bin/activate  # Su Windows: venv\Scripts\activate

# 3. Installa le dipendenze
pip install -r requirements.txt

# 4. Avvia l'app
python app.py
L'app sarà disponibile su: http://localhost:5001
```
2. Esecuzione con Docker 🐳
Se non vuoi gestire ambienti Python locali, usa Docker:
```Bash
# 1. Costruisci l'immagine
docker build -t data-catalog-app .

# 2. Esegui il container (mappa la porta 5001)
docker run -p 5001:5001 data-catalog-app
```

## 📂 Struttura del Progetto
* app.py: L'intera applicazione (Logica Dati + Logica UI + Routing).

* requirements.txt: Dipendenze del progetto.

* Dockerfile: Configurazione per il deployment containerizzato.
