"""Data models for agents."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AgentConfig(BaseModel):
    """Configuration for an AI agent's LLM provider."""

    provider: str = Field(..., description="LLM provider (openai, anthropic, google, xai)")
    model_name: str = Field(..., description="Model name within the provider")
    settings: Optional[Dict[str, Any]] = Field(
        default=None, description="Model-specific settings (temperature, max_tokens, etc.)"
    )
    api_key_env_var: Optional[str] = Field(
        default=None, description="Environment variable name for API key"
    )
    base_url: Optional[str] = Field(
        default=None, description="Custom base URL for API (e.g., for XAI)"
    )


class Agent(BaseModel):
    """Agent model representing an AI agent in the system."""

    model_config = ConfigDict(
        json_encoders={datetime: lambda v: v.isoformat(), UUID: lambda v: str(v)}
    )

    id: UUID
    org: str
    name: str
    system_prompt: str
    tools: List[str]
    config: AgentConfig
    created_at: datetime
    updated_at: datetime
