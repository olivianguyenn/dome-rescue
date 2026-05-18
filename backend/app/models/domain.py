from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import uuid


class ResourceType(str, Enum):
    HELICOPTER = "helicopter"
    GROUND_TEAM = "ground_team"
    DRONE = "drone"


class EquipmentType(str, Enum):
    MEDICAL = "medical"
    RAPPEL = "rappel"
    SEARCH = "search"
    COMMUNICATION = "communication"
    THERMAL = "thermal"


class EmergencySeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class Location:
    latitude: float
    longitude: float
    elevation: float = 0.0

    def distance_to(self, other: "Location") -> float:
        """Calculate approximate distance in kilometers using Haversine formula."""
        import math
        R = 6371
        lat1, lon1 = math.radians(self.latitude), math.radians(self.longitude)
        lat2, lon2 = math.radians(other.latitude), math.radians(other.longitude)
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))
        return R * c

    def elevation_difference(self, other: "Location") -> float:
        """Elevation difference in meters."""
        return abs(self.elevation - other.elevation)


@dataclass
class TimeWindow:
    start: datetime
    end: datetime

    def contains(self, time: datetime) -> bool:
        return self.start <= time <= self.end

    def overlaps(self, other: "TimeWindow") -> bool:
        return self.start <= other.end and other.start <= self.end


@dataclass
class Resource:
    id: str
    name: str
    resource_type: ResourceType
    location: Location
    equipment: List[EquipmentType]
    availability_window: TimeWindow
    speed_kmh: float
    capacity: int = 1
    is_available: bool = True

    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())

    def can_respond_to(self, emergency: "Emergency") -> bool:
        """Check if resource can respond to emergency."""
        if not self.is_available:
            return False
        if not self.availability_window.contains(emergency.report_time):
            return False
        if emergency.required_equipment and not any(
            eq in self.equipment for eq in emergency.required_equipment
        ):
            return False
        return True

    def estimated_response_time_minutes(self, location: Location) -> float:
        """Estimate response time in minutes."""
        distance = self.location.distance_to(location)
        return (distance / self.speed_kmh) * 60

    def suitability_score(self, emergency: "Emergency") -> float:
        """Score suitability for responding to emergency (0-100)."""
        if not self.can_respond_to(emergency):
            return 0.0

        distance = self.location.distance_to(emergency.location)
        response_time = (distance / self.speed_kmh) * 60
        
        score = 100.0
        score *= (1 - min(response_time / 120, 0.8))
        
        equipment_match = sum(
            1 for eq in emergency.required_equipment if eq in self.equipment
        ) / max(len(emergency.required_equipment), 1)
        score *= (0.5 + 0.5 * equipment_match)
        
        return score


@dataclass
class Emergency:
    id: str
    location: Location
    severity: EmergencySeverity
    report_time: datetime
    required_equipment: List[EquipmentType]
    hikers_count: int = 1
    description: str = ""
    max_response_time_minutes: float = 120.0
    is_resolved: bool = False

    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())


@dataclass
class Assignment:
    id: str
    emergency_id: str
    resource_ids: List[str]
    assignment_time: datetime
    estimated_arrival_time: datetime
    confidence_score: float = 0.0
    algorithm_used: str = ""

    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())


@dataclass
class AllocationResult:
    assignments: List[Assignment]
    algorithm_name: str
    total_score: float
    coverage_rate: float
    average_response_time_minutes: float
    unassigned_emergencies: List[str]
    execution_time_ms: float
    metadata: Dict = field(default_factory=dict)
