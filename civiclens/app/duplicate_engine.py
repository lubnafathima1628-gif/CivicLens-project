import math
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from app.models import Incident
from app.config import settings

def calculate_haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great-circle distance between two points on the Earth
    in meters using the Haversine formula.
    """
    # Earth radius in meters
    R = 6371000.0

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    distance = R * c
    return distance


def find_matching_incident(
    db: Session,
    latitude: float,
    longitude: float,
    category: Optional[str] = None,
    max_distance_meters: float = settings.DUPLICATE_RADIUS_METERS
) -> Optional[Tuple[Incident, float]]:
    """
    Search for an existing un-resolved incident within the radius threshold
    that matches the category. Returns (Incident, distance_in_meters) or None.
    """
    active_incidents = db.query(Incident).filter(Incident.status != "Resolved").all()
    
    closest_incident = None
    min_distance = float("inf")

    for incident in active_incidents:
        # Check category match (if category is provided)
        if category:
            # Normalize categories for fuzzy matching
            cat1 = category.lower().split("/")[0].strip()
            cat2 = incident.category.lower().split("/")[0].strip()
            if cat1 not in cat2 and cat2 not in cat1:
                continue

        # Compute distance
        dist = calculate_haversine_distance(latitude, longitude, incident.latitude, incident.longitude)
        
        if dist <= max_distance_meters and dist < min_distance:
            min_distance = dist
            closest_incident = incident

    if closest_incident:
        return closest_incident, round(min_distance, 1)
    return None


def calculate_civic_score(base_severity: int, report_count: int, category: str = "") -> float:
    """
    Dynamically calculate the composite CivicScore (1 - 100) based on:
    - Base AI Severity (1-10) -> (severity * 8.5)
    - Consolidated Citizen Frequency -> ((report_count - 1) * 7.0)
    - Category baseline urgency bonus
    """
    # Category baseline multiplier
    category_bonus = 0.0
    cat_lower = category.lower()
    if "water" in cat_lower or "leak" in cat_lower or "drainage" in cat_lower or "flood" in cat_lower:
        category_bonus = 5.0
    elif "pothole" in cat_lower or "road" in cat_lower:
        category_bonus = 3.0

    score = (base_severity * 8.5) + ((report_count - 1) * 7.0) + category_bonus
    # Scale and clamp between 10.0 and 100.0
    return round(min(100.0, max(10.0, score)), 1)
