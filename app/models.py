from sqlalchemy import Column, Integer, String, JSON, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class WorldSnapshot(Base):
    __tablename__ = "world_snapshots"
    
    id = Column(Integer, primary_key=True, index=True)
    version = Column(Integer, unique=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    world_data = Column(JSON)
    
    events = relationship("Event", back_populates="snapshot")

class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    snapshot_id = Column(Integer, ForeignKey("world_snapshots.id"))
    event_type = Column(String)
    event_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    snapshot = relationship("WorldSnapshot", back_populates="events")


