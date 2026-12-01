import os
import requests
import base64
from io import BytesIO
from dotenv import load_dotenv
from utils import create_placeholder_image

# Load environment variables
load_dotenv()

def generate_image(prompt):
    """
    Generate image using Stable Diffusion XL via Replicate API
    """
    try:
        # Get API token from environment
        api_token = os.getenv('REPLICATE_API_TOKEN')
        if not api_token:
            raise ValueError("REPLICATE_API_TOKEN not found in environment variables")

        # Replicate API endpoint for Stable Diffusion XL
        url = "https://api.replicate.com/v1/predictions"

        # Model version for SDXL
        model_version = "stability-ai/sdxl:39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b"

        headers = {
            "Authorization": f"Token {api_token}",
            "Content-Type": "application/json"
        }

        data = {
            "version": model_version,
            "input": {
                "prompt": prompt,
                "width": 1024,
                "height": 1024,
                "num_outputs": 1,
                "scheduler": "K_EULER",
                "guidance_scale": 7.5,
                "num_inference_steps": 30
            }
        }

        # Start prediction
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        prediction = response.json()

        # Poll for completion
        get_url = prediction["urls"]["get"]

        while True:
            result_response = requests.get(get_url, headers=headers)
            result_response.raise_for_status()
            result = result_response.json()

            if result["status"] == "succeeded":
                # Get the image URL
                image_url = result["output"][0] if isinstance(result["output"], list) else result["output"]

                # Download the image
                img_response = requests.get(image_url)
                img_response.raise_for_status()
                return img_response.content

            elif result["status"] == "failed":
                raise Exception(f"Image generation failed: {result.get('error', 'Unknown error')}")

            # Still processing, wait a bit
            import time
            time.sleep(2)

    except Exception as e:
        print(f"Error generating image: {e}")
        # For development/testing, return a placeholder image
        # In production, you might want to re-raise or handle differently
        print("Falling back to placeholder image")
        return create_placeholder_image()

# Alternative: Hugging Face API integration using InferenceClient (auto provider selection)
def generate_image_hf(prompt):
    """
    Generate image using Hugging Face Inference API via InferenceClient
    Uses automatic provider selection based on HF token
    """
    try:
        from huggingface_hub import InferenceClient

        api_token = os.getenv('HF_API_TOKEN')
        if not api_token:
            raise ValueError("HF_API_TOKEN not found in environment variables")

        # Use InferenceClient with automatic provider selection
        # This will use the user's configured provider preferences from https://hf.co/settings/inference-providers
        client = InferenceClient(api_key=api_token)

        # Generate image with a model known to work well
        image = client.text_to_image(
            prompt,
            model="black-forest-labs/FLUX.1-schnell",  # This model works with the auto-selected provider
        )

        # Convert PIL image to bytes
        from io import BytesIO
        img_byte_arr = BytesIO()
        image.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()

        print(f"HF API successful, got {len(img_byte_arr)} bytes")
        return img_byte_arr

    except Exception as e:
        print(f"Error with Hugging Face API: {e}")
        return create_placeholder_image()


# NVIDIA NIM API integration for accessing Hugging Face models via NVIDIA's infrastructure
def generate_image_nim(prompt, api_key=None):
    """
    Generate image using NVIDIA NIM API to access Hugging Face models
    """
    try:
        # Get API key from parameter or environment
        if api_key is None:
            api_key = os.getenv('NIM_API_TOKEN')

        if not api_key:
            raise ValueError("NIM_API_TOKEN not found in environment variables or parameters")

        # NVIDIA NIM API endpoint for inference
        # Format: https://ai.api.nvidia.com/v1/<model-organization>/<model-name>/<task>
        # For accessing HF models via NIM, we use the repository path
        url = "https://ai.api.nvidia.com/v1/repositories/qwen/models/qwen-image-2512"

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        # Request payload for image generation
        data = {
            "prompt": prompt,
            "width": 1024,
            "height": 1024,
            "sampler": "HEUN",
            "steps": 20,
            "cfg_scale": 7.0,
            "seed": -1,  # Random seed
            "batch_size": 1
        }

        # Make the request to NVIDIA NIM API
        response = requests.post(url, json=data, headers=headers, timeout=30)
        response.raise_for_status()

        result = response.json()

        # Extract image from response
        # NVIDIA NIM API responses may vary - checking common formats
        if isinstance(result, dict):
            # Check if image is provided as base64
            if 'image' in result and isinstance(result['image'], str):
                # Handle base64 encoded image
                import base64
                image_data = base64.b64decode(result['image'])
                return image_data
            elif 'images' in result and isinstance(result['images'], list) and len(result['images']) > 0:
                # Handle list of images
                import base64
                image_data = base64.b64decode(result['images'][0])
                return image_data
            elif 'output' in result:
                # Handle output format
                output = result['output']
                if isinstance(output, str):
                    import base64
                    image_data = base64.b64decode(output)
                    return image_data
                elif isinstance(output, list) and len(output) > 0:
                    import base64
                    image_data = base64.b64decode(output[0])
                    return image_data

        # If we can't parse the image from the response, raise an error
        raise Exception("Unable to extract image from NVIDIA NIM API response")

    except Exception as e:
        print(f"Error generating image with NVIDIA NIM API: {e}")
        # Fallback to placeholder image
        return create_placeholder_image()