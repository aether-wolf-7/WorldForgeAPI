from typing import List, Dict, Any
from app.schemas import WorldData, EventProposal
import json
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

class EventsAgent:
    """AI agent responsible for generating and validating world events"""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    async def propose_events(self, world_data: WorldData, context: Optional[str] = None) -> List[EventProposal]:
        """
        Generate event proposals that make sense for the current world state.
        Returns a list of EventProposal objects.
        """
        world_summary = self._create_world_summary(world_data)
        
        prompt = f"""Analyze this world state and propose 2-3 logical events:
{world_summary}

{context if context else "Consider natural progressions, conflicts, discoveries, and changes."}

Return ONLY valid JSON:
{{
  "events": [
    {{
      "event_type": "string",
      "target": "string (must be an existing region, city, or faction name)",
      "description": "string",
      "effects": {{"key": "value"}}
    }}
  ]
}}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an event generator for a fantasy world. Always return valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            events_dict = json.loads(content)
            events = events_dict.get("events", [])
            
            return [EventProposal(**event) for event in events]
            
        except Exception as e:
            return self._generate_fallback_events(world_data)
    
    def _create_world_summary(self, world_data: WorldData) -> str:
        """Create a concise summary of world state"""
        lines = []
        lines.append("REGIONS:")
        for region in world_data.regions:
            lines.append(f"  {region.name} - {region.climate} {region.terrain}")
            for city in region.cities:
                lines.append(f"    City: {city.name} (pop: {city.population})")
        
        lines.append("\nRESOURCES:")
        for resource in world_data.resources:
            lines.append(f"  {resource.name} ({resource.type}, {resource.abundance})")
        
        lines.append("\nFACTIONS:")
        for faction in world_data.factions:
            lines.append(f"  {faction.name} ({faction.type}, influence: {faction.influence})")
        
        return "\n".join(lines)
    
    def _generate_fallback_events(self, world_data: WorldData) -> List[EventProposal]:
        """Generate simple fallback events"""
        events = []
        if world_data.regions:
            region = world_data.regions[0]
            events.append(EventProposal(
                event_type="discovery",
                target=region.name,
                description=f"Explorers discovered new resources in {region.name}",
                effects={"resource_discovery": "Mysterious Crystal"}
            ))
        return events


