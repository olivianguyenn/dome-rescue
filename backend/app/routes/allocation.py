from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime
from pydantic import BaseModel, Field
from ..models.domain import (
    Resource, Emergency, Assignment, AllocationResult, Location, TimeWindow,
    ResourceType, EquipmentType, EmergencySeverity
)
from ..algorithms.allocation import (
    GreedyAllocationAlgorithm, HungarianAllocationAlgorithm, 
    DomainAwareAllocationAlgorithm
)

router = APIRouter()

class LocationDTO(BaseModel):
    latitude: float
    longitude: float
    elevation: float = 0.0

class ResourceRequest(BaseModel):
    name: str
    resource_type: str
    latitude: float
    longitude: float
    elevation: float = 0.0
    equipment: List[str]
    speed_kmh: float
    capacity: int = 1
    availability_start: datetime
    availability_end: datetime
    is_available: bool = True

class EmergencyRequest(BaseModel):
    location: LocationDTO
    severity: str
    report_time: datetime
    required_equipment: List[str]
    hikers_count: int = 1
    description: str = ""
    max_response_time_minutes: float = 120.0

class AssignmentDTO(BaseModel):
    id: str
    emergency_id: str
    resource_ids: List[str]
    assignment_time: datetime
    estimated_arrival_time: datetime
    confidence_score: float
    algorithm_used: str

class AllocationResultDTO(BaseModel):
    assignments: List[AssignmentDTO]
    algorithm_name: str
    total_score: float
    coverage_rate: float
    average_response_time_minutes: float
    unassigned_emergencies: List[str]
    execution_time_ms: float
    metadata: dict

in_memory_resources: List[Resource] = []
in_memory_emergencies: List[Emergency] = []
in_memory_allocations: List[AllocationResult] = []


def _serialize_assignment(a: Assignment) -> dict:
    return {
        "id": a.id,
        "emergency_id": a.emergency_id,
        "resource_ids": a.resource_ids,
        "assignment_time": a.assignment_time,
        "estimated_arrival_time": a.estimated_arrival_time,
        "confidence_score": a.confidence_score,
        "algorithm_used": a.algorithm_used,
    }


def _serialize_allocation_result(alloc: AllocationResult) -> dict:
    return {
        "algorithm_name": alloc.algorithm_name,
        "total_score": alloc.total_score,
        "coverage_rate": alloc.coverage_rate,
        "average_response_time_minutes": alloc.average_response_time_minutes,
        "unassigned_emergencies": alloc.unassigned_emergencies,
        "execution_time_ms": alloc.execution_time_ms,
        "num_assignments": len(alloc.assignments),
        "assignments": [_serialize_assignment(a) for a in alloc.assignments],
    }


def _serialize_resource(r: Resource) -> dict:
    return {
        "id": r.id,
        "name": r.name,
        "resource_type": r.resource_type.value,
        "latitude": r.location.latitude,
        "longitude": r.location.longitude,
        "elevation": r.location.elevation,
        "equipment": [eq.value for eq in r.equipment],
        "speed_kmh": r.speed_kmh,
        "capacity": r.capacity,
        "is_available": r.is_available,
    }


def _serialize_emergency(e: Emergency) -> dict:
    return {
        "id": e.id,
        "location": {
            "latitude": e.location.latitude,
            "longitude": e.location.longitude,
            "elevation": e.location.elevation,
        },
        "severity": e.severity.value,
        "report_time": e.report_time,
        "required_equipment": [eq.value for eq in e.required_equipment],
        "hikers_count": e.hikers_count,
        "description": e.description,
        "max_response_time_minutes": e.max_response_time_minutes,
    }


@router.post("/allocate")
async def allocate_resources(
    resources_data: List[ResourceRequest],
    emergencies_data: List[EmergencyRequest]
) -> dict:
    """
    Run allocation algorithms on provided resources and emergencies.
    Returns results from all three algorithms for comparison.
    """
    try:
        resources = []
        for r in resources_data:
            resource = Resource(
                id="",
                name=r.name,
                resource_type=ResourceType(r.resource_type),
                location=Location(latitude=r.latitude, longitude=r.longitude, elevation=r.elevation),
                equipment=[EquipmentType(eq) for eq in r.equipment],
                availability_window=TimeWindow(start=r.availability_start, end=r.availability_end),
                speed_kmh=r.speed_kmh,
                capacity=r.capacity,
                is_available=r.is_available
            )
            resources.append(resource)

        emergencies = []
        for e in emergencies_data:
            emergency = Emergency(
                id="",
                location=Location(latitude=e.location.latitude, longitude=e.location.longitude, elevation=e.location.elevation),
                severity=EmergencySeverity(e.severity),
                report_time=e.report_time,
                required_equipment=[EquipmentType(eq) for eq in e.required_equipment],
                hikers_count=e.hikers_count,
                description=e.description,
                max_response_time_minutes=e.max_response_time_minutes
            )
            emergencies.append(emergency)

        in_memory_resources.clear()
        in_memory_resources.extend(resources)
        in_memory_emergencies.clear()
        in_memory_emergencies.extend(emergencies)

        greedy = GreedyAllocationAlgorithm(resources)
        hungarian = HungarianAllocationAlgorithm(resources)
        domain_aware = DomainAwareAllocationAlgorithm(resources)

        result_greedy = greedy.allocate(emergencies)
        result_hungarian = hungarian.allocate(emergencies)
        result_domain_aware = domain_aware.allocate(emergencies)

        in_memory_allocations.clear()
        in_memory_allocations.extend([result_greedy, result_hungarian, result_domain_aware])

        return {
            "results": [
                _serialize_allocation_result(result_greedy),
                _serialize_allocation_result(result_hungarian),
                _serialize_allocation_result(result_domain_aware),
            ],
            "resources": [_serialize_resource(r) for r in resources],
            "emergencies": [_serialize_emergency(e) for e in emergencies],
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/allocations")
async def get_allocations() -> dict:
    """Get all computed allocations."""
    results = []
    for alloc in in_memory_allocations:
        assignments_data = []
        for a in alloc.assignments:
            assignments_data.append({
                "id": a.id,
                "emergency_id": a.emergency_id,
                "resource_ids": a.resource_ids,
                "assignment_time": a.assignment_time,
                "estimated_arrival_time": a.estimated_arrival_time,
                "confidence_score": a.confidence_score,
                "algorithm_used": a.algorithm_used
            })
        
        results.append({
            "algorithm_name": alloc.algorithm_name,
            "total_score": alloc.total_score,
            "coverage_rate": alloc.coverage_rate,
            "average_response_time_minutes": alloc.average_response_time_minutes,
            "unassigned_emergencies": alloc.unassigned_emergencies,
            "execution_time_ms": alloc.execution_time_ms,
            "assignments": assignments_data
        })
    
    return {"allocations": results}


@router.post("/clear")
async def clear_data() -> dict:
    """Clear all in-memory data."""
    in_memory_resources.clear()
    in_memory_emergencies.clear()
    in_memory_allocations.clear()
    return {"status": "cleared"}
