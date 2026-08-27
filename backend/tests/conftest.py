import os

os.environ.pop("QWEN_API_KEY", None)
os.environ.pop("GEMINI_API_KEY", None)
os.environ["AI_PROVIDER"] = "rules"
