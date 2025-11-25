from enum import Enum
from typing import Optional
from fastapi import Form, HTTPException
from pydantic import BaseModel, Field, field_validator

class SonicModels(str, Enum):
    model_3_5 = 'sonic-v3-5'
    model_4 = 'sonic-v4'
    
class SonicCreateRequest(BaseModel):
    custom_mode: bool = Field(..., description="Switch between lyrics vs. description mode")
    lyrics: str | None = Field(
        None, description="Full lyrics (required if custom_mode=True)"
    )
    description_prompt: str | None = Field(
        None, description="High-level description (required if custom_mode=False)"
    )
    title: str | None = Field(None, max_length=120)
    tags: str | None = Field(None, max_length=200)
    negative_tags: str | None = Field(None, max_length=200)
    make_instrumental: bool | None = False
    model: SonicModels = Field(SonicModels.model_4, description="Model version")

    # ── mutual-exclusion / requirement guards ─────────────────────────────
    @field_validator("lyrics", mode="before")
    @classmethod
    def _lyrics_required(cls, v, values):
        if values.data.get("custom_mode") and not v:
            raise HTTPException(status_code = 400, detail="lyrics is required when custom_mode is true")
        return v

    @field_validator("description_prompt", mode="before")
    @classmethod
    def _desc_required(cls, v, values):
        if not values.data.get("custom_mode") and not v:
            raise HTTPException(status_code = 400, detail="description_prompt is required when custom_mode is false")
        return v
    
    @classmethod
    def as_form(
        cls,
        custom_mode: bool = Form(...),
        lyrics: Optional[str] = Form(None),
        description_prompt: Optional[str] = Form(None),
        title: Optional[str] = Form(None),
        tags: Optional[str] = Form(None),
        negative_tags: Optional[str] = Form(None),
        make_instrumental: bool = Form(False),
        model: SonicModels = Form(SonicModels.model_4),
    ) -> "SonicCreateRequest":
        return cls(
            custom_mode=custom_mode,
            lyrics=lyrics,
            description_prompt=description_prompt,
            title=title,
            tags=tags,
            negative_tags=negative_tags,
            make_instrumental=make_instrumental,
            model=model,
        )
        
        
        
class SonicExtendRequest(BaseModel):
    custom_mode: bool = Field(
        True,
        description="Must be true for extend_music"
    )
    prompt: str = Field(
        ...,
        description="Lyrics or description prompt (required if custom_mode=True)"
    )
    continue_clip_id: str = Field(
        ...,
        description="Original task_id or clip ID to extend"
    )
    continue_at: int = Field(
        ...,
        ge=0,
        description="Second in the audio at which to start extension"
    )
    title: Optional[str] = Field(None, max_length=120)
    tags: Optional[str] = Field(None, max_length=200)
    negative_tags: Optional[str] = Field(None, max_length=200)
    
    model: SonicModels = Field(
        SonicModels.model_4,
        description="Model version"
    )

    # ── validators ─────────────────────────────────────────────────────────
    @field_validator("custom_mode", mode="before")
    @classmethod
    def _ensure_custom_mode(cls, v):
        if v is not True:
            raise HTTPException(
                status_code=400,
                detail="custom_mode must be true for extend_music"
            )
        return v

    # ── support reading from form data ─────────────────────────────────────
    @classmethod
    def as_form(
        cls,
        custom_mode: bool = Form(True),
        prompt: str = Form(...),
        continue_clip_id: str = Form(...),
        continue_at: int = Form(...),
        title: Optional[str] = Form(None),
        tags: Optional[str] = Form(None),
        negative_tags: Optional[str] = Form(None),
        model: SonicModels = Form(SonicModels.model_4),
    ) -> "SonicExtendRequest":
        return cls(
            custom_mode=custom_mode,
            prompt=prompt,
            continue_clip_id=continue_clip_id,
            continue_at=continue_at,
            title=title,
            tags=tags,
            negative_tags=negative_tags,
            model=model,
        )
        
        
class SonicConcatRequest(BaseModel):
    continue_clip_id: str = Field(
        ...,
        description="Original task_id or clip ID to extend"
    )
    @classmethod
    def as_form(
        cls,
        continue_clip_id: str = Form(...),
    ) -> "SonicExtendRequest":
        return cls(
            continue_clip_id=continue_clip_id,
        )