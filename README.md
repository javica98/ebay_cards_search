# eBay Collectible Card Price Analyzer

Proyecto capstone del curso "Building Toward Computer Use with Anthropic". Ver roadmap completo en `notes/` y en el documento de planificación original.

## Estructura

- `src/card_identifier/` — identificación de cartas desde foto (Fases 1-3: multimodal, prompting, caching).
- `src/ebay_scraper/` — scraping de eBay Sold Listings, expuesto como tool de Claude (Fase 4).
- `src/report.py` — orquesta identificación + tool use para generar el informe final de valoración.
- `src/app.py` — interfaz Gradio (Fase 5).
- `src/config.py` — configuración compartida (modelo de Claude usado en todo el proyecto).
- `notes/` — notas de spikes y decisiones técnicas.
- `tests/` — tests unitarios (parseo de respuestas del modelo, parseo/filtrado del scraper).

## Estado

Proyecto completo (Fases 0-5). Fase 0 cerrada tras el spike de Computer Use (ver
`notes/fase0_spike.md`): se descartó en favor de web scraping. Cobertura de puntos del
curso: 6/7.

- Fase 1: identificación de carta vía API + scraper de eBay funcional.
- Fase 2: prompting avanzado para identificación de cromos de fútbol.
- Fase 3: prompt caching para system prompt + ejemplos n-shot.
- Fase 4: tool use conectando identificación de carta con scraper de eBay.
- Fase 5: interfaz Gradio con subida de foto, tags opcionales y resultados formateados.

## Setup

1. Copiar `.env.example` a `.env` y rellenar `ANTHROPIC_API_KEY`.
2. Instalar dependencias: `pip install -r requirements.txt` (para desarrollo, usar
   `pip install -r requirements-dev.txt`, que incluye además `pytest`).
3. Arrancar la app: `python src/app.py`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```
