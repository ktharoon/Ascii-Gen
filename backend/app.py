from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import base64
from io import BytesIO
from pollinations import generate_image_pollinations
from stable_diffusion import generate_image as generate_image_replicate
from stable_diffusion import generate_image_hf as generate_image_huggingface
from stable_diffusion import generate_image_nim as generate_image_nvidia
from ai_horde import generate_image_aihorde
from ascii_converter import image_to_ascii

app = Flask(__name__)
# Configure CORS for production - restrict origins in production
# For development, we allow common localhost ports
cors_origins = [
    "http://localhost:3000",
    "http://localhost:5000",
    "http://localhost:8080",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5000",
    "http://127.0.0.1:8080"
]
CORS(app, origins=cors_origins)  # Enable CORS with restricted origins

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return jsonify({
        'message': 'ASCII AI Generator API',
        'endpoints': {
            '/generate': 'POST - Generate ASCII art from text prompt',
            '/health': 'GET - Health check endpoint'
        }
    })

@app.route('/generate', methods=['POST'])
def generate_ascii():
    try:
        data = request.get_json()
        prompt = data.get('prompt', '').strip()

        if not prompt:
            return jsonify({'error': 'Prompt is required'}), 400

        # Get and validate adjustment parameters from request
        try:
            contrast = float(data.get('contrast', 100))
            if contrast < 0 or contrast > 300:
                raise ValueError("Contrast must be between 0 and 300")

            brightness = float(data.get('brightness', 100))
            if brightness < 0 or brightness > 300:
                raise ValueError("Brightness must be between 0 and 300")

            detail_level = int(data.get('detail_level', 80))
            if detail_level < 10 or detail_level > 500:
                raise ValueError("Detail level must be between 10 and 500")

            density_bias = float(data.get('density_bias', 1.0))
            if density_bias < 0.2 or density_bias > 3.0:
                raise ValueError("Density bias must be between 0.2 and 3.0")
        except ValueError as e:
            return jsonify({'error': f'Invalid parameter: {str(e)}'}), 400

        params = {
            'character_set': data.get('character_set', 'standard'),
            'contrast': contrast,
            'brightness': brightness,
            'detail_level': detail_level,
            'transparent_background': data.get('transparent_background', False),
            'invert_colors': data.get('invert_colors', False),
            'preserve_color': data.get('preserve_color', False),
            'density_bias': density_bias
        }

        # Select image generation API based on environment variable
        api_choice = os.getenv('IMAGE_API_CHOICE', 'pollinations').lower()

        if api_choice == 'nim':
            # Use NVIDIA NIM API
            nim_api_key = os.getenv('NIM_API_TOKEN')
            image_data = generate_image_nvidia(prompt, api_key=nim_api_key)
        elif api_choice == 'huggingface':
            # Use Hugging Face API
            image_data = generate_image_huggingface(prompt)
        elif api_choice == 'replicate':
            # Use Replicate API
            image_data = generate_image_replicate(prompt)
        elif api_choice == 'aihorde':
            # Use AI Horde API
            image_data = generate_image_aihorde(prompt)
        else:
            # Default to Pollinations AI API (free)
            image_data = generate_image_pollinations(prompt)

        # Check if we got a placeholder image (API failed)
        from utils import create_placeholder_image
        placeholder_image = create_placeholder_image()
        using_placeholder = (image_data == placeholder_image)

        # Convert image to ASCII art
        ascii_art = image_to_ascii(image_data, params)

        # Also return base64 image for preview
        image_base64 = base64.b64encode(image_data).decode('utf-8')

        response = {
            'success': True,
            'ascii_art': ascii_art,
            'image_preview': f'data:image/png;base64,{image_base64}',
            'parameters_used': params
        }

        # Add placeholder indicator if needed
        if using_placeholder:
            response['placeholder_used'] = True
            response['warning'] = 'Using placeholder image - API may be unavailable or quota exceeded'

        return jsonify(response)

    except Exception as e:
        # Log the actual error for debugging (in a real app, use proper logging)
        print(f"Error in generate_ascii: {e}")
        # Return a user-friendly error message
        return jsonify({'error': 'An internal error occurred. Please try again.'}), 500

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)