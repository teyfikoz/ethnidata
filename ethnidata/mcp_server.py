"""FastMCP server for EthniData — exposes name origin intelligence to LLM agents."""
from __future__ import annotations

from typing import Optional

from mcp.server.fastmcp import FastMCP

from . import __version__
from .predictor import EthniData
from .schemas import PredictionSchema, FullPredictionSchema, BatchPredictionSchema

mcp = FastMCP(
    "EthniData",
    instructions=(
        f"EthniData v{__version__} — name ethnicity and origin intelligence. "
        "Tools: predict nationality/region/language from names, batch analysis, "
        "gender detection, morphological analysis."
    ),
)

_ethni = EthniData()


@mcp.tool()
def predict_origin(name: str) -> dict:
    """
    Predict the national/ethnic origin of a name.

    Args:
        name: First name, last name, or full name

    Returns:
        PredictionSchema with country, region, language, confidence, and top candidates
    """
    try:
        result = _ethni.predict_nationality(name)
        return PredictionSchema.from_result(result).model_dump()
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def predict_all(name: str) -> dict:
    """
    Full prediction: nationality, gender, region, language, religion, ethnicity.

    Args:
        name: First name, last name, or full name

    Returns:
        FullPredictionSchema with all prediction dimensions
    """
    try:
        result = _ethni.predict_all(name)
        return FullPredictionSchema.from_result(result).model_dump()
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def predict_gender(name: str) -> dict:
    """
    Predict the gender implied by a name.

    Args:
        name: First name or full name

    Returns:
        Dict with gender ('male'/'female'/'unknown'), confidence, and regional variation
    """
    try:
        result = _ethni.predict_gender(name)
        return result if isinstance(result, dict) else {"gender": str(result)}
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def batch_predict(names: list[str]) -> dict:
    """
    Predict origins for a batch of names (up to 50).

    Args:
        names: List of names to analyze

    Returns:
        BatchPredictionSchema with results for each name
    """
    try:
        names = names[:50]
        results = [FullPredictionSchema.from_result(_ethni.predict_all(n)) for n in names]
        return BatchPredictionSchema(
            names=names,
            results=results,
            total=len(results),
            summary=f"Analyzed {len(results)} names",
        ).model_dump()
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def predict_language(name: str) -> dict:
    """
    Predict the primary language associated with a name's origin.

    Args:
        name: Name to analyze

    Returns:
        Dict with language, region, and confidence
    """
    try:
        result = _ethni.predict_language(name)
        return result if isinstance(result, dict) else {"language": str(result)}
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def get_database_stats() -> dict:
    """
    Get statistics about the EthniData name database.

    Returns:
        Dict with total names, country coverage, and data quality metrics
    """
    try:
        return _ethni.get_stats()
    except Exception as exc:
        return {"error": str(exc)}


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
