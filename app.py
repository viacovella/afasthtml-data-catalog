from fasthtml.common import *
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --- 1. SETUP DATI (Data Science Phase) ---
def generate_mock_data(n_subs=20, n_trials=100):
    np.random.seed(42)
    
    # Dati Fenotipici
    subs = pd.DataFrame({
        'sub_id': [f"sub-{i:02d}" for i in range(1, n_subs + 1)],
        'age': np.random.randint(18, 35, n_subs),
        'gender': np.random.choice(['F', 'M', 'NB'], n_subs),
        'handedness': np.random.choice(['R', 'L'], n_subs, p=[0.9, 0.1])
    })
    
    # Dati Sperimentali (Long Format)
    records = []
    for _, sub in subs.iterrows():
        # Simuliamo: RT log-normali, Accuracy dipendente leggermente dall'RT
        rts = np.random.lognormal(mean=6.0, sigma=0.2, size=n_trials) # ~400ms mean
        accs = np.random.choice([0, 1], size=n_trials, p=[0.1, 0.9])
        
        for t_idx, (r, a) in enumerate(zip(rts, accs)):
            records.append({
                'sub_id': sub['sub_id'],
                'trial': t_idx + 1,
                'rt': round(r, 2),
                'accuracy': a
            })
            
    trials_df = pd.DataFrame(records)
    return subs, trials_df

# Generiamo i dati all'avvio
df_subs, df_trials = generate_mock_data()

# Calcoliamo la "Grand Mean" globale per i confronti
GLOBAL_MEAN_RT = df_trials['rt'].mean()
GLOBAL_MEAN_ACC = df_trials['accuracy'].mean()

# --- 2. FASTHTML APP SETUP ---
# Includiamo Pico CSS e una piccola classe custom per i container dei grafici
app, rt = fast_app(hdrs=(picolink,))

# Helper per convertire figure Plotly in HTML sicuro
def PlotlyDiv(fig):
    html_str = fig.to_html(full_html=False, include_plotlyjs='cdn', config={'displayModeBar': False})
    return Div(NotStr(html_str), style="margin-bottom: 20px;")

# --- 3. ROTTA PRINCIPALE (Dashboard) ---
@rt("/")
def get():
    # Aggregazione dati per la tabella (Pandas power!)
    summary = df_trials.groupby('sub_id').agg(
        mean_rt=('rt', 'mean'),
        mean_acc=('accuracy', 'mean')
    ).reset_index()
    
    # Uniamo i fenotipi per visualizzarli se vogliamo (qui teniamo semplice)
    summary = summary.merge(df_subs[['sub_id', 'handedness']], on='sub_id')

    # Creazione Tabella HTML
    rows = []
    for row in summary.itertuples():
        # Nota: il sub_id è un link alla pagina di dettaglio
        link = A(row.sub_id, href=f"/p/{row.sub_id}")
        
        # Coloriamo l'accuracy se è bassa (< 0.85)
        acc_style = "color: red; font-weight: bold;" if row.mean_acc < 0.85 else ""
        
        rows.append(Tr(
            Td(link),
            Td(row.handedness),
            Td(f"{row.mean_rt:.2f} ms"),
            Td(f"{row.mean_acc:.2%}", style=acc_style)
        ))

    # Grafico Globale: Boxplot RT per partecipante
    fig_rt = px.box(df_trials, x='sub_id', y='rt', title="Distribuzione RT per Partecipante")
    fig_rt.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))

    return Titled("Psych-DS Dashboard: Esperimento XYZ",
        Container(
            H2("Panoramica Partecipanti"),
            Grid( # Layout a griglia: Tabella a sinistra, Grafico a destra (su desktop)
                Div(
                    Table(
                        Thead(Tr(Th("Sub ID"), Th("Mano"), Th("Mean RT"), Th("Accuracy"))),
                        Tbody(*rows),
                        cls="striped"
                    ),
                    style="max-height: 500px; overflow-y: auto;" # Scroll se la tabella è lunga
                ),
                Div(PlotlyDiv(fig_rt))
            )
        )
    )

# --- 4. ROTTA DETTAGLIO PARTECIPANTE ---
@rt("/p/{sub_id}")
def get(sub_id: str):
    # Recupero dati specifici
    sub_meta = df_subs[df_subs['sub_id'] == sub_id].iloc[0]
    sub_trials = df_trials[df_trials['sub_id'] == sub_id]
    
    if sub_trials.empty: return Titled("Errore", P("Partecipante non trovato"))

    # Calcolo medie locali
    local_mean_rt = sub_trials['rt'].mean()
    local_mean_acc = sub_trials['accuracy'].mean()

    # --- Plot 1: Trend RT (Scatter + Line) ---
    fig_trend = px.scatter(sub_trials, x='trial', y='rt', title=f"Reaction Times: {sub_id}")
    fig_trend.add_trace(go.Scatter(x=sub_trials['trial'], y=sub_trials['rt'], mode='lines', opacity=0.3, name='Trend'))
    
    # Linea Media Partecipante (Verde)
    fig_trend.add_hline(y=local_mean_rt, line_dash="dash", line_color="green", annotation_text="Mean (Sub)")
    # Linea Media Globale (Rosso)
    fig_trend.add_hline(y=GLOBAL_MEAN_RT, line_dash="dot", line_color="red", annotation_text="Mean (All)")

    # --- Plot 2: Accuracy Rolling Mean (o raw) ---
    # Usiamo una media mobile per vedere il trend dell'accuracy nel tempo
    sub_trials['acc_rolling'] = sub_trials['accuracy'].rolling(window=10).mean()
    fig_acc = px.line(sub_trials, x='trial', y='acc_rolling', title=f"Accuracy (Rolling Avg 10 trials)")
    fig_acc.add_hline(y=GLOBAL_MEAN_ACC, line_color="red", line_dash="dot", annotation_text="Global Acc")
    fig_acc.update_yaxes(range=[0, 1.1]) # Fissiamo asse Y

    return Titled(f"Dettaglio: {sub_id}",
        Container(
            # Breadcrumb navigation
            Nav(Ul(Li(A("← Torna alla Dashboard", href="/")),
                   Li(A("Scarica CSV", href=f"/download/{sub_id}", role="button")))),
            
            # Scheda Anagrafica (Card di Pico)
            Article(
                Header(H3("Dati Fenotipici")),
                Grid(
                    P(B("Età: "), sub_meta['age']),
                    P(B("Genere: "), sub_meta['gender']),
                    P(B("Handedness: "), "Destro" if sub_meta['handedness']=='R' else "Mancino"),
                    P(B("Trials Totali: "), len(sub_trials))
                )
            ),
            
            # Visualizzazioni
            H3("Performance Task"),
            PlotlyDiv(fig_trend),
            PlotlyDiv(fig_acc)
        )
    )

# Rotta export csv data
@rt("/download/{sub_id}")
def get(sub_id: str):
    # 1. Filtra i dati
    sub_data = df_trials[df_trials['sub_id'] == sub_id]
    
    if sub_data.empty: return "Nessun dato", 404
    
    # 2. Converti in CSV (stringa)
    csv_content = sub_data.to_csv(index=False)
    
    # 3. Restituisci come file scaricabile
    # Impostando i headers corretti, il browser capisce che deve scaricare il file
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="data_{sub_id}.csv"'}
    )


if __name__ == '__main__':
    # host='0.0.0.0' è fondamentale per Docker
    # port=5001 è la default, ma meglio esplicitarla
    serve(host='0.0.0.0', port=5001)