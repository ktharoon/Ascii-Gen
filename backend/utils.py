import os
import base64
import re
from PIL import Image
from io import BytesIO

# Patterns for potentially dangerous content
# These are basic patterns - in production, consider using a proper content moderation service
SUSPICIOUS_PATTERNS = [
    # Script injection attempts
    r'<script[^>]*>.*?</script>',
    r'javascript:',
    r'on\w+\s*=',
    # SQL injection attempts
    r'(\bunion\b.*\bselect\b)|(\bselect\b.*\bunion\b)',
    r'\bdrop\s+table\b',
    r'\binsert\s+into\b',
    r'\bdelete\s+from\b',
    # Path traversal
    r'\.\./',
    r'\.\.\\',
    # Command injection
    r'[;&|`$()]',
]

# Compile patterns for efficiency
COMPILED_PATTERNS = [re.compile(pattern, re.IGNORECASE) for pattern in SUSPICIOUS_PATTERNS]


def validate_prompt(prompt):
    """
    Validate user prompt for safety and usability.

    Args:
        prompt: User input prompt string

    Returns:
        Tuple of (is_valid: bool, message: str)
    """
    if not prompt or not prompt.strip():
        return False, "Prompt cannot be empty"

    prompt = prompt.strip()

    # Basic length validation
    if len(prompt) > 500:
        return False, "Prompt is too long (maximum 500 characters)"

    if len(prompt) < 3:
        return False, "Prompt is too short (minimum 3 characters)"

    # Check for suspicious patterns
    for pattern in COMPILED_PATTERNS:
        if pattern.search(prompt):
            return False, "Prompt contains potentially unsafe content"

    # Check for excessive special characters (potential injection)
    special_char_ratio = len(re.findall(r'[^a-zA-Z0-9\s.,!?\-\'\"]', prompt)) / len(prompt)
    if special_char_ratio > 0.3:
        return False, "Prompt contains too many special characters"

    # Check for repeated characters (potential DoS)
    if re.search(r'(.)\1{10,}', prompt):
        return False, "Prompt contains excessive repeated characters"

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