from enum import StrEnum

from sqlalchemy import Enum


class ProjectType(StrEnum):
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    HOSPITALITY = "hospitality"
    INSTITUTIONAL = "institutional"
    HEALTHCARE = "healthcare"
    INDUSTRIAL = "industrial"


class InquiryStatus(StrEnum):
    NEW = "new"
    REPLIED = "replied"
    PROPOSAL_SENT = "proposal_sent"
    DECLINED = "declined"


class Sender(StrEnum):
    CLIENT = "client"
    STUDIO = "studio"


def enum_values(cls: type[StrEnum]) -> list[str]:
    return [item.value for item in cls]


project_type_enum = Enum(ProjectType, name="project_type", values_callable=enum_values)
