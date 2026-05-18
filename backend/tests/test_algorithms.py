import pytest
from datetime import datetime, timedelta
from app.models.domain import (
    Location, Resource, Emergency, TimeWindow, ResourceType,
    EquipmentType, EmergencySeverity, Assignment
)
from app.algorithms.allocation import (
    GreedyAllocationAlgorithm, HungarianAllocationAlgorithm,
    DomainAwareAllocationAlgorithm
)


@pytest.fixture
def sample_resources():
    """Create sample helicopter and rescue team resources."""
    resources = []
    
    # Helicopter 1 - Tuolumne Meadows base
    resources.append(Resource(
        id="heli-001",
        name="Sierra Rescue One",
        resource_type=ResourceType.HELICOPTER,
        location=Location(latitude=37.8716, longitude=-119.3700, elevation=2600),
        equipment=[EquipmentType.MEDICAL, EquipmentType.THERMAL, EquipmentType.COMMUNICATION],
        availability_window=TimeWindow(
            start=datetime.now(),
            end=datetime.now() + timedelta(hours=12)
        ),
        speed_kmh=280,
        capacity=4,
        is_available=True
    ))
    
    # Helicopter 2 - Yosemite Valley base
    resources.append(Resource(
        id="heli-002",
        name="Sierra Rescue Two",
        resource_type=ResourceType.HELICOPTER,
        location=Location(latitude=37.7413, longitude=-119.5864, elevation=1200),
        equipment=[EquipmentType.MEDICAL, EquipmentType.RAPPEL, EquipmentType.COMMUNICATION],
        availability_window=TimeWindow(
            start=datetime.now(),
            end=datetime.now() + timedelta(hours=12)
        ),
        speed_kmh=280,
        capacity=4,
        is_available=True
    ))
    
    # Ground team 1 - Near Half Dome
    resources.append(Resource(
        id="team-001",
        name="Half Dome Base Camp Team",
        resource_type=ResourceType.GROUND_TEAM,
        location=Location(latitude=37.7247, longitude=-119.5336, elevation=2100),
        equipment=[EquipmentType.SEARCH, EquipmentType.RAPPEL, EquipmentType.COMMUNICATION],
        availability_window=TimeWindow(
            start=datetime.now(),
            end=datetime.now() + timedelta(hours=12)
        ),
        speed_kmh=8,
        capacity=6,
        is_available=True
    ))
    
    # Drone - Mobile location
    resources.append(Resource(
        id="drone-001",
        name="Search Drone Alpha",
        resource_type=ResourceType.DRONE,
        location=Location(latitude=37.7450, longitude=-119.5500, elevation=1500),
        equipment=[EquipmentType.THERMAL, EquipmentType.SEARCH, EquipmentType.COMMUNICATION],
        availability_window=TimeWindow(
            start=datetime.now(),
            end=datetime.now() + timedelta(hours=12)
        ),
        speed_kmh=80,
        capacity=1,
        is_available=True
    ))
    
    return resources


@pytest.fixture
def sample_emergencies():
    """Create sample emergencies at Half Dome area."""
    emergencies = []
    
    # Critical: Injured climber at Half Dome summit
    emergencies.append(Emergency(
        id="emg-001",
        location=Location(latitude=37.7265, longitude=-119.5316, elevation=2634),
        severity=EmergencySeverity.CRITICAL,
        report_time=datetime.now(),
        required_equipment=[EquipmentType.MEDICAL, EquipmentType.RAPPEL],
        hikers_count=2,
        description="Climber with broken leg at Half Dome summit",
        max_response_time_minutes=60
    ))
    
    # High: Lost hikers on Half Dome trail
    emergencies.append(Emergency(
        id="emg-002",
        location=Location(latitude=37.7300, longitude=-119.5250, elevation=2400),
        severity=EmergencySeverity.HIGH,
        report_time=datetime.now(),
        required_equipment=[EquipmentType.SEARCH, EquipmentType.COMMUNICATION],
        hikers_count=3,
        description="Group of 3 lost hikers on Half Dome trail",
        max_response_time_minutes=90
    ))
    
    # Medium: Hiker with dehydration
    emergencies.append(Emergency(
        id="emg-003",
        location=Location(latitude=37.7200, longitude=-119.5400, elevation=2300),
        severity=EmergencySeverity.MEDIUM,
        report_time=datetime.now(),
        required_equipment=[EquipmentType.MEDICAL],
        hikers_count=1,
        description="Hiker with severe dehydration",
        max_response_time_minutes=120
    ))
    
    return emergencies


def test_location_distance():
    """Test distance calculation between locations."""
    loc1 = Location(latitude=37.7265, longitude=-119.5316, elevation=2634)
    loc2 = Location(latitude=37.7413, longitude=-119.5864, elevation=1200)
    distance = loc1.distance_to(loc2)
    assert distance > 0
    assert distance < 10  # Should be less than 10km


def test_resource_can_respond():
    """Test resource availability checking."""
    resource = Resource(
        id="r1",
        name="Test Resource",
        resource_type=ResourceType.HELICOPTER,
        location=Location(latitude=37.7413, longitude=-119.5864, elevation=1200),
        equipment=[EquipmentType.MEDICAL, EquipmentType.THERMAL],
        availability_window=TimeWindow(
            start=datetime.now(),
            end=datetime.now() + timedelta(hours=2)
        ),
        speed_kmh=280
    )
    
    emergency = Emergency(
        id="e1",
        location=Location(latitude=37.7265, longitude=-119.5316, elevation=2634),
        severity=EmergencySeverity.CRITICAL,
        report_time=datetime.now(),
        required_equipment=[EquipmentType.MEDICAL],
        hikers_count=2
    )
    
    assert resource.can_respond_to(emergency) is True


def test_resource_cannot_respond_missing_equipment():
    """Test resource rejection for missing equipment."""
    resource = Resource(
        id="r1",
        name="Test Resource",
        resource_type=ResourceType.GROUND_TEAM,
        location=Location(latitude=37.7413, longitude=-119.5864, elevation=1200),
        equipment=[EquipmentType.SEARCH],
        availability_window=TimeWindow(
            start=datetime.now(),
            end=datetime.now() + timedelta(hours=2)
        ),
        speed_kmh=8
    )
    
    emergency = Emergency(
        id="e1",
        location=Location(latitude=37.7265, longitude=-119.5316, elevation=2634),
        severity=EmergencySeverity.CRITICAL,
        report_time=datetime.now(),
        required_equipment=[EquipmentType.MEDICAL, EquipmentType.RAPPEL],
        hikers_count=2
    )
    
    assert resource.can_respond_to(emergency) is False


def test_greedy_allocation(sample_resources, sample_emergencies):
    """Test greedy allocation algorithm."""
    algorithm = GreedyAllocationAlgorithm(sample_resources)
    result = algorithm.allocate(sample_emergencies)
    
    assert result.algorithm_name == "Greedy Sequential"
    assert len(result.assignments) > 0
    assert result.coverage_rate > 0
    assert result.average_response_time_minutes >= 0
    assert result.execution_time_ms >= 0


def test_hungarian_allocation(sample_resources, sample_emergencies):
    """Test Hungarian algorithm allocation."""
    algorithm = HungarianAllocationAlgorithm(sample_resources)
    result = algorithm.allocate(sample_emergencies)
    
    assert result.algorithm_name == "Hungarian Munkres"
    assert len(result.assignments) > 0
    assert result.coverage_rate > 0
    assert result.average_response_time_minutes >= 0
    assert result.execution_time_ms >= 0


def test_domain_aware_allocation(sample_resources, sample_emergencies):
    """Test domain-aware allocation algorithm."""
    algorithm = DomainAwareAllocationAlgorithm(sample_resources)
    result = algorithm.allocate(sample_emergencies)
    
    assert result.algorithm_name == "Domain-Aware Heuristic"
    assert len(result.assignments) > 0
    assert result.coverage_rate > 0
    assert result.average_response_time_minutes >= 0
    assert result.execution_time_ms >= 0


def test_algorithm_comparison(sample_resources, sample_emergencies):
    """Compare allocation results from different algorithms."""
    greedy = GreedyAllocationAlgorithm(sample_resources).allocate(sample_emergencies)
    hungarian = HungarianAllocationAlgorithm(sample_resources).allocate(sample_emergencies)
    domain_aware = DomainAwareAllocationAlgorithm(sample_resources).allocate(sample_emergencies)
    
    results = [greedy, hungarian, domain_aware]
    
    print("\n\nAllocation Algorithm Comparison:")
    print("=" * 80)
    for result in results:
        print(f"\n{result.algorithm_name}:")
        print(f"  Total Score: {result.total_score:.2f}")
        print(f"  Coverage Rate: {result.coverage_rate * 100:.1f}%")
        print(f"  Avg Response Time: {result.average_response_time_minutes:.1f} minutes")
        print(f"  Execution Time: {result.execution_time_ms:.2f} ms")
        print(f"  Assignments: {len(result.assignments)}")
    print("\n" + "=" * 80)
    
    assert all(r.coverage_rate <= 1.0 for r in results)
    assert len(results) == 3


def test_empty_allocation(sample_resources):
    """Test allocation with no emergencies."""
    algorithm = GreedyAllocationAlgorithm(sample_resources)
    result = algorithm.allocate([])
    
    assert len(result.assignments) == 0
    assert result.coverage_rate == 0.0


def test_no_resources_allocation(sample_emergencies):
    """Test allocation with no resources."""
    algorithm = GreedyAllocationAlgorithm([])
    result = algorithm.allocate(sample_emergencies)
    
    assert len(result.assignments) == 0
    assert result.coverage_rate == 0.0
    assert len(result.unassigned_emergencies) == len(sample_emergencies)
