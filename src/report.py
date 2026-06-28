import json
import re

from card_identifier.client import get_client
from card_identifier.identify import identify_card
from ebay_scraper.tool import EBAY_TOOL_DEFINITION, run_tool

MODEL = "claude-sonnet-4-6"
MAX_TOOL_ITERATIONS = 4

REPORT_SYSTEM_PROMPT = """Eres un tasador de cromos de fútbol. Te paso la identificación \
ya hecha de un cromo (jugador, año, editorial, variante, número, confianza). Tu trabajo es \
usar la tool "buscar_precios_ebay" para obtener datos reales de mercado y, con eso, generar \
un informe final de valoración.

Construye una query de búsqueda específica combinando jugador + año/edición + variante si \
la conoces. Si la primera búsqueda no encuentra resultados o son muy pocos (menos de 3), \
prueba una query más genérica (ej. quitando la variante o usando solo jugador + año) antes \
de rendirte.

Pasa siempre "must_contain" con el nombre y/o apellido del jugador, para que el scraper \
descarte resultados de otros jugadores que matchearon la query por palabras sueltas \
(ej. "panini" o el año). Los lotes, álbumes completos y sets se descartan automáticamente.

Cuando tengas los datos de precios (o confirmes que no hay datos suficientes tras intentarlo), \
responde SOLO con este JSON dentro de un tag <respuesta_json>, sin nada más fuera de él:

<respuesta_json>
{
  "carta_identificada": { ... el objeto de identificación que te pasé ... },
  "precios_ebay": {
    "minimo": float o null,
    "maximo": float o null,
    "mediana": float o null,
    "ventas_analizadas": int,
    "periodo": "ventas completadas recientes en eBay"
  },
  "valoracion_estimada": "$X - $Y" o null,
  "confianza": "alta" | "media" | "baja" | "nula",
  "error": str o null
}
</respuesta_json>

La "confianza" final debe considerar tanto la confianza de la identificación de la carta \
como la cantidad/calidad de ventas encontradas en eBay. Si no se identificó la carta \
(confianza "nula" en la identificación), no llames a la tool: responde directamente con \
error explicando que no se pudo identificar el cromo."""

RESPUESTA_RE = re.compile(r"<respuesta_json>(.*?)</respuesta_json>", re.DOTALL)


def _error_report(carta: dict, mensaje: str) -> dict:
    return {
        "carta_identificada": carta,
        "precios_ebay": None,
        "valoracion_estimada": None,
        "confianza": "nula",
        "error": mensaje,
    }


def analyze_card(image_path: str, tags: dict | None = None, notes: str = "") -> dict:
    carta = identify_card(image_path, tags=tags, notes=notes)
    carta = {k: v for k, v in carta.items() if k != "_cache_metrics"}

    if carta.get("confianza") == "nula":
        return _error_report(carta, carta.get("error") or "No se pudo identificar el cromo.")

    client = get_client()
    messages = [
        {
            "role": "user",
            "content": (
                "Identificación del cromo:\n" + json.dumps(carta, ensure_ascii=False)
            ),
        }
    ]

    for _ in range(MAX_TOOL_ITERATIONS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1536,
            system=REPORT_SYSTEM_PROMPT,
            tools=[EBAY_TOOL_DEFINITION],
            messages=messages,
        )

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            text_blocks = [b.text for b in response.content if b.type == "text"]
            raw_text = "\n".join(text_blocks)
            match = RESPUESTA_RE.search(raw_text)
            if not match:
                return _error_report(
                    carta, f"El modelo no devolvió <respuesta_json>: {raw_text[:300]}"
                )
            try:
                return json.loads(match.group(1).strip())
            except json.JSONDecodeError:
                return _error_report(carta, f"JSON final inválido: {raw_text[:300]}")

        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            result = run_tool(block.name, block.input)
            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )
        messages.append({"role": "user", "content": tool_results})

    return _error_report(carta, "Se alcanzó el límite de iteraciones de tool use sin respuesta final.")
