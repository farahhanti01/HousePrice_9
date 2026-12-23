from pydantic import BaseModel, ConfigDict, Field, field_validator

TRAINED_NEIGHBORHOODS = frozenset(
    {
        "Ain Sebaa",
        "Centre",
        "Maarif",
        "Sidi Maarouf",
    }
)


class HouseFeatures(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, str_strip_whitespace=True)

    area_m2: float | None = Field(default=None, gt=0)
    bedrooms: int | None = Field(default=None, ge=0, le=20)
    bathrooms: int | None = Field(default=None, ge=0, le=20)
    age_years: float | None = Field(default=None, ge=0, le=200)
    distance_center_km: float | None = Field(default=None, ge=0)
    neighborhood: str | None = Field(default=None, min_length=1)

    @field_validator("neighborhood")
    @classmethod
    def validate_trained_neighborhood(cls, value: str | None) -> str | None:
        if value is not None and value not in TRAINED_NEIGHBORHOODS:
            raise ValueError("Le quartier ne figure pas dans les categories apprises")
        return value
