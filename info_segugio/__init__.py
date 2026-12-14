import json
import re
import chainlit as cl
from openai import OpenAI
from tavily import TavilyClient
from datetime import datetime
from config import Config
from prompts import (
    query_writer_instructions,
    summarizer_instructions,
    reflection_instructions,
)

client = OpenAI(base_url=Config.AI_API_URL, api_key=Config.AI_API_KEY)


def _parse_json(raw_text: str) -> dict:
    """Estrae e converte in dizionario un output JSON anche se racchiuso in blocchi markdown."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text.strip(), flags=re.IGNORECASE)
    return json.loads(cleaned)


def llm(
    developer_prompt: str,
    user_prompt: str,
    temperature: float = 0,
    output_formatter={"type": "json_object"},
) -> str:
    kwargs = {
        "model": Config.LLM_MODEL_LOW,
        "messages": [
            {"role": "system", "content": developer_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
    }
    if output_formatter is not None:
        kwargs["response_format"] = output_formatter

    response = client.chat.completions.create(**kwargs)
    return response.choices[0].message.content


def optimize_search_query(research_topic: str) -> dict:
    """Genera una query web ottimizzata e ancorata alla data odierna."""
    current_date = datetime.now().strftime("%d/%m/%Y")
    formatted_prompt = query_writer_instructions.format(
        research_topic=research_topic,
        current_date=current_date,
    )
    result = llm(
        formatted_prompt,
        f"Oggi è il {current_date}. Genera una query aggiornata per trovare le ultime notizie.",
    )
    return _parse_json(result)


def _format_content(result: dict) -> str:
    return (
        f"Fonte: {result.get('title', '')}\n"
        f"URL: {result.get('url', '')}\n"
        f"Contenuto più rilevante: {result.get('content', '')}\n\n"
    )


def web_research(search_query: str) -> dict:
    """Esegue la ricerca web tramite Tavily e restituisce titoli e contenuti formattati."""
    tavily_client = TavilyClient(api_key=Config.TAVILY_API_KEY)
    response = tavily_client.search(
        query=search_query,
        max_results=3,
        include_raw_content=False,
    )
    results = response.get("results", [])
    titles = [result.get("title", "") for result in results]
    contents = [_format_content(result) for result in results]
    return {
        "sources_gathered": titles,
        "web_research_results": contents,
    }


def summarize_sources(
    web_research_results: list[str],
    research_topic: str,
    running_summary: str | None = None,
) -> str:
    """Sintetizza i risultati della ricerca estendendo eventuale riassunto precedente."""
    current_date = datetime.now().strftime("%d/%m/%Y")
    current_results = "\n".join(web_research_results)

    if running_summary:
        message = (
            f"Data odierna: {current_date}\n"
            f"Estendi questo riassunto: {running_summary}\n\n"
            f"Con questi nuovi risultati: {current_results}\n"
            f"Sul tema: {research_topic}"
        )
    else:
        message = (
            f"Data odierna: {current_date}\n"
            f"Genera un riassunto di questi risultati: {current_results}\n"
            f"Sul tema: {research_topic}"
        )

    return llm(summarizer_instructions, message, temperature=0.2, output_formatter=None)


def reflect_on_summary(research_topic: str, running_summary: str) -> dict:
    """Analizza il riassunto corrente e genera una domanda di approfondimento."""
    current_date = datetime.now().strftime("%d/%m/%Y")
    formatted_prompt = reflection_instructions.format(
        research_topic=research_topic,
        current_date=current_date,
    )
    result = llm(
        formatted_prompt,
        f"Oggi è il {current_date}. Identifica una lacuna e genera una domanda aggiornata per la prossima ricerca basandoti su: {running_summary}",
    )
    return _parse_json(result)


@cl.on_message
async def main(message: cl.Message):
    # Fase 1: Generazione della query iniziale
    user_message = message.content
    osq = optimize_search_query(user_message)

    query = osq.get("query", user_message)
    aspect = osq.get("aspect", "")
    reason = osq.get("reason", "")

    await cl.Message(
        author="system_assistant",
        content=(
            f"**Query di ricerca ottimizzata:**\n{query}\n\n"
            f"**Mi sono soffermato su questo aspetto:**\n{aspect}\n\n"
            f"**Per questo motivo:**\n{reason}"
        ),
    ).send()

    # Fase 2: Ciclo iterativo di ricerca, sintesi e riflessione
    running_summary = None
    max_cycles = 3

    while True:
        # Esegui la ricerca web
        results = web_research(query)
        titles = "\n".join(f"- {t}" for t in results["sources_gathered"])

        await cl.Message(
            author="system_assistant",
            content=f"**Fonti trovate:**\n{titles}",
        ).send()

        # Genera o aggiorna il riassunto
        summary = summarize_sources(
            results["web_research_results"], user_message, running_summary
        )
        running_summary = summary

        await cl.Message(
            author="system_assistant",
            content=f"**Riassunto attuale:**\n{summary}",
        ).send()

        # Se abbiamo finito i cicli, esci prima di riflettere ulteriormente
        max_cycles -= 1
        if max_cycles <= 0:
            break

        # Genera la prossima query di approfondimento
        ros = reflect_on_summary(user_message, summary)
        query = ros.get("domanda_approfondimento", f"Dimmi di più su {user_message}")
        lacuna_conoscenza = ros.get("lacuna_conoscenza", "")

        await cl.Message(
            author="system_assistant",
            content=(
                f"**Prossima ricerca:**\n{query}\n\n"
                f"**Mi sono soffermato su questo perché:**\n{lacuna_conoscenza}"
            ),
        ).send()

    # Fase 3: Invio del risultato finale
    await cl.Message(
        author="segugio_assistant",
        content=f"**Risposta alla tua domanda:**\n{user_message}\n\n**Risposta finale:**\n{running_summary}",
    ).send()