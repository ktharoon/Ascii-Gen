from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import os
import base64
import logging
from logging.handlers import RotatingFileHandler
from io import BytesIO

# Import local modules
from config import init_app, get_config
from security_headers import init_security_headers
from pollinations import generate_image_pollinations
from stable_diffusion import generate_image as generate_image_replicate
from stable_diffusion import generate_image_hf as generate_image_huggingface
from stable_diffusion import generate_image_nim as generate_image_nvidia
from ai_horde import generate_image_aihorde
from ascii_converter import image_to_ascii
from utils import validate_prompt


def create_app():
    """Application factory pattern for better testing and configuration."""
    app = Flask(__name__)

    # Initialize configuration
    config_class = init_app(app)

    # Setup logging
    setup_logging(app)

    # Initialize security headers
    if app.config.get('SECURITY_HEADERS_ENABLED', True):
        init_security_headers(app)

    # Configure CORS with origins from config
    cors_origins = app.config.get('CORS_ORIGINS', [])
    CORS(app, origins=cors_origins)

    # Configure rate limiting
    if app.config.get('RATELIMIT_ENABLED', True):
        limiter = Limiter(
            get_remote_address,
            app=app,
            default_limits=[app.config.get('RATELIMIT_DEFAULT', '100 per hour')],
            storage_uri=app.config.get('RATELIMIT_STORAGE_URL', 'memory://'),
            strategy="fixed-window"
        )
        app.limiter = limiter
    else:
        app.limiter = None
        app.logger.warning("Rate limiting is disabled")

    # Configuration
    app.config['MAX_CONTENT_LENGTH'] = app.config.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024)
    app.config['UPLOAD_FOLDER'] = app.config.get('UPLOAD_FOLDER', 'uploads')

    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    @app.route('/')
    def index():
        return jsonify({
            'message': 'ASCII AI Generator API',
            'version': '1.0.0',
            'endpoints': {
                '/generate': 'POST - Generate ASCII art from text prompt',
                '/health': 'GET - Health check endpoint'
            }
        })

    @app.route('/generate', methods=['POST'])
    def generate_ascii():
        try:
            # Check content type
            if not request.is_json:
                return jsonify({'error': 'Content-Type must be application/json'}), 415

            # Validate request size
            if request.content_length and request.content_length > app.config.get('MAX_JSON_SIZE', 1048576):
                return jsonify({'error': 'Request payload too large'}), 413

            data = request.get_json()
            if data is None:
                return jsonify({'error': 'Invalid JSON payload'}), 400

            prompt = data.get('prompt', '').strip()

            # Validate prompt using enhanced validation
            is_valid, validation_message = validate_prompt(prompt)
            if not is_valid:
                app.logger.warning(f"Invalid prompt rejected: {validation_message} - IP: {request.remote_addr}")
                return jsonify({'error': validation_message}), 400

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

                gamma = float(data.get('gamma', 1.0))
                if gamma < 0.5 or gamma > 2.0:
                    raise ValueError("Gamma must be between 0.5 and 2.0")

                sharpness = float(data.get('sharpness', 1.0))
                if sharpness < 0.0 or sharpness > 2.0:
                    raise ValueError("Sharpness must be between 0.0 and 2.0")

                height_scale = float(data.get('height_scale', 1.0))
                if height_scale < 0.5 or height_scale > 2.0:
                    raise ValueError("Height scale must be between 0.5 and 2.0")

                pixelate = int(data.get('pixelate', 0))
                if pixelate < 0 or pixelate > 20:
                    raise ValueError("Pixelate must be between 0 and 20")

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
                'density_bias': density_bias,
                'gamma': gamma,
                'sharpness': sharpness,
                'height_scale': height_scale,
                'pixelate': pixelate
            }

            # Select image generation API based on environment variable
            api_choice = os.getenv('IMAGE_API_CHOICE', 'pollinations').lower()

            app.logger.info(f"Generating ASCII art for prompt: {prompt[:50]}... (API: {api_choice})")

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

            if using_placeholder:
                app.logger.warning(f"Using placeholder image for prompt: {prompt[:50]}...")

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

            app.logger.info(f"Successfully generated ASCII art for prompt: {prompt[:50]}...")
            return jsonify(response)

        except Exception as e:
            # Log the actual error for debugging
            app.logger.error(f"Error in generate_ascii: {e}", exc_info=True)
            # Return a user-friendly error message
            return jsonify({'error': 'An internal error occurred. Please try again.'}), 500

    @app.route('/health')
    def health():
        return jsonify({
            'status': 'healthy',
            'version': '1.0.0',
            'environment': app.config.get('FLASK_ENV', 'development')
        })

    # Apply rate limit to generate endpoint specifically
    if app.limiter:
        app.limiter.limit(app.config.get('RATELIMIT_GENERATE', '10 per minute'))(generate_ascii)

    return app


def setup_logging(app):
    """Configure application logging."""
    log_level = getattr(logging, app.config.get('LOG_LEVEL', 'INFO').upper(), logging.INFO)
    log_format = app.config.get('LOG_FORMAT', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    log_file = app.config.get('LOG_FILE')

    # Set root logger level
    logging.basicConfig(level=log_level, format=log_format)

    # Create formatter
    formatter = logging.Formatter(log_format)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)

    # Configure Flask app logger
    app.logger.handlers = []
    app.logger.addHandler(console_handler)
    app.logger.setLevel(log_level)

    # Add file handler if log file is configured
    if log_file:
        try:
            # Ensure log directory exists
            log_dir = os.path.dirname(log_file)
            if log_dir:
                os.makedirs(log_dir, exist_ok=True)

            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=10 * 1024 * 1024,  # 10MB
                backupCount=5
            )
            file_handler.setLevel(log_level)
            file_handler.setFormatter(formatter)
            app.logger.addHandler(file_handler)
            app.logger.info(f"File logging enabled: {log_file}")
        except Exception as e:
            app.logger.error(f"Failed to setup file logging: {e}")

    # Reduce noise from third-party libraries
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)


# Create app instance
app = create_app()

if __name__ == '__main__':
    # Get configuration
    config_class = get_config()

    # Run the application
    app.run(
        debug=config_class.DEBUG,
        host=config_class.HOST,
        port=config_class.PORT
    )