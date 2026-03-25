"""
Taxonomy normalization layer.
Maps raw Wikidata properties and values to internal attributes.
"""

from typing import Dict, Any, Optional
from enum import Enum


class AttributeKey(str, Enum):
    """Normalized attribute keys."""
    IS_REAL = "is_real"
    IS_FICTIONAL = "is_fictional"
    IS_ACTOR = "is_actor"
    IS_MUSICIAN = "is_musician"
    IS_POLITICIAN = "is_politician"
    IS_ATHLETE = "is_athlete"
    IS_ANIME_CHARACTER = "is_anime_character"
    IS_GAME_CHARACTER = "is_game_character"
    IS_BOOK_CHARACTER = "is_book_character"
    GENDER = "gender"
    OCCUPATION = "occupation"
    NATIONALITY = "nationality"
    SPORT = "sport"
    TEAM = "team"
    UNIVERSE = "universe"
    MEDIUM = "medium"
    BIRTH_YEAR = "birth_year"
    DEATH_YEAR = "death_year"


class WikidataTaxonomyMapper:
    """Maps Wikidata properties to internal taxonomy."""

    # Wikidata property IDs
    INSTANCE_OF = "P31"
    OCCUPATION = "P106"
    GENDER = "P21"
    COUNTRY = "P27"
    SPORTS = "P641"
    TEAM = "P54"
    BIRTH_YEAR = "P569"
    DEATH_YEAR = "P570"
    FICTIONAL_CHARACTER = "Q3624078"
    HUMAN = "Q5"
    MALE = "Q6581097"
    FEMALE = "Q6581072"

    @staticmethod
    def normalize_fact(fact: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Convert raw Wikidata fact to normalized internal attribute.
        Returns: {"attribute_key": str, "value": Any, "confidence": float}
        """
        property_id = fact.get("property")
        value = fact.get("value")

        if property_id == WikidataTaxonomyMapper.INSTANCE_OF:
            return WikidataTaxonomyMapper._normalize_instance_of(value)
        elif property_id == WikidataTaxonomyMapper.OCCUPATION:
            return WikidataTaxonomyMapper._normalize_occupation(value)
        elif property_id == WikidataTaxonomyMapper.GENDER:
            return WikidataTaxonomyMapper._normalize_gender(value)
        elif property_id == WikidataTaxonomyMapper.COUNTRY:
            return {
                "attribute_key": AttributeKey.NATIONALITY,
                "value": value.get("id") if isinstance(value, dict) else value,
                "confidence": 0.95,
            }
        elif property_id == WikidataTaxonomyMapper.SPORTS:
            return {
                "attribute_key": AttributeKey.SPORT,
                "value": value.get("id") if isinstance(value, dict) else value,
                "confidence": 0.9,
            }
        elif property_id == WikidataTaxonomyMapper.TEAM:
            return {
                "attribute_key": AttributeKey.TEAM,
                "value": value.get("id") if isinstance(value, dict) else value,
                "confidence": 0.9,
            }
        elif property_id == WikidataTaxonomyMapper.BIRTH_YEAR:
            year = WikidataTaxonomyMapper._extract_year(value)
            if year:
                return {
                    "attribute_key": AttributeKey.BIRTH_YEAR,
                    "value": year,
                    "confidence": 0.95,
                }
        elif property_id == WikidataTaxonomyMapper.DEATH_YEAR:
            year = WikidataTaxonomyMapper._extract_year(value)
            if year:
                return {
                    "attribute_key": AttributeKey.DEATH_YEAR,
                    "value": year,
                    "confidence": 0.95,
                }

        return None

    @staticmethod
    def _normalize_instance_of(value: Any) -> Optional[Dict[str, Any]]:
        """Determine if real or fictional from instance_of."""
        if not value:
            return None

        entity_id = value.get("id") if isinstance(value, dict) else value
        if entity_id == WikidataTaxonomyMapper.FICTIONAL_CHARACTER:
            return {
                "attribute_key": AttributeKey.IS_FICTIONAL,
                "value": True,
                "confidence": 1.0,
            }
        elif entity_id == WikidataTaxonomyMapper.HUMAN:
            return {
                "attribute_key": AttributeKey.IS_REAL,
                "value": True,
                "confidence": 0.95,
            }

        return None

    @staticmethod
    def _normalize_occupation(value: Any) -> Optional[Dict[str, Any]]:
        """Maps occupation to specific attributes."""
        if not value:
            return None

        entity_id = value.get("id") if isinstance(value, dict) else value
        occupations_map = {
            "Q24389144": (AttributeKey.IS_ACTOR, True),  # actor
            "Q36180": (AttributeKey.IS_MUSICIAN, True),  # musician
            "Q11765812": (AttributeKey.IS_POLITICIAN, True),  # politician
            "Q2066131": (AttributeKey.IS_ATHLETE, True),  # athlete
        }

        if entity_id in occupations_map:
            attr, val = occupations_map[entity_id]
            return {"attribute_key": attr, "value": val, "confidence": 0.9}

        return {
            "attribute_key": AttributeKey.OCCUPATION,
            "value": entity_id,
            "confidence": 0.8,
        }

    @staticmethod
    def _normalize_gender(value: Any) -> Optional[Dict[str, Any]]:
        """Normalize gender."""
        if not value:
            return None

        entity_id = value.get("id") if isinstance(value, dict) else value
        if entity_id == WikidataTaxonomyMapper.MALE:
            return {
                "attribute_key": AttributeKey.GENDER,
                "value": "male",
                "confidence": 1.0,
            }
        elif entity_id == WikidataTaxonomyMapper.FEMALE:
            return {
                "attribute_key": AttributeKey.GENDER,
                "value": "female",
                "confidence": 1.0,
            }

        return None

    @staticmethod
    def _extract_year(value: Any) -> Optional[int]:
        """Extract year from datetime string."""
        if not value:
            return None
        if isinstance(value, str):
            try:
                return int(value.split("-")[0])
            except:
                return None
        return None
