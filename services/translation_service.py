import vertexai
from vertexai.generative_models import GenerativeModel
from config import config
from models import ImageAnalysis, TranslationResult, CulturalTranslation
from utils import extract_json, retry_with_backoff
import json

# Initialize Vertex AI (idempotent)
vertexai.init(project=config.PROJECT_ID, location=config.LOCATION)

@retry_with_backoff(retries=3, backoff_in_seconds=2)
def adapt_culture(analysis: ImageAnalysis, target_culture: str) -> TranslationResult:
    """
    Adapts the analyzed content to the target culture using Gemini (Vertex AI).
    """
    model = GenerativeModel(config.TRANSLATION_MODEL)
    
    prompt = f"""
    You are a cross-cultural consultant. Your task is to create a "Cultural Translation Map" to adapt an image from its source context to the target culture: {target_culture}.
    
    Input Cultural Inventory (Source):
    {analysis.model_dump_json()}
    
    For each item in the cultural_markers inventory (Objects, Gestures, Environment, Colors):
    1. **Source Element**: The original element.
    2. **Source Function**: Its purpose or meaning in the source culture.
    3. **Translation Decision**: How to map this to the target culture? 
       - Map to a target culture equivalent (e.g., "Red cord bracelet" -> "Christian medal").
       - OR remove if no equivalent exists.
       - OR keep if it's universally understood or essential.
    4. **Visual Directive**: Specific instructions for the image generator. 
       - "Replace [Source] with [Target]..."
       - "Modify [Gesture] to [Target Gesture]..."
       - "Adjust [Environment] to..."
       
    Also translate any text content found in the image to the language of {target_culture}.
    
    Provide a JSON response with:
    - original_text: (from input)
    - translated_text: (translated)
    - cultural_translation_map: List of objects with 'source_element', 'source_function', 'translation_decision', 'visual_directive'.
    """
    
    response = model.generate_content(
        prompt,
        generation_config={"response_mime_type": "application/json"}
    )
    
    try:
        data = extract_json(response.text)
        
        translation_map = []
        for item in data.get("cultural_translation_map", []):
            translation_map.append(CulturalTranslation(
                source_element=item.get("source_element", "Unknown"),
                source_function=item.get("source_function", ""),
                translation_decision=item.get("translation_decision", ""),
                visual_directive=item.get("visual_directive", "")
            ))
            
        return TranslationResult(
            original_text=analysis.text_content,
            translated_text=data.get("translated_text", {}).get("text_content", "") if isinstance(data.get("translated_text"), dict) else data.get("translated_text"),
            cultural_translation_map=translation_map
        )
    except Exception as e:
        print(f"Error in adaptation: {e}")
        raise e
