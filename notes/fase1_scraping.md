# Fase 1 — Scraping de eBay: hallazgos

## Intentos y resultados

1. **`requests` simple** → 403 Forbidden. eBay bloquea peticiones sin huella de navegador real.
2. **Playwright headless** → bloqueado ("Error Page | eBay"). Detecta automatización vía CDP.
3. **Playwright visible (no headless)** → igual bloqueado. No es el modo headless, es la huella de automatización del propio Playwright.
4. **Playwright + playwright-stealth** (headless y visible) → igual bloqueado. El parcheo de `navigator.webdriver` no es suficiente.
5. **`curl_cffi` con impersonación TLS de Chrome, petición directa** → 403. La huella TLS (JA3) no es el único factor.
6. **`curl_cffi` con sesión "calentada"** (visitar `ebay.com/` primero para obtener cookies, esperar ~2s, luego pedir la URL de búsqueda con `Referer`) → ✅ **200, datos reales**.

## Conclusión

La clave no era el fingerprint TLS ni la detección de automatización per se, sino que eBay exige cookies de sesión válidas obtenidas de una visita previa a la home antes de aceptar peticiones de búsqueda directas. `curl_cffi` (impersonando Chrome) + visita previa a home + delay + Referer es la combinación que funciona.

## Estructura HTML actual de eBay (puede cambiar)

- Cada listing: `li.s-card`
- Precio: `.s-card__price` dentro del listing
- Título: `.s-card__title` (filtrar los que dicen literalmente "Shop on eBay", son anuncios, no resultados reales)

## Problema de certificados SSL local

Esta máquina tiene un interceptor TLS (antivirus o similar) cuyo certificado raíz está en
el almacén de Windows pero no en el bundle de Mozilla que usa `certifi`/`curl_cffi` por
defecto. Solución: `scripts/build_ca_bundle.py` genera `combined_ca_bundle.pem`
(certifi + almacén de Windows) — ejecutarlo una vez por máquina. El archivo generado
está en `.gitignore` porque es específico de cada entorno.
