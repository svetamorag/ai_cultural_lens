from google.genai import types

try:
    print("Fields of GenerateContentConfig:")
    for field in types.GenerateContentConfig.model_fields:
        print(field)
except Exception as e:
    print(f"Error inspecting fields: {e}")
    # Fallback: print dir
    print(dir(types.GenerateContentConfig))
