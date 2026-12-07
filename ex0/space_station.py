from pydantic import BaseModel, ValidationError, Field
from datetime import date


class SpaceStation(BaseModel):
    station_id: str = Field(..., min_length=3, max_length=10, alias="ID")
    name: str = Field(..., min_length=0, max_length=50, alias="Name")
    crew_size: int = Field(..., ge=1, le=20, alias="Crew")
    power_level: float = Field(..., ge=0.0, le=100.0, alias="Power")
    oxygen_level: float = Field(..., ge=0.0, le=100.0, alias="Oxygen")
    last_maintenance: date
    is_operational: bool = Field(default=True, alias="status")
    notes: str | None = Field(default=None, max_length=20)


if __name__ == "__main__":

    print("Space Station Data Validation")
    print("========================================")
    print("valid station created:")
    internationalSS = SpaceStation(ID="ISS001",
                                   Name="International Space Station",
                                   Crew=6, Power=85.5, Oxygen=92.3,
                                   last_maintenance=date(2026, 8, 13),
                                   status=True)
    print("ID:", internationalSS.station_id)
    print("Name:", internationalSS.name)
    print("Crew:", internationalSS.crew_size)
    print("Power:", internationalSS.power_level)
    print("Oxygen:", internationalSS.oxygen_level)
    print("Status:", "Operacional" if internationalSS.is_operational
          is True else "Not operacional")
    print("========================================")
    print("Expected validation error:")
    try:
        americanSS = SpaceStation(ID="ASS001",
                                  Name="American Space Station",
                                  Crew=30, Power=85.5, Oxygen=92.3,
                                  last_maintenance=date(2026, 8, 13),
                                  status=True)
    except ValidationError as e:
        print(e.errors()[0]["msg"])
