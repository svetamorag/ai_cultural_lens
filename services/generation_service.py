from google import genai
from google.genai import types
from config import config
from models import GenerationResult, TranslationResult, ImageAnalysis
import os
from datetime import datetime
import base64
from utils import retry_with_backoff

@retry_with_backoff(retries=3, backoff_in_seconds=5)
def generate_localized_image(analysis: ImageAnalysis, translation: TranslationResult, target_culture: str, original_image_path: str, additional_prompt: str = None) -> GenerationResult:
    """
    Generates a new image based on the adapted cultural elements using Gemini 2.5 Flash Image.
    """
    # Initialize Client
    client = genai.Client(
        vertexai=True,
        project=config.PROJECT_ID,
        location=config.LOCATION
    )

    # Construct a prompt based on the new "Cultural Mapping" principles
    prompt_parts = [
        f"Generate a {target_culture} version of this image.",
        f"Style: {analysis.style}.",
        f"Mood: {analysis.overall_mood}.",
        f"Composition: {analysis.composition}.",
        f"Lighting: {analysis.lighting}.",
        f"Camera Angle: {analysis.camera_angle}.",
        "\nCRITICAL CULTURAL ADAPTATIONS:"
    ]
    
    for item in translation.cultural_translation_map:
        prompt_parts.append(f"- {item.visual_directive} ({item.translation_decision})")
        
    if translation.translated_text:
        prompt_parts.append(f"\nText to include (in {target_culture} language): {translation.translated_text}")
        
    if additional_prompt:
        prompt_parts.append(f"Additional Instructions and context: {additional_prompt}")

    prompt_parts.append("Include only text in the target language. Avoid to include text in original language.")
    
    final_prompt = " ".join(prompt_parts)
    
    # Load original image
    with open(original_image_path, "rb") as f:
        image_bytes = f.read()
        
    try:
        # Configure generation
        generate_content_config = types.GenerateContentConfig(
            temperature = 1,
            top_p = 0.95,
            max_output_tokens = 8192,
            response_modalities = ["IMAGE"], # Requesting IMAGE only
            safety_settings = [types.SafetySetting(
                category="HARM_CATEGORY_HATE_SPEECH",
                threshold="OFF"
            ),types.SafetySetting(
                category="HARM_CATEGORY_DANGEROUS_CONTENT",
                threshold="OFF"
            ),types.SafetySetting(
                category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                threshold="OFF"
            ),types.SafetySetting(
                category="HARM_CATEGORY_HARASSMENT",
                threshold="OFF"
            )],
        )

        # Generate content
        response = client.models.generate_content(
            model = config.IMAGE_MODEL,
            contents = [types.Content(role="user", parts=[
                types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                types.Part.from_text(text=final_prompt)
            ])],
            config = generate_content_config,
        )
        
        # Extract Image
        image_data = None
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    image_data = part.inline_data.data
                    break
        
        if not image_data:
             raise ValueError("No image data found in response")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"localized_{timestamp}.png"
        output_path = os.path.join(config.OUTPUT_DIR, filename)
        
        if not os.path.exists(config.OUTPUT_DIR):
            os.makedirs(config.OUTPUT_DIR)
            
        with open(output_path, "wb") as f:
            f.write(image_data)

        return GenerationResult(
            generated_image_path=output_path,
            generation_prompt_used=final_prompt
        )

    except Exception as e:
        print(f"Error in generation: {e}")
        raise e
