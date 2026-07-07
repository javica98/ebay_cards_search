import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gradio as gr

from report import analyze_card

CONFIANZA_EMOJI = {"alta": "🟢", "media": "🟡", "baja": "🟠", "nula": "🔴"}


def _fmt_precio(valor: float | None) -> str:
    return f"${valor:.2f}" if valor is not None else "—"


def run_analysis(image, jugador: str, editorial: str, anio: str, notas: str):
    if image is None:
        return "⚠️ Sube una foto del cromo para continuar.", "", "", ""

    # Gradio entrega la imagen como path temporal
    tags = {}
    if jugador.strip():
        tags["jugador"] = jugador.strip()
    if editorial.strip():
        tags["editorial"] = editorial.strip()
    if anio.strip():
        tags["anio"] = anio.strip()

    result = analyze_card(str(image), tags=tags or None, notes=notas.strip())

    carta = result.get("carta_identificada") or {}
    precios = result.get("precios_ebay") or {}
    error = result.get("error")
    confianza = result.get("confianza", "nula")
    emoji = CONFIANZA_EMOJI.get(confianza, "❓")

    # --- Bloque: carta identificada ---
    if carta.get("nombre"):
        partes = [f"**{carta['nombre']}**"]
        if carta.get("anio"):
            partes.append(carta["anio"])
        if carta.get("editorial"):
            partes.append(carta["editorial"])
        if carta.get("variante"):
            partes.append(f"*{carta['variante']}*")
        if carta.get("numero"):
            partes.append(f"#{carta['numero']}")
        carta_txt = " · ".join(partes)
    else:
        carta_txt = "No identificado"

    identificacion_md = f"## {emoji} {carta_txt}\n**Confianza:** {confianza}"
    if error:
        identificacion_md += f"\n\n⚠️ {error}"

    # --- Bloque: precios ---
    if precios and precios.get("ventas_analizadas", 0) > 0:
        precios_md = (
            f"| | Precio |\n|---|---|\n"
            f"| 📉 Mínimo | {_fmt_precio(precios.get('minimo'))} |\n"
            f"| 📈 Máximo | {_fmt_precio(precios.get('maximo'))} |\n"
            f"| ⚖️ Mediana | {_fmt_precio(precios.get('mediana'))} |\n\n"
            f"*Basado en {precios['ventas_analizadas']} ventas completadas en eBay*"
        )
        if precios.get("listings_descartados"):
            precios_md += f" · {precios['listings_descartados']} descartados (ruido)"
    elif error and not carta.get("nombre"):
        precios_md = ""
    else:
        precios_md = "Sin datos de ventas suficientes en eBay para esta búsqueda."

    # --- Bloque: valoración ---
    valoracion = result.get("valoracion_estimada")
    valoracion_md = f"### 💰 {valoracion}" if valoracion else "Sin valoración estimada."

    return identificacion_md, precios_md, valoracion_md


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

with gr.Blocks(title="Tasador de Cromos · eBay", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        """
# 🃏 Tasador de Cromos de Fútbol
Sube la foto de un cromo (Panini, Topps, Adrenalyn XL…) y obtén precios reales
de ventas completadas en eBay, vía visión de Claude + scraping.
"""
    )

    with gr.Row():
        with gr.Column(scale=1):
            image_input = gr.Image(
                label="Foto del cromo",
                type="filepath",
                height=320,
            )
            gr.Markdown("**Datos opcionales** *(mejoran la identificación)*")
            jugador_input = gr.Textbox(label="Jugador", placeholder="ej. Messi")
            editorial_input = gr.Textbox(label="Editorial", placeholder="ej. Panini")
            anio_input = gr.Textbox(label="Año / Edición", placeholder="ej. 2026")
            notas_input = gr.Textbox(
                label="Notas adicionales",
                placeholder="ej. Tiene acabado brillante, número MX-10",
                lines=2,
            )
            btn = gr.Button("🔍 Analizar", variant="primary", size="lg")

        with gr.Column(scale=1):
            out_identificacion = gr.Markdown(label="Identificación")
            out_precios = gr.Markdown(label="Precios eBay")
            out_valoracion = gr.Markdown(label="Valoración estimada")

    btn_clear = gr.Button("🗑️ Limpiar", variant="secondary", size="lg")

    btn.click(
        fn=run_analysis,
        inputs=[image_input, jugador_input, editorial_input, anio_input, notas_input],
        outputs=[out_identificacion, out_precios, out_valoracion],
    )

    btn_clear.click(
        fn=lambda: (None, "", "", "", "", "", "", ""),
        inputs=[],
        outputs=[image_input, jugador_input, editorial_input, anio_input, notas_input,
                 out_identificacion, out_precios, out_valoracion],
    )

    gr.Examples(
        examples=[["samples/Messi_2026.webp", "Messi", "Panini", "2026", ""]],
        inputs=[image_input, jugador_input, editorial_input, anio_input, notas_input],
        label="Ejemplo",
    )

if __name__ == "__main__":
    demo.launch()
