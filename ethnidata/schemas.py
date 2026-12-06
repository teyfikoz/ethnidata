"""Pydantic v2 schemas for EthniData — MCP + FastAPI integration."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class CountryProbSchema(BaseModel):
    country: Optional[str]
    country_name: Optional[str]
    region: Optional[str]
    language: Optional[str]
    probability: float
    frequency: int


class PredictionSchema(BaseModel):
    name: str
    top_country: Optional[str]
    country_name: Optional[str]
    region: Optional[str]
    language: Optional[str]
    confidence: float
    top_countries: list[CountryProbSchema]
    summary: str

    @classmethod
    def from_result(cls, r: dict, label: str = "nationality") -> "PredictionSchema":
        tops = [
            CountryProbSchema(
                country=t.get("country"),
                country_name=t.get("country_name"),
                region=t.get("region"),
                language=t.get("language"),
                probability=float(t.get("probability", 0.0)),
                frequency=int(t.get("frequency", 0)),
            )
            for t in r.get("top_countries", [])[:5]
        ]
        return cls(
            name=r.get("name", ""),
            top_country=r.get("country"),
            country_name=r.get("country_name"),
            region=r.get("region"),
            language=r.get("language"),
            confidence=float(r.get("confidence", 0.0)),
            top_countries=tops,
            summary=f"{r.get('name', '')}: {r.get('country_name') or r.get('region', 'unknown')} (confidence={r.get('confidence', 0.0):.2f})",
        )


class FullPredictionSchema(BaseModel):
    name: str
    nationality: Optional[PredictionSchema]
    gender: Optional[dict]
    region: Optional[dict]
    language: Optional[dict]
    religion: Optional[dict]
    summary: str

    @classmethod
    def from_result(cls, r: dict) -> "FullPredictionSchema":
        nat = r.get("nationality")
        return cls(
            name=r.get("name", ""),
            nationality=PredictionSchema.from_result(nat) if isinstance(nat, dict) else None,
            gender=r.get("gender") if isinstance(r.get("gender"), dict) else None,
            region=r.get("region") if isinstance(r.get("region"), dict) else None,
            language=r.get("language") if isinstance(r.get("language"), dict) else None,
            religion=r.get("religion") if isinstance(r.get("religion"), dict) else None,
            summary=f"Full analysis for '{r.get('name', '')}': {nat.get('country_name') or nat.get('region', 'unknown') if isinstance(nat, dict) else 'unknown'} origin",
        )


class BatchPredictionSchema(BaseModel):
    names: list[str]
    results: list[FullPredictionSchema]
    total: int
    summary: str


__all__ = [
    "CountryProbSchema",
    "PredictionSchema",
    "FullPredictionSchema",
    "BatchPredictionSchema",
]
