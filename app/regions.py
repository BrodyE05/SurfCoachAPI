# Regions SurfCoach can recommend. The app keeps its own copy in
# surfcoach/src/utils/regions.ts. A new region must be added in both places
# with the same id and name.

from dataclasses import dataclass


@dataclass(frozen=True)
class Region:
    id: str
    name: str


REGIONS = (Region(id="socal", name="Southern California"),)

REGION_IDS = tuple(region.id for region in REGIONS)
REGION_NAMES = tuple(region.name for region in REGIONS)
