import base64
import json
import mimetypes

from .client import get_client

MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """Eres un experto en cartas y estampitas coleccionables (Pokémon, \
Magic, fútbol/Panini, béisbol, etc). Tu tarea es identificar una carta a partir de una \
foto y devolver SOLO un JSON con esta forma exacta, sin texto adicional:

{
  "nombre": str,
  "anio": str o null,
  "editorial": str o null,
  "variante": str o null,
  "numero": str o null,
  "confianza": "alta" | "media" | "baja",
  "error": str o null
}

Si la imagen no muestra una carta o estampita coleccionable identificable, devuelve \
todos los campos en null salvo "confianza": "nula" y "error" con una descripción breve \
del problema."""


def _image_block(image_path: str) -> dict:
    media_type, _ = mimetypes.guess_type(image_path)
    media_type = media_type or "image/jpeg"
    with open(image_path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode("utf-8")
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": media_type, "data": data},
    }


def identify_card(image_path: str, tags: dict | None = None, notes: str = "") -> dict:
    tags = tags or {}
    user_text = "Identifica la carta de esta foto."
    if tags:
        user_text += f"\n\nTags proporcionados por el usuario: {json.dumps(tags, ensure_ascii=False)}"
    if notes:
        user_text += f"\n\nNotas adicionales del usuario: {notes}"

    client = get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": [_image_block(image_path), {"type": "text", "text": user_text}],
            }
        ],
    )

    raw_text = response.content[0].text
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        return {
            "nombre": None,
            "anio": None,
            "editorial": None,
            "variante": None,
            "numero": None,
            "confianza": "nula",
            "error": f"Respuesta del modelo no es JSON válido: {raw_text[:200]}",
        }
