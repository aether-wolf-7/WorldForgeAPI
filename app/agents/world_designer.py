from typing import Dict, Any, Optional
import json
from app.schemas import WorldData, Region, City, Resource, Faction
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

class WorldDesigner:
    """AI agent responsible for generating the initial world structure"""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    async def generate_world(self, seed: Optional[str] = None) -> WorldData:
        """
        Generate a complete world structure with regions, cities, resources, and factions.
        Returns structured WorldData.
        """
        prompt = f"""Generate a fantasy world with the following structure:
- 3-5 distinct regions with different climates and terrains
- Each region should have 2-3 cities
- Define 5-7 unique resources (minerals, food, energy sources)
- Create 3-4 factions with different types and influence levels

Return ONLY valid JSON matching this exact structure:
{{
  "regions": [
    {{
      "name": "string",
      "climate": "string",
      "terrain": "string",
      "description": "string",
      "resources": [
        {{"name": "string", "type": "string", "abundance": "string", "description": "string"}}
      ],
      "cities": [
        {{
          "name": "string",
          "population": integer,
          "region": "string (must match region name)",
          "resources": ["array of resource names"],
          "factions": ["array of faction names"],
          "description": "string"
        }}
      ]
    }}
  ],
  "resources": [
    {{"name": "string", "type": "string", "abundance": "string", "description": "string"}}
  ],
  "factions": [
    {{"name": "string", "type": "string", "influence": integer (0-100), "description": "string"}}
  ]
}}

{"Use this seed for inspiration: " + seed if seed else "Be creative and diverse."}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a world-building assistant. Always return valid JSON only, no markdown formatting."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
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
            
            world_dict = json.loads(content)
            
            # Convert to Pydantic models
            resources = [Resource(**r) for r in world_dict.get("resources", [])]
            factions = [Faction(**f) for f in world_dict.get("factions", [])]
            
            regions = []
            for r_data in world_dict.get("regions", []):
                region_resources = [Resource(**res) for res in r_data.get("resources", [])]
                cities = [City(**c) for c in r_data.get("cities", [])]
                regions.append(Region(
                    name=r_data["name"],
                    climate=r_data["climate"],
                    terrain=r_data["terrain"],
                    description=r_data.get("description"),
                    resources=region_resources,
                    cities=cities
                ))
            
            return WorldData(
                regions=regions,
                resources=resources,
                factions=factions
            )
            
        except Exception as e:
            # Fallback to a simple default world if AI fails
            return self._generate_fallback_world()
    
    def _generate_fallback_world(self) -> WorldData:
        """Fallback world if AI generation fails"""
        return WorldData(
            regions=[
                Region(
                    name="Northern Plains",
                    climate="temperate",
                    terrain="plains",
                    description="Vast grasslands with scattered settlements",
                    resources=[
                        Resource(name="Wheat", type="food", abundance="abundant", description="Staple crop")
                    ],
                    cities=[
                        City(
                            name="Plainsburg",
                            population=5000,
                            region="Northern Plains",
                            resources=["Wheat"],
                            factions=["Merchant Guild"],
                            description="Trading hub"
                        )
                    ]
                )
            ],
            resources=[
                Resource(name="Wheat", type="food", abundance="abundant", description="Staple crop")
            ],
            factions=[
                Faction(name="Merchant Guild", type="merchant", influence=60, description="Trade organization")
            ]
        )

