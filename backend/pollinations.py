import os
import requests
from io import BytesIO
from utils import create_placeholder_image

def generate_image_pollinations(prompt):
    """
    Generate image using Pollinations AI API (free)
    """
    try:
        # URL encode the prompt for safe transmission
        import urllib.parse
        encoded_prompt = urllib.parse.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"

        # Add parameters for better quality
        url += "?width=1024&height=1024&nologo=true&private=false&model=flux"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        # Check if we got an image
        if len(response.content) > 0:
            return response.content
        else:
            raise Exception("Empty response from Pollinations API")

    except Exception as e:
        print(f"Error generating image with Pollinations: {e}")
        # Fallback to placeholder
        return create_placeholder_image()

