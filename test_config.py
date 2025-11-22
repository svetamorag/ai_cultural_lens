from google.genai import types

try:
    print(f"GenerateContentConfig exists: {hasattr(types, 'GenerateContentConfig')}")
    
    config = types.GenerateContentConfig(
        image_config={"aspect_ratio": "1:1"}
    )
    print("Successfully created GenerateContentConfig with dict image_config")
    print(config)
except Exception as e:
    print(f"Error: {e}")

try:
    # Check if ImageConfig is available under a different name or path?
    # Or maybe it's just not exposed in types directly in this version?
    pass
except Exception as e:
    pass
