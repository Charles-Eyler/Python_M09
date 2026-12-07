from enum import Enum
from pydantic import BaseModel, Field, model_validator
from pydantic import ValidationError
from pydantic_core import PydanticCustomError as PCE
from datetime import date
from typing import Annotated
from annotated_types import Len


class Rank(str, Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(..., min_length=3, max_length=10, alias="ID")
    name: str = Field(..., min_length=2, max_length=50)
    rank: Rank
    age: int = Field(..., ge=18, le=80)
    specialization: str = Field(..., min_length=3, max_length=30)
    years_experience: int = Field(..., ge=0, le=50)
    is_active: bool = True


class SpaceMission(BaseModel):
    mission_id: str = Field(..., min_length=5, max_length=15, alias="ID")
    mission_name: str = Field(..., min_length=3, max_length=100, alias="name")
    destination: str = Field(..., min_length=3, max_length=50,
                             alias="destination")
    launch_date: date
    duration_days: int = Field(..., ge=1, le=3650, alias="duration")
    crew: Annotated[list[CrewMember], Len(min_length=1, max_length=12)]
    # crew: list[CrewMember] = Field(..., min_length=1, max_length=12)
    mission_status: str = Field(default="planned", alias="status")
    budget_millions: float = Field(..., ge=1.0, le=10000.0, alias="budget")

    @model_validator(mode="after")
    def mission_requirements(cls, model) -> SpaceMission:
        authority_check: bool = False
        experience_count = 0
        if model.mission_id.startswith("M") is False:
            raise PCE("[Incorrect Mission ID]:",
                      "The Observatory mission registry requires "
                      "that every mission ID needs to start "
                      "with \'M\'. Please change the mission ID and "
                      "re-submit this registry.")
        for member in model.crew:
            # if member.rank == Rank.COMMANDER or member.rank == Rank.CAPTAIN:
            if member.rank in [Rank.COMMANDER, Rank.CAPTAIN]:
                authority_check = True
        if authority_check is False:
            raise PCE("[Insufficient credentials]:",
                      "For safety reasons, the Observatory "
                      "requires at least one crew member with the "
                      "rank status of Commander or Captain")
        for member in model.crew:
            if member.is_active is False:
                raise PCE("[Inactive crew member]:",
                          "For safety reasons, the Observatory "
                          "requires that all crew member assigned to "
                          "the mission to be active members.")
        if model.duration_days > 365:
            for member in model.crew:
                if member.years_experience >= 5:
                    experience_count += 1
        if (experience_count / len(model.crew)) * 100 < 50:
            raise PCE("[Insuficient Long Mission Requirement]:",
                      "For safety reasons, the Observatory "
                      "requires, for mission with will take more than "
                      "1 year, that at least 50%% of the crew members have 5 "
                      "years of experience or more.")
        return model


if __name__ == "__main__":
    print("Space Mission Crew Validation")
    print("=========================================")
    print("Valid mission created:")
    crew_member_one = CrewMember(ID="243142",
                                 name="Sarah Connor",
                                 rank=Rank.COMMANDER, age=60,
                                 specialization="Mission Command",
                                 years_experience=10)
    crew_member_two = CrewMember(ID="243143",
                                 name="John Smith",
                                 rank=Rank.LIEUTENANT,
                                 age=55, specialization="Navigation",
                                 years_experience=7)
    crew_member_three = CrewMember(ID="243144",
                                   name="Alice Johnson",
                                   rank=Rank.OFFICER,
                                   age=54,
                                   specialization="Engeneering",
                                   years_experience=8)

    mars_space_mission = SpaceMission(ID="M2024_MARS",
                                      name="Mars Colony Establishment",
                                      destination="Mars",
                                      launch_date=date(2030, 9, 15),
                                      duration=900,
                                      crew=[
                                        crew_member_one,
                                        crew_member_two,
                                        crew_member_three
                                        ],
                                      status="pending aproval",
                                      budget=2500.0)
    print("Mission:", mars_space_mission.mission_name)
    print("ID:", mars_space_mission.mission_id)
    print("Destination:", mars_space_mission.destination)
    print(f"Duration: {mars_space_mission.duration_days} days")
    print(f"bugdet: ${mars_space_mission.duration_days}M")
    print(f"Crew Size: {len(mars_space_mission.crew)}")
    for member in mars_space_mission.crew:
        print(f"- {member.name} ({member.rank.name}) - "
              f"{member.specialization}")
    print("=========================================")
    print("Expected validation error:")
    try:
        crew_member_one = CrewMember(ID="243142",
                                     name="Sarah Connor",
                                     rank=Rank.COMMANDER, age=60,
                                     specialization="Mission Command",
                                     years_experience=10)
        crew_member_two = CrewMember(ID="243143",
                                     name="John Smith",
                                     rank=Rank.LIEUTENANT,
                                     age=55, specialization="Navigation",
                                     years_experience=7)
        crew_member_three = CrewMember(ID="243144",
                                       name="Alice Johnson",
                                       rank=Rank.OFFICER,
                                       age=54,
                                       specialization="Engeneering",
                                       years_experience=8)

        mars_space_mission = SpaceMission(ID="C2024_MARS",
                                          name="Mars Colony Establishment",
                                          destination="Mars",
                                          launch_date=date(2030, 9, 15),
                                          duration=900,
                                          crew=[
                                            crew_member_one,
                                            crew_member_two,
                                            crew_member_three
                                            ],
                                          status="pending aproval",
                                          budget=2500.0)
    except ValidationError as e:
        print(e.errors()[0]["type"], e.errors()[0]["msg"])
