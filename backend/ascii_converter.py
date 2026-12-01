from PIL import Image, ImageEnhance, ImageOps
import numpy as np
import base64
from io import BytesIO

# ASCII character sets ordered from darkest to lightest
ASCII_SETS = {
    'standard': "@%#*+=-:. ",
    'dense': "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\"^`'. ",
    'blocks': "█▓▒░ ",
    'custom': ""  # Will be filled by user input
}

def image_to_ascii(image_bytes, params):
    """
    Convert image bytes to ASCII art with adjustable parameters

    Args:
        image_bytes: Raw image data (bytes)
        params: Dictionary containing adjustment parameters:
            - character_set: 'standard', 'dense', 'blocks', or 'custom'
            - contrast: float (0-300, default 100)
            - brightness: float (0-300, default 100)
            - detail_level: int (width in characters, default 80)
            - transparent_background: bool
            - invert_colors: bool
            - preserve_color: bool
            - custom_chars: string (if character_set is 'custom')
            - density_bias: float (0.2-3.0, default 1.0) - controls density of ASCII output
            - gamma: float (0.5-2.0, default 1.0) - gamma correction
            - sharpness: float (0.0-2.0, default 1.0) - sharpness enhancement
            - height_scale: float (0.5-2.0, default 1.0) - vertical scaling
            - pixelate: int (0-20, default 0) - pixelation size (0 = no pixelation)

    Returns:
        str: ASCII art representation of the image (plain text or HTML if preserve_color is true)
    """
    try:
        # Load image from bytes
        image = Image.open(BytesIO(image_bytes))

        # Convert to RGBA to handle transparency properly
        if image.mode != 'RGBA':
            image = image.convert('RGBA')

        # Handle transparent background if requested
        if params.get('transparent_background', False):
            image = remove_background(image)

        # Convert to grayscale for luminance calculation
        gray_image = ImageOps.grayscale(image)

        # Apply brightness and contrast adjustments
        if params.get('brightness', 100) != 100:
            enhancer = ImageEnhance.Brightness(gray_image)
            gray_image = enhancer.enhance(params['brightness'] / 100.0)

        if params.get('contrast', 100) != 100:
            enhancer = ImageEnhance.Contrast(gray_image)
            gray_image = enhancer.enhance(params['contrast'] / 100.0)

        # Apply gamma correction
        if params.get('gamma', 1.0) != 1.0:
            gamma = params['gamma']
            # Create lookup table for gamma correction
            lookup_table = np.array([((i / 255.0) ** gamma) * 255 for i in np.arange(0, 256)]).astype("uint8")
            gray_image = gray_image.point(lookup_table)

        # Apply sharpness adjustment
        if params.get('sharpness', 1.0) != 1.0:
            enhancer = ImageEnhance.Sharpness(gray_image)
            gray_image = enhancer.enhance(params['sharpness'])

        # Apply height scaling
        height_scale = params.get('height_scale', 1.0)
        if height_scale != 1.0:
            # We'll adjust the target height calculation later
            pass  # Will be handled in dimension calculation

        # Apply pixelation
        pixelate_size = params.get('pixelate', 0)
        if pixelate_size > 0:
            # Pixelate by resizing down and back up
            width, height = gray_image.size
            # Calculate new small size
            small_width = max(1, width // pixelate_size)
            small_height = max(1, height // pixelate_size)
            # Resize down and back up using nearest neighbor for pixelated effect
            gray_image = gray_image.resize((small_width, small_height), Image.Resampling.NEAREST)
            gray_image = gray_image.resize((width, height), Image.Resampling.NEAREST)

        # Handle color preservation if requested
        if params.get('preserve_color', False) and not params.get('invert_colors', False):
            # For color preservation, we'll work with the original color image
            # but still use grayscale for character selection
            color_image = image.convert('RGB')
        else:
            color_image = None

        # Invert colors if requested
        if params.get('invert_colors', False):
            gray_image = ImageOps.invert(gray_image)
            if color_image:
                color_image = ImageOps.invert(color_image)

        # Calculate new dimensions based on detail level
        # Account for character aspect ratio ( characters are taller than wide)
        original_width, original_height = gray_image.size
        aspect_ratio = original_height / original_width

        # Target width in characters
        target_width = params.get('detail_level', 80)
        # Target height adjusted for character aspect ratio and height scale
        height_scale = params.get('height_scale', 1.0)
        target_height = int(target_width * aspect_ratio * 0.55 * height_scale)  # 0.55 adjustment for better visual proportion

        # Resize image
        resized_image = gray_image.resize((target_width, target_height), Image.Resampling.LANCZOS)

        # Prepare color image if preserving color
        color_image = None
        if params.get('preserve_color', False) and not params.get('invert_colors', False):
            color_image = image.convert('RGB')
            # Resize color image to match ASCII dimensions
            color_image = color_image.resize((target_width, target_height), Image.Resampling.LANCZOS)

        # Get pixel data
        pixels = np.array(resized_image)
        color_pixels = np.array(color_image) if color_image is not None else None

        # Select character set
        char_set = params.get('character_set', 'standard')
        custom_chars = params.get('custom_chars', '')

        if char_set == 'custom' and custom_chars:
            ascii_chars = custom_chars
        else:
            ascii_chars = ASCII_SETS.get(char_set, ASCII_SETS['standard'])

        # Ensure we have characters to work with
        if not ascii_chars:
            ascii_chars = ASCII_SETS['standard']

        # Map pixel values to ASCII characters
        ascii_art = []

        # Get density bias parameter (default 1.0)
        density_bias = params.get('density_bias', 1.0)
        # Ensure density_bias is in a reasonable range to avoid extreme values
        density_bias = max(0.2, min(3.0, density_bias))

        preserve_color = params.get('preserve_color', False) and not params.get('invert_colors', False)

        for y in range(target_height):
            line = ""
            for x in range(target_width):
                # Get pixel brightness (0-255)
                pixel_value = pixels[y, x]

                # Normalize pixel value to 0-1 range
                normalized_value = pixel_value / 255.0

                # Apply density bias using gamma correction
                # Values < 1.0 make output denser (more dark characters)
                # Values > 1.0 make output less dense (more light characters)
                biased_value = normalized_value ** (1.0 / density_bias)

                # Map to character index
                char_index = int(biased_value * (len(ascii_chars) - 1))
                char_index = max(0, min(char_index, len(ascii_chars) - 1))  # Clamp to valid range

                # Get the character
                char = ascii_chars[char_index]

                # If preserving color, add color information
                if preserve_color and color_pixels is not None:
                    # Get color values (RGB)
                    r, g, b = color_pixels[y, x]
                    # Create HTML span with color
                    line += f'<span style="color: rgb({r},{g},{b})">{char}</span>'
                else:
                    line += char

            ascii_art.append(line)

        # Join lines with newline characters
        result = "\n".join(ascii_art)

        return result

    except Exception as e:
        raise Exception(f"Error converting image to ASCII: {str(e)}")

def remove_background(image):
    """
    Attempt to remove background from image (simple implementation)
    For better results, you might want to use rembg or similar specialized libraries
    """
    # Convert to RGBA if not already
    if image.mode != 'RGBA':
        image = image.convert('RGBA')

    # Get image data
    data = np.array(image)

    # Simple background removal: assume corners are background
    # This is a basic implementation - in production you'd want something more sophisticated
    corners = [
        data[0, 0],      # top-left
        data[0, -1],     # top-right
        data[-1, 0],     # bottom-left
        data[-1, -1]     # bottom-right
    ]

    # Average corner color as background
    bg_color = np.mean(corners, axis=0).astype(int)

    # Create mask for pixels that are significantly different from background
    diff = np.abs(data[:, :, :3] - bg_color[:3])  # Only compare RGB, ignore alpha
    threshold = 30  # Adjust as needed
    mask = np.any(diff > threshold, axis=-1)

    # Set background pixels to transparent
    data[~mask, 3] = 0  # Set alpha to 0 where mask is False

    # Return new image
    return Image.fromarray(data, 'RGBA')

def image_to_ascii_with_color(image_bytes, params):
    """
    Alternative version that attempts to preserve some color information
    by using ANSI color codes in the output (for terminals that support it)
    """
    # This would be more complex and is left as an enhancement
    # For the web version, we stick to monochrome for simplicity
    pass