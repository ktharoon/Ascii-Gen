import os
import base64
from PIL import Image
from io import BytesIO

def validate_prompt(prompt):
    """
    Validate user prompt for basic safety and usability
    """
    if not prompt or not prompt.strip():
        return False, "Prompt cannot be empty"

    prompt = prompt.strip()

    # Basic length validation
    if len(prompt) > 500:
        return False, "Prompt is too long (maximum 500 characters)"

    if len(prompt) < 3:
        return False, "Prompt is too short (minimum 3 characters)"

    # Basic inappropriate content filtering (can be expanded)
    forbidden_words = [
        # Add basic filtering if needed for your use case
        # This is intentionally left minimal - consider using a proper content moderation service
    ]

    for word in forbidden_words:
        if word.lower() in prompt.lower():
            return False, "Prompt contains inappropriate content"

    return True, "Valid prompt"

def encode_image_to_base64(image_bytes):
    """
    Convert image bytes to base64 string for embedding in HTML/CSS
    """
    return base64.b64encode(image_bytes).decode('utf-8')

def decode_base64_to_image(base64_string):
    """
    Convert base64 string back to image bytes
    """
    try:
        # Handle data URL format if present
        if base64_string.startswith('data:image'):
            base64_string = base64_string.split(',')[1]

        image_bytes = base64.b64decode(base64_string)
        return image_bytes
    except Exception as e:
        raise Exception(f"Error decoding base64 image: {str(e)}")

def save_image_locally(image_bytes, filename):
    """
    Save image bytes to local file system
    """
    try:
        image = Image.open(BytesIO(image_bytes))
        image.save(filename)
        return True
    except Exception as e:
        print(f"Error saving image: {e}")
        return False

def create_thumbnail(image_bytes, max_size=(300, 300)):
    """
    Create a thumbnail of the image for preview purposes
    """
    try:
        image = Image.open(BytesIO(image_bytes))
        image.thumbnail(max_size, Image.Resampling.LANCZOS)

        # Convert to bytes
        img_byte_arr = BytesIO()
        image.save(img_byte_arr, format='PNG')
        return img_byte_arr.getvalue()
    except Exception as e:
        print(f"Error creating thumbnail: {e}")
        return image_bytes

def get_image_info(image_bytes):
    """
    Get basic information about an image
    """
    try:
        image = Image.open(BytesIO(image_bytes))
        return {
            'format': image.format,
            'mode': image.mode,
            'size': image.size,
            'width': image.width,
            'height': image.height
        }
    except Exception as e:
        return {
            'error': str(e)
        }


def create_placeholder_image():
    """Create a simple placeholder image for testing when API is not available"""
    from PIL import Image, ImageDraw, ImageFont
    from io import BytesIO

    # Create a simple gradient image with text
    width, height = 512, 512
    image = Image.new('RGB', (width, height), color='lightblue')
    draw = ImageDraw.Draw(image)

    # Draw some simple shapes
    draw.rectangle([100, 100, 412, 412], outline='darkblue', width=5)
    draw.ellipse([150, 150, 362, 362], fill='lightgreen', outline='darkgreen', width=3)
    draw.text((width//2-50, height//2-10), "PLACEHOLDER\nIMAGE", fill='black', align='center')

    # Convert to bytes
    img_byte_arr = BytesIO()
    image.save(img_byte_arr, format='PNG')
    img_byte_arr = img_byte_arr.getvalue()

    return img_byte_arr