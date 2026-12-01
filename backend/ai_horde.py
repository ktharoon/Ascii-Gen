import os
import requests
import time
from dotenv import load_dotenv
from utils import create_placeholder_image

# Load environment variables
load_dotenv()

def generate_image_aihorde(prompt):
    """
    Generate image using AI Horde API
    """
    try:
        # Get API key from environment
        api_key = os.getenv('AI_HORDE_API_KEY')
        if not api_key:
            raise ValueError("AI_HORDE_API_KEY not found in environment variables")

        # AI Horde API endpoint for async image generation
        url = "https://stablehorde.net/api/v2/generate/async"

        headers = {
            "apikey": api_key,
            "Content-Type": "application/json"
        }

        # Payload for image generation
        data = {
            "prompt": prompt,
            "model": "stable-diffusion",
            "width": 512,
            "height": 512,
            "steps": 20,
            "cfg_scale": 7.5,
            "r2": True  # Return direct image URL instead of base64
        }

        # Submit generation request
        response = requests.post(url, json=data, headers=headers)
        if response.status_code != 200:
            print(f"AI Horde API error: {response.status_code} - {response.text}")
        response.raise_for_status()
        result = response.json()

        # Get the generation ID
        generation_id = result.get("id")
        if not generation_id:
            raise Exception("No generation ID returned from AI Horde API")

        # Poll for completion
        check_url = f"https://stablehorde.net/api/v2/generate/check/{generation_id}"

        # Wait for generation to complete (max 2 minutes)
        max_attempts = 30
        attempt = 0

        while attempt < max_attempts:
            result_response = requests.get(check_url, headers=headers)
            if result_response.status_code != 200:
                print(f"AI Horde check error: {result_response.status_code} - {result_response.text}")
            result_response.raise_for_status()
            result = result_response.json()

            if result.get("done", False):
                # Generation is complete
                # Try to find image URL in various possible keys
                img_url = None
                if 'img' in result and isinstance(result['img'], str):
                    img_url = result['img']
                elif 'image' in result and isinstance(result['image'], str):
                    img_url = result['image']
                elif 'generations' in result and isinstance(result['generations'], list) and len(result['generations']) > 0:
                    gen = result['generations'][0]
                    if isinstance(gen, dict) and 'img' in gen:
                        img_url = gen['img']
                elif 'images' in result and isinstance(result['images'], list) and len(result['images']) > 0:
                    img = result['images'][0]
                    if isinstance(img, dict) and 'url' in img:
                        img_url = img['url']
                    elif isinstance(img, str):
                        img_url = img
                if img_url:
                    # Download the image
                    img_response = requests.get(img_url)
                    img_response.raise_for_status()
                    return img_response.content
                else:
                    raise Exception("No image URL found in AI Horde API response")

            # Still processing, wait a bit
            time.sleep(4)
            attempt += 1

        # Timeout
        raise Exception("AI Horde API generation timed out")

    except Exception as e:
        print(f"Error generating image with AI Horde: {e}")
        # For development/testing, return a placeholder image
        print("Falling back to placeholder image")
        return create_placeholder_image()