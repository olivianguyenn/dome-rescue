from abc import ABC, abstractmethod
from typing import List, Dict, Tuple
from datetime import datetime
from ..models.domain import (
    Resource, Emergency, Assignment, AllocationResult, ResourceType
)
import time
import numpy as np
from scipy.optimize import linear_sum_assignment


class AllocationAlgorithm(ABC):
    """Base class for allocation algorithms."""

    def __init__(self, resources: List[Resource]):
        self.resources = resources

    @abstractmethod
    def allocate(self, emergencies: List[Emergency]) -> AllocationResult:
        """Allocate resources to emergencies."""
        pass

    def _calculate_assignment_score(
        self, resource: Resource, emergency: Emergency
    ) -> float:
        """Calculate score for assigning a resource to an emergency."""
        if not resource.can_respond_to(emergency):
            return -1.0

        distance = resource.location.distance_to(emergency.location)
        response_time = resource.estimated_response_time_minutes(emergency.location)

        score = resource.suitability_score(emergency)
        
        severity_weight = {
            "critical": 1.0,
            "high": 0.8,
            "medium": 0.6,
            "low": 0.4,
        }
        score *= severity_weight.get(emergency.severity.value, 0.5)
        
        return score

    def _build_metrics(
        self,
        assignments: List[Assignment],
        emergencies: List[Emergency],
        execution_time_ms: float,
        algorithm_name: str,
    ) -> AllocationResult:
        """Build allocation result with metrics."""
        assigned_emergency_ids = set(a.emergency_id for a in assignments)
        unassigned_emergencies = [e.id for e in emergencies if e.id not in assigned_emergency_ids]
        coverage_rate = len(assignments) / len(emergencies) if emergencies else 0.0
        
        total_score = sum(a.confidence_score for a in assignments)
        
        response_times = []
        for assignment in assignments:
            emergency = next((e for e in emergencies if e.id == assignment.emergency_id), None)
            if emergency:
                for resource_id in assignment.resource_ids:
                    resource = next((r for r in self.resources if r.id == resource_id), None)
                    if resource:
                        response_times.append(
                            resource.estimated_response_time_minutes(emergency.location)
                        )
        
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0.0

        return AllocationResult(
            assignments=assignments,
            algorithm_name=algorithm_name,
            total_score=total_score,
            coverage_rate=coverage_rate,
            average_response_time_minutes=avg_response_time,
            unassigned_emergencies=unassigned_emergencies,
            execution_time_ms=execution_time_ms,
            metadata={
                "num_resources": len(self.resources),
                "num_emergencies": len(emergencies),
                "num_assignments": len(assignments),
            }
        )


class GreedyAllocationAlgorithm(AllocationAlgorithm):
    """Sequential greedy algorithm: assign best available resource to each emergency."""

    def allocate(self, emergencies: List[Emergency]) -> AllocationResult:
        start_time = time.time()
        assignments = []
        assigned_resources = set()

        sorted_emergencies = sorted(
            emergencies,
            key=lambda e: {"critical": 0, "high": 1, "medium": 2, "low": 3}[e.severity.value]
        )

        for emergency in sorted_emergencies:
            best_resource = None
            best_score = -1.0

            for resource in self.resources:
                if resource.id in assigned_resources:
                    continue

                score = self._calculate_assignment_score(resource, emergency)
                if score > best_score:
                    best_score = score
                    best_resource = resource

            if best_resource and best_score > 0:
                response_time = best_resource.estimated_response_time_minutes(emergency.location)
                assignment = Assignment(
                    id="",
                    emergency_id=emergency.id,
                    resource_ids=[best_resource.id],
                    assignment_time=datetime.now(),
                    estimated_arrival_time=datetime.fromtimestamp(
                        datetime.now().timestamp() + response_time * 60
                    ),
                    confidence_score=best_score,
                    algorithm_used="Greedy"
                )
                assignments.append(assignment)
                assigned_resources.add(best_resource.id)

        execution_time_ms = (time.time() - start_time) * 1000
        return self._build_metrics(assignments, emergencies, execution_time_ms, "Greedy Sequential")


class HungarianAllocationAlgorithm(AllocationAlgorithm):
    """Hungarian/Munkres algorithm for optimal batch assignment."""

    def allocate(self, emergencies: List[Emergency]) -> AllocationResult:
        start_time = time.time()

        if not emergencies or not self.resources:
            return self._build_metrics([], emergencies, 0, "Hungarian")

        n_emergencies = len(emergencies)
        n_resources = len(self.resources)
        matrix_size = max(n_emergencies, n_resources)

        cost_matrix = np.full((matrix_size, matrix_size), -1.0)

        for i, emergency in enumerate(emergencies):
            for j, resource in enumerate(self.resources):
                score = self._calculate_assignment_score(resource, emergency)
                cost_matrix[i, j] = -score if score >= 0 else -1.0

        row_indices, col_indices = linear_sum_assignment(cost_matrix)

        assignments = []
        assigned_resources = set()

        for row_idx, col_idx in zip(row_indices, col_indices):
            if row_idx < n_emergencies and col_idx < n_resources:
                score = -cost_matrix[row_idx, col_idx]
                if score > 0:
                    emergency = emergencies[row_idx]
                    resource = self.resources[col_idx]
                    
                    response_time = resource.estimated_response_time_minutes(emergency.location)
                    assignment = Assignment(
                        id="",
                        emergency_id=emergency.id,
                        resource_ids=[resource.id],
                        assignment_time=datetime.now(),
                        estimated_arrival_time=datetime.fromtimestamp(
                            datetime.now().timestamp() + response_time * 60
                        ),
                        confidence_score=score,
                        algorithm_used="Hungarian"
                    )
                    assignments.append(assignment)
                    assigned_resources.add(resource.id)

        execution_time_ms = (time.time() - start_time) * 1000
        return self._build_metrics(assignments, emergencies, execution_time_ms, "Hungarian Munkres")


class DomainAwareAllocationAlgorithm(AllocationAlgorithm):
    """Domain-aware algorithm incorporating elevation, equipment specialization, and team dynamics."""

    def allocate(self, emergencies: List[Emergency]) -> AllocationResult:
        start_time = time.time()
        assignments = []
        assigned_resources = set()

        sorted_emergencies = sorted(
            emergencies,
            key=lambda e: (
                {"critical": 0, "high": 1, "medium": 2, "low": 3}[e.severity.value],
                -e.hikers_count
            )
        )

        for emergency in sorted_emergencies:
            candidates = []

            for resource in self.resources:
                if resource.id in assigned_resources:
                    continue

                base_score = self._calculate_assignment_score(resource, emergency)
                if base_score <= 0:
                    continue

                enhanced_score = base_score

                if resource.resource_type == ResourceType.HELICOPTER:
                    enhanced_score *= 1.2

                elevation_diff = resource.location.elevation_difference(emergency.location)
                if elevation_diff > 1000:
                    enhanced_score *= 0.9
                elif elevation_diff < 500:
                    enhanced_score *= 1.05

                resource_count_penalty = (len(assigned_resources) / max(len(self.resources), 1)) * 0.1
                enhanced_score *= (1 - resource_count_penalty)

                candidates.append((resource, enhanced_score))

            if candidates:
                best_resource, best_score = max(candidates, key=lambda x: x[1])
                response_time = best_resource.estimated_response_time_minutes(emergency.location)
                
                assignment = Assignment(
                    id="",
                    emergency_id=emergency.id,
                    resource_ids=[best_resource.id],
                    assignment_time=datetime.now(),
                    estimated_arrival_time=datetime.fromtimestamp(
                        datetime.now().timestamp() + response_time * 60
                    ),
                    confidence_score=best_score,
                    algorithm_used="Domain-Aware"
                )
                assignments.append(assignment)
                assigned_resources.add(best_resource.id)

        execution_time_ms = (time.time() - start_time) * 1000
        return self._build_metrics(assignments, emergencies, execution_time_ms, "Domain-Aware Heuristic")
