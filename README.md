# AI ASCII Art Generator

A web-based application that transforms text prompts into ASCII art using AI-generated images from Stable Diffusion XL.

## Features

- **AI Image Generation**: Uses Stable Diffusion XL to generate images from text prompts
- **ASCII Conversion**: Converts generated images to ASCII art with adjustable parameters
- **Real-time Preview**: See your ASCII art as you adjust settings
- **Customizable Output**: 
  - Multiple character sets (Standard, Dense, Blocks, Custom)
  - Adjustable contrast and brightness
  - Control detail level (output width)
  - Background removal option
  - Color inversion
  - Color preservation (experimental)
- **Export Options**: Download as text or PNG image
- **Responsive Design**: Works on desktop and mobile devices
- **Dark/Light Mode**: Automatically adapts to system preferences

## Project Structure

```
ascii_ai_generator/
├── backend/
│   ├── app.py              # Main Flask application
│   ├── stable_diffusion.py # Stable Diffusion API integration
│   ├── ascii_converter.py  # ASCII conversion logic
│   ├── utils.py            # Helper functions
│   └── .env                # Environment variables (API keys)
├── frontend/
│   ├── index.html          # Main HTML structure
│   ├── style.css           # Styling and responsive design
│   └── script.js           # Frontend logic and API interactions
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Installation

1. **Clone the repository** (or copy the files to your local machine)

2. **Set up a Python virtual environment**:
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up API keys**:
   - Get an API key from [Replicate](https://replicate.com/) for Stable Diffusion XL
   - Create a `.env` file in the `backend/` directory:
     ```
     REPLICATE_API_TOKEN=your_replicate_api_token_here
     HF_API_TOKEN=your_huggingface_api_token_here  # Optional fallback
     ```

## Usage

1. **Start the application**:
   ```bash
   cd backend
   python app.py
   ```

2. **Open your browser** to `http://localhost:5000`

3. **Enter a text prompt** in the textarea (e.g., "a majestic lion standing on a cliff at sunset")

4. **Adjust the settings** in the control panel to customize your ASCII art:
   - **Character Set**: Choose from Standard, Dense, Blocks, or Custom
   - **Contrast**: Adjust the contrast of the image before conversion
   - **Brightness**: Adjust the brightness of the image before conversion
   - **Detail Level**: Control the width of the ASCII output (in characters)
   - **Transparent Background**: Attempt to remove the background
   - **Invert Colors**: Invert the grayscale mapping
   - **Preserve Color**: Experimental color preservation feature

5. **Click "Generate ASCII Art"** to create your AI-powered ASCII art

6. **Use the action buttons** to:
   - Copy the ASCII art to your clipboard
   - Download as a text file
   - Download as a PNG image
   - Share your creation

## How It Works

1. **Text Prompt**: You enter a description of what you want to see
2. **AI Generation**: The prompt is sent to Stable Diffusion XL via Replicate API to generate an image
3. **Image Processing**: The generated image is processed with your selected adjustments (brightness, contrast, etc.)
4. **ASCII Conversion**: The image is converted to ASCII art by mapping pixel brightness to characters
5. **Display**: The ASCII art is displayed in a monospace font with a preview of the generated image

## Customization

### Character Sets
- **Standard**: `@%#*+=-:. ` (good for general use)
- **Dense**: `$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\|()1{}[]?-_+~<>i!lI;:,\^"`'. ' (high detail)
- **Blocks**: `█▓▒░ ` (blocky, minimalist style)
- **Custom**: Enter your own characters ordered from darkest to lightest

### API Options
The application is configured to use Replicate API by default for Stable Diffusion XL. It also includes a fallback to Hugging Face Inference API if needed.

## Requirements

- Python 3.11+
- API key for Stable Diffusion service (Recommended: Replicate)
- Internet connection for AI image generation

## Notes

- Image generation typically takes 10-30 seconds depending on the service and prompt complexity
- The application includes placeholder image generation for testing when API keys are not configured
- For best results, use descriptive prompts that clearly describe the desired image
- ASCII art quality depends on the input image and selected parameters

## Troubleshooting

1. **Application won't start**: 
   - Check that all dependencies are installed: `pip list`
   - Verify Python version is 3.11+
   - Check for port conflicts on port 5000

2. **Image generation fails**:
   - Verify your API key is correctly set in the `.env` file
   - Check your internet connection
   - Ensure you have credits/quota remaining on your AI service account

3. **ASCII art looks incorrect**:
   - Try adjusting the contrast and brightness sliders
   - Experiment with different character sets
   - Adjust the detail level for more or less detail

## Security Features

- **Security Headers**: CSP, HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy
- **Rate Limiting**: Configurable limits (default: 100 requests/hour, 10 generate requests/minute)
- **Input Validation**: Prompt sanitization with pattern detection and length limits
- **CORS Protection**: Restricted origins (configurable via environment variable)
- **Proper Logging**: Structured logging with rotation, no sensitive data leakage
- **Request Size Limits**: JSON payload limited to 1MB, total request to 16MB
- **XSS Protection**: HTML sanitization for colored ASCII output
- **Configuration Security**: Environment-based config with production validation warnings
- **Content Security Policy**: Both HTTP header and meta tag CSP

See [SECURITY.md](SECURITY.md) for detailed security policy and deployment checklist.

## Future Enhancements

- Support for additional AI image generation services (DALL-E 3, Midjourney, etc.)
- Enhanced color ASCII art options
- Batch generation and history features
- Advanced masking and selective processing
- Animated ASCII art generation
- API key management UI
- Preset configurations for common styles
- Redis-backed rate limiting for distributed deployments
- Integration with content moderation services

---

Created with ❤️ using Claude AI