# eBay Collectible Card Price Analyzer

Proyecto capstone del curso "Building Toward Computer Use with Anthropic". Ver roadmap completo en `notes/` y en el documento de planificación original.

## Estructura

- `computer-use-demo/` — quickstart oficial de Anthropic (Docker + agent loop de Computer Use), base de la Fase 0 y Fase 4.
- `src/card_identifier/` — identificación de cartas desde foto (Fases 1-3: multimodal, prompting, caching).
- `src/ebay_agent/` — lógica del agente que navega eBay con Computer Use (Fase 4).
- `notes/` — notas de spikes y decisiones técnicas.

## Estado

Fase 0 en progreso: validando viabilidad de Computer Use contra eBay. Computer Use es un requisito obligatorio del proyecto (ver roadmap).

## Setup

1. Copiar `.env.example` a `.env` y rellenar `ANTHROPIC_API_KEY`.
2. Docker Desktop instalado y corriendo.
3. Ver `notes/fase0_spike.md` para el comando de arranque del contenedor.
