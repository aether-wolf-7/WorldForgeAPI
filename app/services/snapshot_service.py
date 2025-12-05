from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models import WorldSnapshot, Event
from app.schemas import WorldData, SnapshotResponse
import json
import os
from pathlib import Path

class SnapshotService:
    """Service for managing world snapshots and versioning"""
    
    def __init__(self):
        self.storage_dir = Path("storage/snapshots")
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    async def create_snapshot(self, db: AsyncSession, world_data: WorldData) -> WorldSnapshot:
        """
        Create a new snapshot of the world state.
        Returns the created snapshot with auto-incremented version.
        """
        # Get the next version number
        result = await db.execute(select(func.max(WorldSnapshot.version)))
        max_version = result.scalar()
        next_version = (max_version or 0) + 1
        
        # Convert world_data to dict for storage
        world_dict = world_data.model_dump()
        
        snapshot = WorldSnapshot(
            version=next_version,
            world_data=world_dict
        )
        
        db.add(snapshot)
        await db.commit()
        await db.refresh(snapshot)
        
        # Also save JSON file to disk
        await self._save_snapshot_to_file(snapshot.version, world_dict)
        
        return snapshot
    
    async def _save_snapshot_to_file(self, version: int, world_dict: dict):
        """Save snapshot as JSON file to storage/snapshots/"""
        filename = self.storage_dir / f"snapshot_v{version}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                "version": version,
                "world_data": world_dict
            }, f, indent=2, ensure_ascii=False)
    
    async def get_snapshot(self, db: AsyncSession, version: Optional[int] = None) -> Optional[WorldSnapshot]:
        """
        Get a snapshot by version number. If version is None, returns the latest.
        """
        if version is None:
            result = await db.execute(
                select(WorldSnapshot).order_by(WorldSnapshot.version.desc()).limit(1)
            )
            return result.scalar_one_or_none()
        else:
            result = await db.execute(
                select(WorldSnapshot).where(WorldSnapshot.version == version)
            )
            return result.scalar_one_or_none()
    
    async def get_all_snapshots(self, db: AsyncSession) -> List[WorldSnapshot]:
        """Get all snapshots ordered by version"""
        result = await db.execute(
            select(WorldSnapshot).order_by(WorldSnapshot.version.desc())
        )
        return list(result.scalars().all())
    
    async def rollback_to_version(self, db: AsyncSession, version: int) -> Optional[WorldData]:
        """
        Get world data from a specific version for rollback.
        Returns WorldData object or None if version doesn't exist.
        """
        snapshot = await self.get_snapshot(db, version)
        if snapshot:
            return WorldData(**snapshot.world_data)
        return None
    
    def snapshot_to_response(self, snapshot: WorldSnapshot) -> SnapshotResponse:
        """Convert a snapshot model to a response schema"""
        world_data = WorldData(**snapshot.world_data)
        return SnapshotResponse(
            id=snapshot.id,
            version=snapshot.version,
            created_at=snapshot.created_at,
            world_data=world_data
        )


