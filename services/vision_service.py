import vertexai
from vertexai.generative_models import GenerativeModel, Part
from config import config
from models import ImageAnalysis, CulturalMarker
from utils import extract_json, retry_with_backoff
import json

# Initialize Vertex AI
vertexai.init(project=config.PROJECT_ID, location=config.LOCATION)

@retry_with_backoff(retries=3, backoff_in_seconds=2)
def analyze_image(image_path: str) -> ImageAnalysis:
    """
    Analyzes an image using Gemini Vision model (Vertex AI) to extract cultural elements.
    """
    model = GenerativeModel(config.VISION_MODEL)
    
    # Load image data
    with open(image_path, "rb") as f:
        image_data = f.read()
        
    image_part = Part.from_data(data=image_data, mime_type="image/jpeg")
    
    prompt = """
    Analyze this image to create a "Cultural Inventory". 
    Identify specific elements that carry cultural significance across these categories:
    1. **Symbolic Objects**: Artifacts, accessories, clothing, or items.
    2. **Gestural Language**: Posture, hand positions, facial expressions.
    3. **Environmental Context**: Architectural elements, natural features, spatial arrangements.
    4. **Color Symbolism**: Colors that might carry cultural weight.

    For each identified element, provide:
    - The Element Name
    - The Category (one of the above)
    - A visual description
    - The Source Function: What is its purpose or meaning in the source culture?
    
    Also extract:
    - Visual elements list
    - Text content (if any)
    - Dominant colors
    - Overall mood
    - Style
    - Camera Angle
    - Lighting
    - Composition
    
    Format the response as a valid JSON object matching this schema:
    {
        "visual_elements": ["..."],
        "cultural_markers": [
            {
                "element": "...",
                "category": "...",
                "description": "...",
                "source_function": "..."
            }
        ],
        "text_content": "...",
        "colors": ["..."],
        "overall_mood": "...",
        "style": "...",
        "camera_angle": "...",
        "lighting": "...",
        "composition": "..."
    }
    """
    
    response = model.generate_content(
        [image_part, prompt],
        generation_config={"response_mime_type": "application/json"}
    )
    
    try:
        data = extract_json(response.text)
        
        # Map JSON to Pydantic model
        cultural_markers = []
        for marker in data.get("cultural_markers", []):
            cultural_markers.append(CulturalMarker(
                element=marker.get("element", "Unknown"),
                category=marker.get("category", "Uncategorized"),
                description=marker.get("description", ""),
                source_function=marker.get("source_function", "")
            ))
            
        return ImageAnalysis(
            visual_elements=data.get("visual_elements", []),
            cultural_markers=cultural_markers,
            text_content="\n".join(data.get("text_content", [])) if isinstance(data.get("text_content"), list) else data.get("text_content"),
            colors=[c.get("color", str(c)) if isinstance(c, dict) else str(c) for c in (data.get("colors", {}).get("dominant_palette", []) if isinstance(data.get("colors"), dict) else data.get("colors", []))],
            overall_mood=data.get("overall_mood", "Neutral"),
            style=data.get("style", "Photorealistic"),
            camera_angle=data.get("camera_angle", "Eye-level"),
            lighting=data.get("lighting", "Natural"),
            composition=data.get("composition", "Balanced")
        )
    except Exception as e:
        print(f"Error in analysis: {e}")
        raise e
