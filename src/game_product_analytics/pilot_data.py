from __future__ import annotations

import os
from datetime import date, datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated, Literal
from urllib.parse import urlencode

import httpx
from pydantic import AnyHttpUrl, AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from game_product_analytics.config import load_settings
from game_product_analytics.steam import STEAM_STORE_BASE_URL, SteamClient, SteamError


Text = Annotated[str, Field(min_length=1)]
Count = Annotated[int, Field(ge=0)]
Polarity = Literal["positive", "negative"]
SOURCE_ERRORS = (SteamError, httpx.RequestError, ValueError, KeyError, TypeError, AttributeError)


class PilotInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Source(PilotInput):
    url: AnyHttpUrl
    observed_at: AwareDatetime
    note: str = ""


class Screenshot(PilotInput):
    id: Text
    path: Path
    source: Source
    image_url: AnyHttpUrl | None = None


class Game(PilotInput):
    app_id: int = Field(gt=0)
    name: Text
    role: Text
    screenshots: list[Screenshot] = Field(default_factory=list)

    @model_validator(mode="after")
    def unique_screenshot_ids(self) -> Game:
        if len({shot.id for shot in self.screenshots}) != len(self.screenshots):
            raise ValueError("Screenshot IDs must be unique within a game")
        return self


class ReviewSelection(PilotInput):
    language: Text
    start_date: date
    end_date: date
    per_polarity: int = Field(ge=1, le=8)
    method: Text

    @model_validator(mode="after")
    def validate_period(self) -> ReviewSelection:
        if self.start_date > self.end_date:
            raise ValueError("Review start_date must be before or equal to end_date")
        return self


class Study(PilotInput):
    id: Text
    question: Text
    region: str = Field(pattern=r"^[A-Z]{2}$")
    criteria_version: Text
    visual_criteria: dict[Text, Text] = Field(min_length=1)
    review_criteria: dict[Text, Text] = Field(min_length=1)
    reviews: ReviewSelection
    model: Text
    games: list[Game] = Field(min_length=1)

    @model_validator(mode="after")
    def unique_app_ids(self) -> Study:
        if len({game.app_id for game in self.games}) != len(self.games):
            raise ValueError("Steam app IDs must be unique within a study")
        return self


class Store(PilotInput):
    source: Source
    release: str | None = None
    early_access: bool | None = None
    price: str | None = None
    discount_percent: int | None = Field(default=None, ge=0, le=100)


class Population(PilotInput):
    source: Source
    total: Count | None = None
    positive: Count | None = None

    @model_validator(mode="after")
    def validate_positive_count(self) -> Population:
        if self.total is not None and self.positive is not None and self.positive > self.total:
            raise ValueError("Positive reviews cannot exceed the Steam population")
        return self


class Players(PilotInput):
    source: Source
    concurrent: Count | None = None


class Review(PilotInput):
    id: Text
    url: AnyHttpUrl
    text: Text
    polarity: Polarity
    published: str


class GameEvidence(PilotInput):
    store: Store | None = None
    population: Population | None = None
    players: Players | None = None
    reviews: list[Review] = Field(default_factory=list)
    review_sources: list[Source] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def unique_reviews(self) -> GameEvidence:
        if len({review.id for review in self.reviews}) != len(self.reviews):
            raise ValueError("Review IDs must be unique within each game")
        if len({review.url for review in self.reviews}) != len(self.reviews):
            raise ValueError("Review links must be unique within each game")
        if self.reviews and not self.review_sources:
            raise ValueError("Supply the sample source for saved reviews")
        return self


class Evidence(PilotInput):
    study_id: Text
    games: dict[int, GameEvidence]


class Quote(PilotInput):
    criterion: Text
    quote: Text


class Reviewed(PilotInput):
    id: Text
    themes: list[Quote]


class VisualLabels(PilotInput):
    method: Literal["ollama", "manual"]
    labels: dict[Text, Text]
    note: str = ""


class GameAssessment(PilotInput):
    review_method: str = ""
    reviews: list[Reviewed] = Field(default_factory=list)
    visuals: dict[str, VisualLabels] = Field(default_factory=dict)
    notes: list[str] = Field(default_factory=list)


class Assessment(PilotInput):
    study_id: Text
    criteria_version: Text
    games: dict[int, GameAssessment]
    vision_outcome: str = ""
    prototype_test: str = ""


def now() -> datetime:
    return datetime.now(timezone.utc)


def write_new(path: Path, text: str) -> None:
    """Write a complete artifact without replacing a previous result."""
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent) as temp:
        temp.write(text)
        temp.flush()
        os.link(temp.name, path)


def local_image(root: Path, path: Path) -> Path:
    resolved = (root / path).resolve()
    if path.is_absolute() or not resolved.is_relative_to(root.resolve()):
        raise ValueError(f"Screenshot path must be relative to and inside the study directory: {path}")
    if resolved.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise ValueError(f"Unsupported screenshot format: {path}")
    return resolved


def validate_scope(study: Study, evidence: Evidence, assessment: Assessment | None = None) -> None:
    app_ids = {game.app_id for game in study.games}
    if evidence.study_id != study.id or evidence.games.keys() - app_ids:
        raise ValueError("Evidence does not match the study ID or game list")
    if assessment is not None and (
        assessment.study_id != study.id
        or assessment.criteria_version != study.criteria_version
        or assessment.games.keys() - app_ids
    ):
        raise ValueError("Assessment does not match the study ID, game list or criteria version")


def _review_query(app_id: int, **params: str | int) -> str:
    return f"{STEAM_STORE_BASE_URL}/appreviews/{app_id}?{urlencode(params)}"


async def collect(study: Study) -> Evidence:
    settings = load_settings()
    evidence = Evidence(study_id=study.id, games={})
    async with SteamClient(settings) as steam:
        for game in study.games:
            evidence.games[game.app_id] = await _collect_game(steam, game.app_id, study)
    return evidence


async def _collect_game(steam: SteamClient, app_id: int, study: Study) -> GameEvidence:
    evidence = GameEvidence()
    store_url = f"{STEAM_STORE_BASE_URL}/api/appdetails?appids={app_id}&cc={study.region}&l=english"
    try:
        store = (await steam.fetch_public_snapshot(store_url))[str(app_id)]
        if not store.get("success"):
            raise ValueError("no store data for this app or region")
        data = store["data"]
        pricing = data.get("price_overview") or {}
        genres = data.get("genres")
        evidence.store = Store(
            source=Source(url=store_url, observed_at=now(), note=f"Steam appdetails, requested region {study.region}"),
            release=(data.get("release_date") or {}).get("date") or None,
            early_access=any(str(genre.get("id")) == "70" for genre in genres) if genres else None,
            price="Free" if data.get("is_free") else pricing.get("final_formatted") or None,
            discount_percent=pricing.get("discount_percent"),
        )
    except SOURCE_ERRORS as exc:
        evidence.gaps.append(f"Steam store data: {exc}")

    players_url = f"https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/?appid={app_id}"
    try:
        players = (await steam.fetch_public_snapshot(players_url))["response"]
        if players.get("result") != 1:
            raise ValueError("Steam did not return a concurrent-player count")
        evidence.players = Players(
            source=Source(url=players_url, observed_at=now()), concurrent=players.get("player_count"),
        )
    except SOURCE_ERRORS as exc:
        evidence.gaps.append(f"Concurrent players: {exc}")

    population_url = _review_query(
        app_id, json=1, filter="all", language="all", review_type="all", purchase_type="all", num_per_page=0,
    )
    try:
        population = (await steam.fetch_public_snapshot(population_url))["query_summary"]
        evidence.population = Population(
            source=Source(
                url=population_url, observed_at=now(),
                note="Steam review summary: all languages and purchase types; default Steam off-topic filter",
            ),
            total=population.get("total_reviews"),
            positive=population.get("total_positive"),
        )
    except SOURCE_ERRORS as exc:
        evidence.gaps.append(f"Steam review population endpoint: {exc}")

    selection = study.reviews
    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    for polarity in ("positive", "negative"):
        sample_url = _review_query(
            app_id, json=1, filter="recent", language=selection.language,
            review_type=polarity, purchase_type="all", num_per_page=selection.per_polarity, cursor="*",
        )
        try:
            reviews = await steam.fetch_reviews(
                app_id, start_date=selection.start_date, end_date=selection.end_date,
                max_reviews=selection.per_polarity, language=selection.language, review_type=polarity,
            )
        except SOURCE_ERRORS as exc:
            evidence.gaps.append(f"{polarity.capitalize()} Steam review sample endpoint: {exc}")
            continue
        evidence.review_sources.append(Source(
            url=sample_url, observed_at=now(),
            note=f"{polarity.capitalize()} sample; time saved by the pilot (the Steam client may reuse its cache)",
        ))
        for row in reviews:
            if not row.review.strip() or not row.recommendation_id or not row.author_steam_id:
                continue
            url = f"https://steamcommunity.com/profiles/{row.author_steam_id}/recommended/{app_id}/"
            if row.recommendation_id in seen_ids or url in seen_urls:
                continue
            evidence.reviews.append(Review(
                id=row.recommendation_id, url=url, text=row.review, published=row.timestamp_created.isoformat(),
                polarity="positive" if row.voted_up else "negative",
            ))
            seen_ids.add(row.recommendation_id)
            seen_urls.add(url)
    return evidence
