from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

class CulturalMarker(BaseModel):
    element: str
    category: str  # "Symbolic Object", "Gestural Language", "Environmental Context", "Color Symbolism"
    description: str
    source_function: str

class CulturalTranslation(BaseModel):
    source_element: str
    source_function: str
    translation_decision: str
    visual_directive: str

class ImageAnalysis(BaseModel):
    visual_elements: List[str]
    cultural_markers: List[CulturalMarker]
    text_content: Optional[str] = None
    colors: List[str]
    overall_mood: str
    style: Optional[str] = None
    camera_angle: Optional[str] = None
    lighting: Optional[str] = None
    composition: Optional[str] = None

class TranslationResult(BaseModel):
    original_text: Optional[str]
    translated_text: Optional[str]
    cultural_translation_map: List[CulturalTranslation]

class GenerationResult(BaseModel):
    generated_image_path: str
    generation_prompt_used: str

class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class JobResult(BaseModel):
    job_id: str
    status: JobStatus
    analysis: Optional[ImageAnalysis] = None
    translation: Optional[TranslationResult] = None
    generation: Optional[GenerationResult] = None
    error_message: Optional[str] = None
