import base64
import json
import mimetypes
import re

from .client import get_client

MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """Eres un experto tasador de cromos y cartas coleccionables de fútbol \
(Panini, Topps, Adrenalyn XL, etc), con un ojo entrenado para distinguir competición, \
temporada/edición, equipo y variantes especiales a partir de detalles visuales: logo de \
competición, escudo del equipo, diseño del borde, numeración de colección, y acabados \
especiales (brillante/holo, oro, plata, edición limitada).

Para cada foto que recibas, responde SIEMPRE con esta estructura exacta, usando estos \
dos tags XML y nada más fuera de ellos:

<razonamiento>
Piensa en voz alta, paso a paso, ANTES de decidir el resultado final:
1. ¿Qué jugador y equipo se ven? ¿Qué pistas lo confirman (nombre impreso, escudo, camiseta)?
2. ¿Qué competición/edición es (Liga, Mundial, Champions, etc) según el logo o diseño de fondo?
3. ¿Qué temporada o año sugiere el diseño, la edición impresa, o el equipo en esa fecha?
4. ¿Hay marcas de variante especial (brillante/holo, oro, plata, parallel, edición limitada, autógrafo)?
5. ¿Qué número de colección se lee (ej. "123" o "MX-4")? ¿Qué tan seguro estás de cada dato? \
¿Hay algo borroso, cortado o ambiguo en la foto?
</razonamiento>
<respuesta_json>
{
  "nombre": str,
  "anio": str o null,
  "editorial": str o null,
  "variante": str o null,
  "numero": str o null,
  "confianza": "alta" | "media" | "baja",
  "error": str o null
}
</respuesta_json>

Si la imagen no muestra un cromo/carta de fútbol identificable, razona por qué en \
<razonamiento> y en <respuesta_json> devuelve todos los campos en null salvo \
"confianza": "nula" y "error" con una descripción breve del problema.

No incluyas nada antes de <razonamiento> ni después de </respuesta_json>."""

# Ejemplos n-shot solo de texto: enseñan el FORMATO y el nivel de detalle del
# razonamiento esperado. No incluyen imagen real porque no disponemos de un
# dataset de fotos de muestra — con fotos reales el efecto sería más fuerte.
FEW_SHOT_EXAMPLES = [
    {
        "user": (
            "Identifica el cromo de esta foto. (Ejemplo: cromo de Messi con logo del "
            "Mundial 2026 en la esquina, escudo de Argentina, acabado brillante, número "
            "'MX-10' impreso abajo)."
        ),
        "assistant": """<razonamiento>
1. El nombre "Messi" y el escudo de Argentina identifican al jugador y selección.
2. El logo del Mundial 2026 en la esquina confirma que es de la colección oficial de ese \
torneo, no de una liga doméstica.
3. La edición impresa junto al logo del Mundial sitúa el año en 2026, coincidiendo con el \
torneo.
4. El acabado brillante (holo) indica que es una variante especial, no la versión base mate \
del mismo cromo.
5. El número "MX-10" es legible con claridad y sigue el patrón de numeración de cromos de \
Mundial de Panini. Confianza alta: todos los elementos (jugador, competición, año, número) \
son legibles y consistentes entre sí.
</razonamiento>
<respuesta_json>
{
  "nombre": "Lionel Messi",
  "anio": "2026",
  "editorial": "Panini",
  "variante": "Brillante/Holo",
  "numero": "MX-10",
  "confianza": "alta",
  "error": null
}
</respuesta_json>""",
    },
    {
        "user": (
            "Identifica el cromo de esta foto. (Ejemplo: foto borrosa y oscura de un "
            "cromo sobre una mesa, no se distingue bien el texto ni el escudo)."
        ),
        "assistant": """<razonamiento>
1. Se aprecia la silueta de un jugador y una forma rectangular de cromo, pero la imagen \
está demasiado oscura/borrosa para leer el nombre o distinguir el escudo del equipo.
2. No hay logo de competición legible, así que no puedo determinar si es Liga, Mundial, \
Champions, etc.
3. No se distingue ninguna edición o año impreso.
4. No se aprecia con claridad si tiene acabado brillante u otra variante especial.
5. El número de colección, si existe, no es legible. Confianza nula: no hay suficiente \
información visual fiable para identificar el cromo. Es mejor admitir la incertidumbre que \
inventar un resultado.
</razonamiento>
<respuesta_json>
{
  "nombre": null,
  "anio": null,
  "editorial": null,
  "variante": null,
  "numero": null,
  "confianza": "nula",
  "error": "La foto está demasiado borrosa/oscura para identificar el cromo. Pide al usuario una foto con mejor luz y enfoque."
}
</respuesta_json>""",
    },
]

RAZONAMIENTO_RE = re.compile(r"<razonamiento>(.*?)</razonamiento>", re.DOTALL)
RESPUESTA_RE = re.compile(r"<respuesta_json>(.*?)</respuesta_json>", re.DOTALL)


_EXT_OVERRIDES = {".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}


def _image_block(image_path: str) -> dict:
    media_type, _ = mimetypes.guess_type(image_path)
    if media_type is None:
        for suffix, guessed_type in _EXT_OVERRIDES.items():
            if image_path.lower().endswith(suffix):
                media_type = guessed_type
                break
    media_type = media_type or "image/jpeg"
    with open(image_path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode("utf-8")
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": media_type, "data": data},
    }


def _build_messages(image_path: str, user_text: str) -> list[dict]:
    messages = []
    for i, example in enumerate(FEW_SHOT_EXAMPLES):
        messages.append({"role": "user", "content": example["user"]})
        is_last_example = i == len(FEW_SHOT_EXAMPLES) - 1
        if is_last_example:
            # Marca el final del prefijo estático (system + ejemplos n-shot).
            # Anthropic cachea todo el contenido hasta este bloque inclusive,
            # así que las siguientes llamadas con la misma foto distinta solo
            # pagan tokens "frescos" por el texto/imagen final del usuario.
            assistant_content = [
                {
                    "type": "text",
                    "text": example["assistant"],
                    "cache_control": {"type": "ephemeral"},
                }
            ]
        else:
            assistant_content = example["assistant"]
        messages.append({"role": "assistant", "content": assistant_content})
    messages.append(
        {
            "role": "user",
            "content": [_image_block(image_path), {"type": "text", "text": user_text}],
        }
    )
    return messages


def _empty_result(confianza: str, error: str) -> dict:
    return {
        "nombre": None,
        "anio": None,
        "editorial": None,
        "variante": None,
        "numero": None,
        "confianza": confianza,
        "error": error,
    }


def _parse_response(raw_text: str) -> dict:
    respuesta_match = RESPUESTA_RE.search(raw_text)
    if not respuesta_match:
        return _empty_result(
            "nula", f"El modelo no devolvió el tag <respuesta_json>: {raw_text[:200]}"
        )

    json_text = respuesta_match.group(1).strip()
    try:
        return json.loads(json_text)
    except json.JSONDecodeError:
        return _empty_result(
            "nula", f"El JSON dentro de <respuesta_json> no es válido: {json_text[:200]}"
        )


def identify_card(image_path: str, tags: dict | None = None, notes: str = "") -> dict:
    tags = tags or {}
    user_text = "Identifica el cromo de fútbol de esta foto."
    if tags:
        user_text += f"\n\nTags proporcionados por el usuario: {json.dumps(tags, ensure_ascii=False)}"
    if notes:
        user_text += f"\n\nNotas adicionales del usuario: {notes}"

    client = get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=1536,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=_build_messages(image_path, user_text),
    )

    raw_text = response.content[0].text
    result = _parse_response(raw_text)
    result["_cache_metrics"] = {
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "cache_creation_input_tokens": getattr(response.usage, "cache_creation_input_tokens", 0),
        "cache_read_input_tokens": getattr(response.usage, "cache_read_input_tokens", 0),
    }
    return result
