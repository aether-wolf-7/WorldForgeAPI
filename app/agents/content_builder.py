from typing import List, Dict, Any, Optional
import json
from app.schemas import WorldData, EventProposal
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

class ContentBuilder:
    """AI agent responsible for enriching world content and generating detailed descriptions"""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    async def enrich_world_data(self, world_data: WorldData) -> WorldData:
        """
        Enhance world data with richer descriptions and details.
        Returns enriched WorldData.
        """
        # For the test phase, we'll keep it simple and just ensure descriptions are present
        # In a full implementation, this would add more narrative depth
        return world_data
    
    async def generate_event_proposals(self, world_data: WorldData, count: int = 3) -> List[EventProposal]:
        """
        Generate logical event proposals based on current world state.
        Returns a list of EventProposal objects.
        """
        world_summary = self._summarize_world(world_data)
        
        prompt = f"""Based on this world state:
{world_summary}

Generate {count} logical event proposals that could happen in this world. Events should be:
- Logically consistent with the world state
- Have clear effects (population changes, resource discoveries, faction conflicts, etc.)
- Target specific regions, cities, or factions that exist in the world

Return ONLY valid JSON matching this structure:
{{
  "events": [
    {{
      "event_type": "string (e.g., disaster, trade, conflict, discovery, migration)",
      "target": "string (region name, city name, or faction name)",
      "description": "string (detailed description of the event)",
      "effects": {{
        "key": "value (e.g., population_change: -100, resource_discovery: 'Gold', faction_influence_change: 10)"
      }}
    }}
  ]
}}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a narrative event generator. Always return valid JSON only, no markdown formatting."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            # Remove markdown code blocks if present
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
            # Fallback to simple default events
            return self._generate_fallback_events(world_data, count)
    
    def _summarize_world(self, world_data: WorldData) -> str:
        """Create a text summary of the world state for AI prompts"""
        summary = f"World has {len(world_data.regions)} regions:\n"
        for region in world_data.regions:
            summary += f"- {region.name} ({region.climate}, {region.terrain}) with {len(region.cities)} cities\n"
            for city in region.cities:
                summary += f"  * {city.name} (pop: {city.population})\n"
        
        summary += f"\nResources: {', '.join([r.name for r in world_data.resources])}\n"
        summary += f"Factions: {', '.join([f.name for f in world_data.factions])}\n"
        
        return summary
    
    def _generate_fallback_events(self, world_data: WorldData, count: int) -> List[EventProposal]:
        """Fallback events if AI generation fails"""
        events = []
        if world_data.regions and world_data.regions[0].cities:
            city = world_data.regions[0].cities[0]
            events.append(EventProposal(
                event_type="discovery",
                target=city.name,
                description=f"A new resource deposit was discovered near {city.name}",
                effects={"resource_discovery": "Iron Ore"}
            ))
        return events[:count]


