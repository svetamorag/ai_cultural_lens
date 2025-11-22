from google.genai import types
print(dir(types))
try:
    print(types.ImageConfig)
except AttributeError:
    print("types.ImageConfig not found")
