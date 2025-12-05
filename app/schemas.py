from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class Resource(BaseModel):
    name: str
    type: str  # e.g., "mineral", "food", "energy"
    abundance: str  # e.g., "rare", "common", "abundant"
    description: Optional[str] = None

class Faction(BaseModel):
    name: str
    type: str  # e.g., "merchant", "military", "religious"
    influence: int = Field(ge=0, le=100)
    description: Optional[str] = None

class City(BaseModel):
    name: str
    population: int = Field(ge=0)
    region: str
    resources: List[str] = []  # Resource names available in this city
    factions: List[str] = []  # Faction names present in this city
    description: Optional[str] = None

class Region(BaseModel):
    name: str
    climate: str  # e.g., "temperate", "arid", "tropical"
    terrain: str  # e.g., "plains", "mountains", "coastal"
    resources: List[Resource] = []
    cities: List[City] = []
    description: Optional[str] = None

class WorldData(BaseModel):
    regions: List[Region] = []
    resources: List[Resource] = []
    factions: List[Faction] = []
    version: Optional[int] = None
    created_at: Optional[datetime] = None

class EventProposal(BaseModel):
    event_type: str  # e.g., "disaster", "trade", "conflict", "discovery"
    target: str  # e.g., region name, city name, faction name
    description: str
    effects: Dict[str, Any] = {}  # e.g., {"population_change": -100, "resource_discovery": "gold"}

class EventResponse(BaseModel):
    event: EventProposal
    validated: bool
    validation_message: Optional[str] = None
    applied: bool = False

class SnapshotResponse(BaseModel):
    id: int
    version: int
    created_at: datetime
    world_data: WorldData


