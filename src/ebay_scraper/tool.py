from .scraper import fetch_sold_prices

EBAY_TOOL_DEFINITION = {
    "name": "buscar_precios_ebay",
    "description": (
        "Busca ventas completadas (sold listings) reales en eBay para una query dada y "
        "devuelve estadísticas de precio (mínimo, máximo, mediana) sobre los resultados "
        "encontrados. Usa esta tool cuando ya hayas identificado el cromo/carta y necesites "
        "datos reales de mercado para tasar su valor. Construye la query combinando jugador, "
        "edición/año y variante si la conoces, de la forma más específica posible para obtener "
        "resultados relevantes (ej. 'Messi 2026 mundial panini brillante'). Los resultados se "
        "filtran automáticamente para descartar lotes, álbumes completos y otros listings que "
        "no sean un único cromo a la venta — pasa en must_contain el nombre del jugador para "
        "además descartar coincidencias falsas de otros jugadores."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Términos de búsqueda para eBay, en inglés o español, lo más específicos posible.",
            },
            "must_contain": {
                "type": "array",
                "items": {"type": "string"},
                "description": (
                    "Términos (normalmente el nombre o apellido del jugador) que el título "
                    "del listing debe contener al menos uno para considerarse relevante. "
                    "Ayuda a descartar resultados de otros jugadores que matchearon por "
                    "palabras sueltas de la query."
                ),
            },
        },
        "required": ["query"],
    },
}


def run_tool(tool_name: str, tool_input: dict) -> dict:
    if tool_name == "buscar_precios_ebay":
        return fetch_sold_prices(
            tool_input["query"], must_contain=tool_input.get("must_contain")
        )
    raise ValueError(f"Tool desconocida: {tool_name}")
