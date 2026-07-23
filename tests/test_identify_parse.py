from card_identifier.identify import _parse_response


def test_parse_response_valid_json():
    raw = """<razonamiento>...</razonamiento>
<respuesta_json>
{"nombre": "Lionel Messi", "anio": "2026", "editorial": "Panini", "variante": null, "numero": "MX-10", "confianza": "alta", "error": null}
</respuesta_json>"""
    result = _parse_response(raw)
    assert result["nombre"] == "Lionel Messi"
    assert result["confianza"] == "alta"
    assert result["error"] is None


def test_parse_response_missing_tag():
    result = _parse_response("el modelo no devolvió el tag esperado")
    assert result["confianza"] == "nula"
    assert "no devolvió" in result["error"]


def test_parse_response_invalid_json():
    raw = "<respuesta_json>{esto no es json valido}</respuesta_json>"
    result = _parse_response(raw)
    assert result["confianza"] == "nula"
    assert "no es válido" in result["error"]
