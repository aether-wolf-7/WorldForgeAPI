from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from app.database import get_db
from app.agents import WorldDesigner, ContentBuilder, EventsAgent
from app.controllers import NarrativeController
from app.services import SnapshotService
from app.schemas import WorldData, EventProposal, EventResponse, SnapshotResponse
from pydantic import BaseModel

router = APIRouter()

# Initialize agents and services
world_designer = WorldDesigner()
content_builder = ContentBuilder()
events_agent = EventsAgent()
narrative_controller = NarrativeController()
snapshot_service = SnapshotService()

class GenerateWorldRequest(BaseModel):
    seed: Optional[str] = None

class ProposeEventsRequest(BaseModel):
    context: Optional[str] = None

@router.post("/generate_world", response_model=SnapshotResponse)
async def generate_world(
    request: GenerateWorldRequest = GenerateWorldRequest(),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a new world with regions, cities, resources, and factions.
    Creates a snapshot and returns it.
    """
    try:
        # Generate world using WorldDesigner agent
        world_data = await world_designer.generate_world(seed=request.seed)
        
        # Enrich with ContentBuilder
        world_data = await content_builder.enrich_world_data(world_data)
        
        # Create snapshot
        snapshot = await snapshot_service.create_snapshot(db, world_data)
        
        return snapshot_service.snapshot_to_response(snapshot)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating world: {str(e)}")

@router.post("/propose_events", response_model=List[EventResponse])
async def propose_events(
    request: ProposeEventsRequest = ProposeEventsRequest(),
    db: AsyncSession = Depends(get_db)
):
    """
    Propose events based on the current world state.
    Events are validated against narrative rules.
    """
    try:
        # Get latest world snapshot
        latest_snapshot = await snapshot_service.get_snapshot(db)
        if not latest_snapshot:
            raise HTTPException(status_code=404, detail="No world exists. Generate a world first.")
        
        world_data = WorldData(**latest_snapshot.world_data)
        
        # Generate event proposals using EventsAgent
        events = await events_agent.propose_events(world_data, context=request.context)
        
        # Validate events using NarrativeController
        validated_events = narrative_controller.validate_events(events, world_data)
        
        return validated_events
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error proposing events: {str(e)}")

@router.get("/snapshots", response_model=List[SnapshotResponse])
async def list_snapshots(db: AsyncSession = Depends(get_db)):
    """List all world snapshots"""
    snapshots = await snapshot_service.get_all_snapshots(db)
    return [snapshot_service.snapshot_to_response(s) for s in snapshots]

@router.get("/snapshots/{version}", response_model=SnapshotResponse)
async def get_snapshot(version: int, db: AsyncSession = Depends(get_db)):
    """Get a specific snapshot by version"""
    snapshot = await snapshot_service.get_snapshot(db, version)
    if not snapshot:
        raise HTTPException(status_code=404, detail=f"Snapshot version {version} not found")
    return snapshot_service.snapshot_to_response(snapshot)

@router.get("/current_world", response_model=WorldData)
async def get_current_world(db: AsyncSession = Depends(get_db)):
    """Get the current (latest) world state"""
    latest_snapshot = await snapshot_service.get_snapshot(db)
    if not latest_snapshot:
        raise HTTPException(status_code=404, detail="No world exists. Generate a world first.")
    return WorldData(**latest_snapshot.world_data)

