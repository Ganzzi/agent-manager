"""Data models for dependencies."""

from datetime import datetime
from typing import Dict, Any, Literal, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


DependencyType = Literal["task", "checklist", "data", "template", "workflow"]


class Dependency(BaseModel):
    """Dependency model representing a text-based resource for agents."""

    model_config = ConfigDict(
        json_encoders={datetime: lambda v: v.isoformat(), UUID: lambda v: str(v)}
    )

    id: UUID
    org: str
    name: str
    type: DependencyType
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[datetime] = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = Field(default_factory=datetime.now)
