# Fase 0 — Spike de viabilidad: Computer Use + eBay

Estado: **cerrado — no-go para Computer Use, pivote a web scraping**

Resultado final: la URL directa de eBay con `LH_Sold=1&LH_Complete=1` carga sin captcha,
pero el agente de Computer Use se trababa en loops de re-verificación sin dar respuesta
final. Para una página con estructura predecible y sin interacción compleja, un scraper
simple es más rápido, barato y fiable. Se descarta Computer Use del proyecto (roadmap
actualizado: cobertura de curso pasa de 7/7 a 6/7). El contenedor Docker fue detenido y
eliminado; ya no es parte del proyecto.

## Checklist
- [x] Docker Desktop instalado (vía winget)
- [x] Docker Desktop arrancado y funcionando (`docker --version`, `docker run hello-world`) — requirió `wsl --update`
- [ ] Contenedor del quickstart levantado con `ANTHROPIC_API_KEY`
- [ ] Probar navegación manual del agente a eBay → "Sold Listings" con una búsqueda fija
- [ ] Verificar si hay captchas/anti-bot bloqueantes
- [ ] Confirmar extracción fiable de precios desde screenshots
- [ ] Go/no-go

## Cómo levantar el contenedor

```bash
export ANTHROPIC_API_KEY=tu_api_key
docker run \
    -e ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY \
    -v $HOME/.anthropic:/home/computeruse/.anthropic \
    -p 5900:5900 \
    -p 8501:8501 \
    -p 6080:6080 \
    -p 8080:8080 \
    -it ghcr.io/anthropics/anthropic-quickstarts:computer-use-demo-latest
```

Acceso a la demo: http://localhost:8080 (combined interface) o http://localhost:8501 (Streamlit).

## Hallazgos

### Intento 1 — URL directa con LH_Sold=1&LH_Complete=1
- Prompt usado: navegar directo a `https://www.ebay.com/sch/i.html?_nkw=messi+2026+mundial+panini&LH_Sold=1&LH_Complete=1` en vez de clickear el filtro "Sold Items" manualmente (eBay lo esconde/requiere login en la UI normal).
- ✅ La página cargó correctamente, sin captcha ni bloqueo de Cloudflare.
- ✅ Se vieron resultados con fechas de venta y precios reales (ej. "Sold Jun 25, 2026", "$23.85").
- ❌ El agente se quedó congelado a mitad de tarea: hizo scroll arriba/abajo repetidamente para re-verificar cada precio/fecha y nunca llegó a dar una respuesta final con el resumen de los 10 resultados. No hubo mensaje de error, simplemente dejó de actuar.

**Conclusión parcial:** el approach de URL directa con parámetros de eBay **funciona y evita el problema de captcha/UI escondida**. El riesgo real no es eBay bloqueando al agente, sino el **loop agéntico colgándose** por exceso de verificación redundante (scrollear de más sin avanzar). Esto hay que resolverlo en el prompt/diseño del agente (Fase 4): instrucciones explícitas de "reporta cada dato la primera vez que lo veas, no relo verifiques", y/o un límite de pasos o timeout con retry.

### Siguiente intento
- [ ] Repetir con prompt más directivo: pedir explícitamente que no repita verificaciones y que dé un resumen apenas tenga los 10 precios.
- [ ] Si se vuelve a colgar, considerar límite de turnos/timeout como parte del manejo de errores del loop agéntico.
