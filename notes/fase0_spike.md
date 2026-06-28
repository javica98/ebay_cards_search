# Fase 0 — Spike de viabilidad: Computer Use + eBay

Estado: en progreso

## Checklist
- [x] Docker Desktop instalado (vía winget)
- [ ] Docker Desktop arrancado y funcionando (`docker --version`, `docker run hello-world`)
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
(pendiente tras reiniciar y levantar Docker)
