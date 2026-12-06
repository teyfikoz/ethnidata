"""Tests for ethnidata schemas and MCP server tools."""
import pytest


class TestEthniDataSchemas:
    def test_country_prob_schema(self):
        from ethnidata.schemas import CountryProbSchema
        s = CountryProbSchema(country="TUR", country_name="Turkey", region="Europe", language="Turkish", probability=0.85, frequency=42)
        d = s.model_dump()
        assert d["country"] == "TUR"
        assert d["probability"] == 0.85

    def test_prediction_schema_from_result(self):
        from ethnidata.schemas import PredictionSchema
        raw = {
            "name": "Mehmet",
            "country": "TUR",
            "country_name": "Turkey",
            "confidence": 0.82,
            "region": "Europe",
            "language": "Turkish",
            "top_countries": [
                {"country": "TUR", "country_name": "Turkey", "region": "Europe", "language": "Turkish", "probability": 0.82, "frequency": 100},
                {"country": "AZE", "country_name": "Azerbaijan", "region": "Asia", "language": "Azerbaijani", "probability": 0.1, "frequency": 20},
            ],
        }
        s = PredictionSchema.from_result(raw)
        d = s.model_dump()
        assert d["name"] == "Mehmet"
        assert d["confidence"] == 0.82
        assert len(d["top_countries"]) == 2

    def test_full_prediction_schema(self):
        from ethnidata.schemas import FullPredictionSchema
        raw = {
            "name": "Marie Dupont",
            "nationality": {"name": "Marie Dupont", "country": "FRA", "country_name": "France", "confidence": 0.75, "region": "Europe", "language": "French", "top_countries": []},
            "gender": {"gender": "female"},
            "region": {"region": "Europe"},
            "language": {"language": "French"},
            "religion": {"religion": "Christianity"},
        }
        s = FullPredictionSchema.from_result(raw)
        d = s.model_dump()
        assert d["name"] == "Marie Dupont"
        assert d["nationality"]["confidence"] == 0.75

    def test_batch_prediction_schema(self):
        from ethnidata.schemas import BatchPredictionSchema, FullPredictionSchema
        raw = {"name": "Ali", "nationality": {"name": "Ali", "country": "TUR", "country_name": "Turkey", "confidence": 0.9, "region": "Europe", "language": "Turkish", "top_countries": []}, "gender": None, "region": None, "language": None, "religion": None}
        fp = FullPredictionSchema.from_result(raw)
        b = BatchPredictionSchema(names=["Ali"], results=[fp], total=1, summary="1 name")
        d = b.model_dump()
        assert d["total"] == 1


class TestEthniDataMCPTools:
    def test_tools_registered(self):
        from ethnidata.mcp_server import mcp
        names = [t.name for t in mcp._tool_manager.list_tools()]
        assert "predict_origin" in names
        assert "predict_all" in names
        assert "predict_gender" in names
        assert "batch_predict" in names
        assert "predict_language" in names
        assert "get_database_stats" in names

    def test_predict_origin_returns_dict(self):
        from ethnidata.mcp_server import predict_origin
        r = predict_origin("Mohammed")
        assert isinstance(r, dict)
        assert "confidence" in r or "error" in r

    def test_predict_all_returns_dict(self):
        from ethnidata.mcp_server import predict_all
        r = predict_all("Marie Dupont")
        assert isinstance(r, dict)
        assert "name" in r or "error" in r

    def test_predict_gender_returns_dict(self):
        from ethnidata.mcp_server import predict_gender
        r = predict_gender("Sofia")
        assert isinstance(r, dict)

    def test_batch_predict_handles_list(self):
        from ethnidata.mcp_server import batch_predict
        r = batch_predict(["Ali", "Pierre", "Emma"])
        assert isinstance(r, dict)
        assert "total" in r or "error" in r

    def test_get_database_stats_returns_dict(self):
        from ethnidata.mcp_server import get_database_stats
        r = get_database_stats()
        assert isinstance(r, dict)
