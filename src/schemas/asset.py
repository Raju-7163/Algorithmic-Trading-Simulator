from pydantic import BaseModel, ConfigDict, Field


class AssetCreate(BaseModel):
    symbol: str
    name: str
    asset_type: str


class AssetUpdate(BaseModel):
    name: str | None = None
    asset_type: str | None = None


class AssetResponse(BaseModel):
    id: int
    symbol: str
    name: str
    asset_type: str

    model_config = ConfigDict(from_attributes=True)