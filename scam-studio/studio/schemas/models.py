from typing import Literal
from pydantic import BaseModel, Field, field_validator

Language = Literal["en", "hi", "ta", "bn", "mr"]
Audience = Literal["elderly", "student", "shopkeeper"]


class ScamAnalysis(BaseModel):
    scam_type: str = Field(min_length=3, max_length=100)
    summary: str = Field(min_length=10, max_length=500)
    hook: str = Field(min_length=5, max_length=120)
    warning_signs: list[str] = Field(min_length=2, max_length=4)
    target_audience: list[str] = Field(min_length=1, max_length=4)
    safe_action: str = Field(min_length=10, max_length=300)
    confidence: float = Field(ge=0, le=1)
    evidence_phrases: list[str] = Field(default_factory=list, max_length=8)

    @field_validator("warning_signs")
    @classmethod
    def warning_signs_are_short(cls, values):
        if any(len(v.split()) > 22 for v in values):
            raise ValueError("Each warning sign must be concise (22 words max)")
        return values


class AdaptedContent(BaseModel):
    language: Language = "en"
    audience: Audience = "student"
    reel_title: str = Field(min_length=3, max_length=80)
    reel_hook: str = Field(min_length=5, max_length=120)
    voiceover: str = Field(min_length=20, max_length=900)
    captions: list[str] = Field(min_length=2, max_length=8)
    carousel_slides: list[str] = Field(min_length=5, max_length=8)
    poster_title: str = Field(min_length=3, max_length=80)
    poster_points: list[str] = Field(min_length=2, max_length=4)
    one_action: str = Field(min_length=8, max_length=200)
    alt_text: str = Field(min_length=10, max_length=300)

    @field_validator("carousel_slides")
    @classmethod
    def slide_word_limit(cls, values):
        if any(len(v.split()) > 12 for v in values):
            raise ValueError("Each carousel slide must contain at most 12 words")
        return values
