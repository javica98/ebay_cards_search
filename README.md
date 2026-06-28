# eBay Collectible Card Price Analyzer

Proyecto capstone del curso "Building Toward Computer Use with Anthropic". Ver roadmap completo en `notes/` y en el documento de planificación original.

## Estructura

- `src/card_identifier/` — identificación de cartas desde foto (Fases 1-3: multimodal, prompting, caching).
- `src/ebay_scraper/` — scraping de eBay Sold Listings, expuesto como tool de Claude (Fase 4).
- `notes/` — notas de spikes y decisiones técnicas.

## Estado

Fase 0 cerrada: se descartó Computer Use tras el spike (ver `notes/fase0_spike.md`) en favor de web scraping. Cobertura de puntos del curso: 6/7.

## Setup

1. Copiar `.env.example` a `.env` y rellenar `ANTHROPIC_API_KEY`.
