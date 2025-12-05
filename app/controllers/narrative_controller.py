from typing import List, Tuple
from app.schemas import WorldData, EventProposal, EventResponse

class NarrativeController:
    """
    Controller that validates events against world state and narrative rules.
    Prevents contradictions and ensures logical consistency.
    """
    
    def __init__(self):
        self.validation_rules = [
            self._rule_target_exists,
            self._rule_no_negative_population,
            self._rule_logical_effects
        ]
    
    def validate_event(self, event: EventProposal, world_data: WorldData) -> Tuple[bool, str]:
        """
        Validate an event proposal against world state and narrative rules.
        Returns (is_valid, validation_message)
        """
        for rule in self.validation_rules:
            is_valid, message = rule(event, world_data)
            if not is_valid:
                return False, message
        
        return True, "Event is valid"
    
    def validate_events(self, events: List[EventProposal], world_data: WorldData) -> List[EventResponse]:
        """
        Validate multiple events and return EventResponse objects.
        """
        results = []
        for event in events:
            is_valid, message = self.validate_event(event, world_data)
            results.append(EventResponse(
                event=event,
                validated=is_valid,
                validation_message=message if not is_valid else None
            ))
        return results
    
    def _rule_target_exists(self, event: EventProposal, world_data: WorldData) -> Tuple[bool, str]:
        """
        Rule 1: The event target (region, city, or faction) must exist in the world.
        """
        target = event.target
        
        # Check regions
        for region in world_data.regions:
            if region.name.lower() == target.lower():
                return True, ""
            # Check cities in region
            for city in region.cities:
                if city.name.lower() == target.lower():
                    return True, ""
        
        # Check factions
        for faction in world_data.factions:
            if faction.name.lower() == target.lower():
                return True, ""
        
        return False, f"Target '{target}' does not exist in the world"
    
    def _rule_no_negative_population(self, event: EventProposal, world_data: WorldData) -> Tuple[bool, str]:
        """
        Rule 2: Population changes cannot result in negative population.
        """
        if "population_change" in event.effects:
            change = event.effects["population_change"]
            if isinstance(change, (int, float)):
                # Find the target city
                for region in world_data.regions:
                    for city in region.cities:
                        if city.name.lower() == event.target.lower():
                            new_population = city.population + change
                            if new_population < 0:
                                return False, f"Event would reduce {city.name} population below zero"
                            return True, ""
        return True, ""
    
    def _rule_logical_effects(self, event: EventProposal, world_data: WorldData) -> Tuple[bool, str]:
        """
        Rule 3: Effects must be logically consistent (e.g., disasters reduce population, discoveries add resources).
        """
        event_type = event.event_type.lower()
        effects = event.effects
        
        # Check if disaster events have negative population impact
        if "disaster" in event_type or "plague" in event_type or "war" in event_type:
            if "population_change" in effects:
                change = effects["population_change"]
                if isinstance(change, (int, float)) and change > 0:
                    return False, "Disaster events should not increase population"
        
        # Check if positive events have appropriate effects
        if "discovery" in event_type or "prosperity" in event_type:
            # These should generally have positive or neutral effects
            if "population_change" in effects:
                change = effects["population_change"]
                if isinstance(change, (int, float)) and change < -100:
                    return False, "Discovery/prosperity events should not cause major population loss"
        
        return True, ""


