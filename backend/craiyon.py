import os
import requests
import json
from io import BytesIO
from PIL import Image
import base64
from utils import create_placeholder_image

def generate_image_craiyon(prompt):
    """
    Generate image using Craiyon API (free)
    """
    try:
        url = "https://api.craiyon.com/v3"
        data = {
            "prompt": prompt
        }
        response = requests.post(url, json=data)
        response.raise_for_status()
        result = response.json()

        # Craiyon returns a list of base64 images
        if 'images' in result and len(result['images']) > 0:
            # Take the first image
            image_base64 = result['images'][0]
            # Decode base64 to bytes
            image_bytes = base64.b64decode(image_base64)
            return image_bytes
        else:
            raise Exception("No images returned from Craiyon API")

    except Exception as e:
        print(f"Error generating image with Craiyon: {e}")
        # Fallback to placeholder
        return create_placeholder_image()

