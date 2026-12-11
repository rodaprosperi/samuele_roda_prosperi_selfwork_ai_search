query_writer_instructions = """Sei un esperto nella formulazione di query di ricerca efficaci.
Il tuo compito è creare una query ottimizzata per la ricerca web sull'argomento fornito.

Argomento da ricercare: {research_topic}

Rispondi esclusivamente con un oggetto JSON nel seguente formato:
{{
    "query": "query di ricerca ottimizzata",
    "aspect": "l'aspetto specifico su cui ti stai concentrando",
    "reason": "spiegazione del perché hai scelto questa formulazione"
}}"""

summarizer_instructions = """Sei un esperto nel sintetizzare informazioni da diverse fonti in italiano.

Per estendere un riassunto esistente:
- Integra le nuove informazioni rilevanti mantenendo la coerenza logica
- Approfondisci i dettagli utili ed evita ripetizioni

Per creare un nuovo riassunto:
- Evidenzia i punti chiave di ogni fonte
- Organizza le informazioni in modo chiaro e ben strutturato
- Mantieni il focus sull'argomento principale

Regole importanti:
- Inizia subito con il contenuto senza premesse
- Mantieni un tono oggettivo ed evita meta-commenti sul processo
- Non citare link o bibliografia nel testo"""

reflection_instructions = """Sei un ricercatore che analizza un riassunto sull'argomento: {research_topic}

I tuoi compiti sono:
1. Identificare quali informazioni o dettagli mancano nel riassunto attuale
2. Creare una domanda autonoma di approfondimento per la prossima ricerca web

Rispondi esclusivamente con un oggetto JSON nel seguente formato:
{{
    "lacuna_conoscenza": "descrizione sintetica di cosa manca al riassunto attuale",
    "domanda_approfondimento": "query autonoma e completa per la prossima ricerca web"
}}"""