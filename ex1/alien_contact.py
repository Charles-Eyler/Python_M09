from enum import Enum
from pydantic import BaseModel, Field, model_validator
from pydantic import ValidationError
from pydantic_core import PydanticCustomError as PCE
from datetime import date


class ContactType(str, Enum):
    radio = "radio"
    visual = "visual"
    physical = "physical"
    telepathic = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(..., min_length=5, max_length=15, alias="ID")
    timestamp: date = Field(alias="Date")
    location: str = Field(..., min_length=3, max_length=100, alias="Loc")
    contact_type: ContactType = Field(..., alias="Type")
    signal_strength: float = Field(..., ge=0.0, le=10.0, alias="Signal")
    durantion_minutes: int = Field(..., ge=1,  le=1440, alias="Duration")
    witness_count: int = Field(..., ge=1, le=100, alias="Witnesses")
    message_recieved: str | None = Field(default=None, max_length=500,
                                         alias="Message")
    is_verified: bool = False

    @model_validator(mode='after')
    def restrictions(cls, model) -> AlienContact:
        print(model.contact_id.startswith("AC"))
        if model.contact_id.startswith("AC") is False:
            raise PCE("[Incorrect registry format]:",
                      "The observatory registry of alien "
                      "contacts required that all contact "
                      "types ID start with \'AC\'. "
                      "Please re-submit "
                      "your report with this format.")
        if model.contact_type == "physical":
            if model.is_verified is False:
                raise PCE("[Not verified]:",
                          "The observatory standards state "
                          "that all physical contacts need to "
                          "be verified to minimize the spread of "
                          "false reports.")
        if model.contact_type == "telepathic":
            if model.witness_count < 3:
                raise PCE("[Not enough witnesses]",
                          f"The observatory standards state that "
                          f"\'{model.contact_type}\' require at "
                          "least 3 witness to be considered a "
                          "valid contact report.")
        if model.signal_strength > 7.0:
            if model.message_recieved is None:
                raise PCE("[Message requires]:",
                          "This is a strong signal!!! By the "
                          "observatory standards "
                          "strong signals should "
                          "in include a revcieved "
                          "message for record "
                          "keeping.")
        return model


if __name__ == "__main__":
    print("Alien Contact Log Validation")
    print("======================================")
    print("Valid contact report:")
    radio_contact = AlienContact(ID="AC_2024_001",
                                 Date=date(2026, 7, 12),
                                 Loc="Area 51, Nevada",
                                 Type=ContactType.radio,
                                 Signal=8.5,
                                 Duration=45,
                                 Witnesses=5,
                                 Message="Greetings from Zeta Reticuli")
    print(f"ID: {radio_contact.contact_id}")
    print(f"Type: {radio_contact.contact_type}")
    print(f"Location: {radio_contact.location}")
    print(f"Signal: {radio_contact.signal_strength}/10")
    print(f"Durantion: {radio_contact} minutes")
    print(f"Witnesses: {radio_contact.witness_count}")
    print(f"Message: \'{radio_contact.message_recieved}\'")
    print("======================================")
    print("Expected validation error:")
    try:
        false_contact = AlienContact(ID="AC_2024_001",
                                     Date=date(2026, 7, 12),
                                     Loc="Area 51, Nevada",
                                     Type=ContactType.radio,
                                     Signal=8.5,
                                     Duration=45,
                                     Witnesses=5)
    except ValidationError as e:
        print(e.errors()[0]["type"], e.errors()[0]["msg"])
