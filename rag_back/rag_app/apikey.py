import os

# ZhipuAI API Key - set via environment variable ZHIPU_API_KEY
# If not set, falls back to empty string (won't work)
ZHIPU_API_KEY = os.environ.get("ZHIPU_API_KEY", "")
