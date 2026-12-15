from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth.dependencies import get_current_user
from ..database import get_db
from ..regions import REGION_IDS
from .geo import haversine_miles
from .models import Spot
from .schemas import SkillLevel, SpotOut

router = APIRouter(
    prefix="/spots",
    tags=["spots"],
    dependencies=[Depends(get_current_user)],
)


@router.get("", response_model=list[SpotOut])
def list_spots(
    lat: float = Query(ge=-90, le=90),
    lng: float = Query(ge=-180, le=180),
    skill: SkillLevel | None = None,
    region: str = "socal",
    db: Session = Depends(get_db),
) -> list[SpotOut]:
    """Spots in a region, nearest first. Optionally only one skill level."""
    if region not in REGION_IDS:
        raise HTTPException(422, "Unknown region")

    query = select(Spot).where(Spot.region == region)
    if skill is not None:
        query = query.where(Spot.skill_level == skill)

    results = [
        SpotOut(
            id=spot.id,
            slug=spot.slug,
            name=spot.name,
            city=spot.city,
            break_type=spot.break_type,
            skill_level=spot.skill_level,
            description=spot.description,
            hazards=spot.hazards,
            parking=spot.parking,
            latitude=spot.latitude,
            longitude=spot.longitude,
            distance_miles=round(
                haversine_miles(lat, lng, spot.latitude, spot.longitude), 1
            ),
        )
        for spot in db.scalars(query)
    ]
    results.sort(key=lambda s: s.distance_miles)
    return results
