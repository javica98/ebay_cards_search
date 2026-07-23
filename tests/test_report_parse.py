import json

from report import RESPUESTA_RE


def test_respuesta_re_extracts_and_parses_json():
    raw = """texto de razonamiento previo
<respuesta_json>
{"carta_identificada": {}, "precios_ebay": null, "valoracion_estimada": null, "confianza": "nula", "error": "x"}
</respuesta_json>
texto posterior"""
    match = RESPUESTA_RE.search(raw)
    assert match is not None
    data = json.loads(match.group(1).strip())
    assert data["confianza"] == "nula"
    assert data["error"] == "x"


def test_respuesta_re_no_match_when_tag_absent():
    assert RESPUESTA_RE.search("respuesta sin el tag esperado") is None
