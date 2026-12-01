document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const asciiOutput = document.getElementById('ascii-output');
    const imagePreview = document.getElementById('image-preview');
    const copyBtn = document.getElementById('copy-btn');
    const fitBtn = document.getElementById('fit-btn');
    const zoomInBtn = document.getElementById('zoom-in');
    const zoomOutBtn = document.getElementById('zoom-out');
    const zoomLabel = document.getElementById('zoom-label');
    const promptInput = document.getElementById('prompt-input');
    const generateBtn = document.getElementById('generate-btn');
    const themeToggleBtn = document.getElementById('theme-toggle');

    // Character ramp elements
    const characterRampInput = document.getElementById('character-ramp');
    const rampTabs = document.querySelectorAll('[data-ramp]');
    const randomRampBtn = document.getElementById('random-ramp');
    const densitySlider = document.getElementById('density-bias');
    const densityValue = document.getElementById('density-value');

    // Sampling elements
    const widthSlider = document.getElementById('width-slider');
    const heightScaleSlider = document.getElementById('height-scale');
    const pixelateSlider = document.getElementById('pixelate');
    const widthValue = document.getElementById('width-value');
    const heightValue = document.getElementById('height-value');
    const pixelateValue = document.getElementById('pixelate-value');

    // Tone elements
    const brightnessSlider = document.getElementById('brightness');
    const contrastSlider = document.getElementById('contrast');
    const gammaSlider = document.getElementById('gamma');
    const sharpnessSlider = document.getElementById('sharpness');
    const brightnessValue = document.getElementById('brightness-value');
    const contrastValue = document.getElementById('contrast-value');
    const gammaValue = document.getElementById('gamma-value');
    const sharpnessValue = document.getElementById('sharpness-value');

    // Color mode elements
    const modeButtons = document.querySelectorAll('[data-mode]');
    const backgroundToggle = document.getElementById('background-toggle');

    // Reset buttons
    const resetBtn = document.getElementById('reset-btn');
    const invertBtn = document.getElementById('invert-btn');
    const resetIcons = document.querySelectorAll('.reset-icon');

    // State
    let scale = 1;
    let offsetX = 0;
    let offsetY = 0;
    let isDragging = false;
    let lastMouseX = 0;
    let lastMouseY = 0;
    let currentImage = null;
    let currentAscii = '';
    let isInverted = false;
    let isOriginalColor = true;
    let isMonochrome = false;
    let isCustomTint = false;
    let showBackground = true;
    let isDarkMode = false;
    let previewContent = null;

    // HTML Sanitizer for ASCII output - only allows safe span tags with color styles
    function sanitizeAsciiHtml(html) {
        // Create a temporary element to parse HTML
        const temp = document.createElement('div');
        temp.innerHTML = html;

        // Only allow span elements with color style
        const allowedTags = ['SPAN', 'BR'];
        const allowedStyles = ['color'];

        function sanitizeElement(element) {
            // Check if tag is allowed
            if (!allowedTags.includes(element.tagName)) {
                // Replace with text content
                const text = document.createTextNode(element.textContent || '');
                element.replaceWith(text);
                return;
            }

            // Sanitize styles - only allow color
            if (element.style && element.style.cssText) {
                const styles = element.style.cssText.split(';').map(s => s.trim()).filter(s => s);
                const safeStyles = styles.filter(style => {
                    const property = style.split(':')[0].trim().toLowerCase();
                    return allowedStyles.includes(property);
                });
                element.style.cssText = safeStyles.join('; ');
            }

            // Remove all attributes except style
            const attrs = Array.from(element.attributes);
            attrs.forEach(attr => {
                if (attr.name !== 'style') {
                    element.removeAttribute(attr.name);
                }
            });

            // Recursively sanitize children
            Array.from(element.childNodes).forEach(child => {
                if (child.nodeType === Node.ELEMENT_NODE) {
                    sanitizeElement(child);
                }
            });
        }

        // Sanitize all elements
        Array.from(temp.querySelectorAll('*')).forEach(sanitizeElement);

        return temp.innerHTML;
    }

    // Initialize UI
    initializeUI();

    // Event Listeners
    setupEventListeners();

    // Functions
    function initializeUI() {
        // Set initial slider values
        updateSliderValue(densitySlider, densityValue);
        updateSliderValue(widthSlider, widthValue);
        updateSliderValue(heightScaleSlider, heightValue);
        updateSliderValue(pixelateSlider, pixelateValue);
        updateSliderValue(brightnessSlider, brightnessValue);
        updateSliderValue(contrastSlider, contrastValue);
        updateSliderValue(gammaSlider, gammaValue);
        updateSliderValue(sharpnessSlider, sharpnessValue);

        // Set initial ramp
        setCharacterRamp('@%#*+=-:. ');

        // Check for saved preferences
        loadPreferences();

        // Apply initial theme
        applyTheme(isDarkMode);

        // Initialize preset UI
        const presetButtons = document.querySelectorAll('.preset-btn');
        presetButtons.forEach(button => {
            if (button.getAttribute('data-preset') === 'default') {
                button.classList.add('active');
            } else {
                button.classList.remove('active');
            }
        });
    }

    function setupEventListeners() {
        // Character ramp tabs
        rampTabs.forEach(tab => {
            tab.addEventListener('click', () => {
                rampTabs.forEach(t => t.classList.remove('active'));
                tab.classList.add('active');
                const ramp = tab.getAttribute('data-ramp');
                setCharacterRamp(ramp);
            });
        });

        // Random ramp button
        randomRampBtn.addEventListener('click', generateRandomRamp);

        // Slider updates - ONLY for live preview, NOT for auto-generation
        densitySlider.addEventListener('input', () => updateSliderValue(densitySlider, densityValue));
        widthSlider.addEventListener('input', () => updateSliderValue(widthSlider, widthValue));
        heightScaleSlider.addEventListener('input', () => updateSliderValue(heightScaleSlider, heightValue));
        pixelateSlider.addEventListener('input', () => updateSliderValue(pixelateSlider, pixelateValue));
        brightnessSlider.addEventListener('input', () => updateSliderValue(brightnessSlider, brightnessValue));
        contrastSlider.addEventListener('input', () => updateSliderValue(contrastSlider, contrastValue));
        gammaSlider.addEventListener('input', () => updateSliderValue(gammaSlider, gammaValue));
        sharpnessSlider.addEventListener('input', () => updateSliderValue(sharpnessSlider, sharpnessValue));

        // Prompt input - no special listeners needed, we'll read it on generate

        // Generate button - MAIN ACTION
        generateBtn.addEventListener('click', generateAsciiArt);

        // Theme toggle button
        themeToggleBtn.addEventListener('click', toggleTheme);

        // Preview buttons
        copyBtn.addEventListener('click', copyAsciiToClipboard);
        const downloadTxtBtn = document.getElementById('download-txt-btn');
        const downloadImgBtn = document.getElementById('download-img-btn');
        if (downloadTxtBtn) {
            downloadTxtBtn.addEventListener('click', downloadAsciiText);
        }
        if (downloadImgBtn) {
            downloadImgBtn.addEventListener('click', downloadImagePreview);
        }
        fitBtn.addEventListener('click', fitToPreview);
        zoomInBtn.addEventListener('click', () => zoom(0.1));
        zoomOutBtn.addEventListener('click', () => zoom(-0.1));

        // Reset and invert
        resetBtn.addEventListener('click', resetAll);
        invertBtn.addEventListener('click', toggleInvert);

        // Reset icons (section resets)
        resetIcons.forEach(icon => {
            icon.addEventListener('click', (e) => {
                e.stopPropagation();
                resetSection(icon.closest('.menu-card'));
            });
        });

        // Color mode buttons
        modeButtons.forEach(btn => {
            btn.addEventListener('click', () => {
                modeButtons.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                const mode = btn.getAttribute('data-mode');
                setColorMode(mode);
            });
        });

        // Background toggle
        backgroundToggle.addEventListener('change', () => {
            showBackground = backgroundToggle.checked;
            // Note: We don't auto-generate here, user must click generate
        });

        // Preset buttons
        const presetButtons = document.querySelectorAll('.preset-btn');
        presetButtons.forEach(button => {
            button.addEventListener('click', () => {
                const presetName = button.getAttribute('data-preset');
                applyPreset(presetName);

                // Update active state
                presetButtons.forEach(btn => btn.classList.remove('active'));
                button.classList.add('active');
            });
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            // Prevent shortcuts when typing in input/textarea
            if (e.target === promptInput || e.target === characterRampInput) {
                return;
            }

            switch (e.key) {
                case ' ':
                case 'Enter':
                    e.preventDefault(); // Prevent scrolling on spacebar
                    generateAsciiArt();
                    break;
                case 'Escape':
                    resetAll();
                    break;
                case '+':
                case '=':
                    e.preventDefault();
                    zoom(0.1);
                    break;
                case '-':
                case '_':
                    e.preventDefault();
                    zoom(-0.1);
                    break;
                case '0':
                    e.preventDefault();
                    fitToPreview();
                    break;
            }
        });

        // Mouse events for preview pan/zoom
        previewContent = document.querySelector('.preview-content');
        previewContent.addEventListener('wheel', handleWheel);
        previewContent.addEventListener('mousedown', handleMouseDown);
        previewContent.addEventListener('mousemove', handleMouseMove);
        previewContent.addEventListener('mouseup', handleMouseUp);
        previewContent.addEventListener('mouseleave', handleMouseUp);

        // Prevent context menu on preview
        previewContent.addEventListener('contextmenu', (e) => e.preventDefault());
    }

    function updateSliderValue(slider, valueDisplay) {
        valueDisplay.textContent = parseFloat(slider.value).toFixed(
            slider === densitySlider || slider === heightScaleSlider || slider === gammaSlider ? 2 : 0
        );
    }

    function updatePreview() {
        updatePreviewTransform();
    }

    function setCharacterRamp(ramp) {
        const ramps = {
            standard: '@%#*+=-:. ',
            blocks: '█▓▒░ ',
            dense: '$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\^"`\'\ ',
            minimal: '#+-.'
        };
        characterRampInput.value = ramps[ramp] || ramp;
    }

    function generateRandomRamp() {
        const chars = '@%#*+=-:. ';
        const shuffled = chars.split('').sort(() => 0.5 - Math.random()).join('');
        characterRampInput.value = shuffled;
    }

    function setColorMode(mode) {
        isOriginalColor = mode === 'original';
        isMonochrome = mode === 'monochrome';
        isCustomTint = mode === 'tint';
        // Note: We don't auto-generate here, user must click generate
    }

    function toggleTheme() {
        isDarkMode = !isDarkMode;
        applyTheme(isDarkMode);
        // Save preference
        localStorage.setItem('ascii-theme-dark', isDarkMode);
    }

    function applyTheme(isDark) {
        // Only update the attribute if it's different to prevent flashes
        if (isDark) {
            if (!document.documentElement.hasAttribute('data-theme')) {
                document.documentElement.setAttribute('data-theme', 'dark');
            }
        } else {
            if (document.documentElement.hasAttribute('data-theme')) {
                document.documentElement.removeAttribute('data-theme');
            }
        }

        // Always update the button
        if (isDark) {
            themeToggleBtn.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-1.414-1.414M6.343 17.657l-1.414-1.414M12 12H3m15.364-6.364l-1.414 1.414M6.343 6.351l-1.414 1.414M12 15v-3m0 9v-3"/></svg>`;
            themeToggleBtn.title = "Switch to Light Mode";
        } else {
            themeToggleBtn.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1111.21 3 7 7 0 0021 12.79z"></path></svg>`;
            themeToggleBtn.title = "Switch to Dark Mode";
        }
    }

    function resetAll() {
        // Reset all controls to default values
        densitySlider.value = 1.0;
        widthSlider.value = 120;
        heightScaleSlider.value = 1.0;
        pixelateSlider.value = 0;
        brightnessSlider.value = 0;
        contrastSlider.value = 100;
        gammaSlider.value = 1.0;
        sharpnessSlider.value = 0;

        updateSliderValue(densitySlider, densityValue);
        updateSliderValue(widthSlider, widthValue);
        updateSliderValue(heightScaleSlider, heightValue);
        updateSliderValue(pixelateSlider, pixelateValue);
        updateSliderValue(brightnessSlider, brightnessValue);
        updateSliderValue(contrastSlider, contrastValue);
        updateSliderValue(gammaSlider, gammaValue);
        updateSliderValue(sharpnessSlider, sharpnessValue);

        // Reset ramps
        setCharacterRamp('standard');
        rampTabs.forEach(tab => {
            if (tab.getAttribute('data-ramp') === 'standard') {
                tab.classList.add('active');
            } else {
                tab.classList.remove('active');
            }
        });

        // Reset prompt to default
        promptInput.value = 'a beautiful landscape';

        // Reset color mode
        modeButtons.forEach(btn => {
            if (btn.getAttribute('data-mode') === 'original') {
                btn.classList.add('active');
            } else {
                btn.classList.remove('active');
            }
        });
        isOriginalColor = true;
        isMonochrome = false;
        isCustomTint = false;

        // Reset background toggle
        backgroundToggle.checked = true;
        showBackground = true;

        // Reset preview transform
        scale = 1;
        offsetX = 0;
        offsetY = 0;
        updatePreviewTransform();
        zoomLabel.textContent = '100%';

        // Reset invert
        isInverted = false;
        invertBtn.classList.remove('active');

        // Note: We don't auto-generate here, user must click generate
        // Clear the output until they generate
        asciiOutput.textContent = '';
        imagePreview.style.display = 'none';
    }

    function toggleInvert() {
        isInverted = !isInverted;
        invertBtn.classList.toggle('active', isInverted);
        // Note: We don't auto-generate here, user must click generate
    }

    function resetSection(card) {
        // Reset individual section based on card type
        const title = card.querySelector('.card-title').textContent;
        switch (title) {
            case 'PROMPT & GENERATE':
                // Reset prompt to default
                promptInput.value = 'a beautiful landscape';
                break;
            case 'CHARACTER RAMP':
                setCharacterRamp('standard');
                rampTabs.forEach(tab => {
                    if (tab.getAttribute('data-ramp') === 'standard') {
                        tab.classList.add('active');
                    } else {
                        tab.classList.remove('active');
                    }
                });
                break;
            case 'SAMPLING':
                widthSlider.value = 120;
                heightScaleSlider.value = 1.0;
                pixelateSlider.value = 0;
                updateSliderValue(widthSlider, widthValue);
                updateSliderValue(heightScaleSlider, heightValue);
                updateSliderValue(pixelateSlider, pixelateValue);
                break;
            case 'TONE':
                brightnessSlider.value = 0;
                contrastSlider.value = 100;
                gammaSlider.value = 1.0;
                sharpnessSlider.value = 0;
                updateSliderValue(brightnessSlider, brightnessValue);
                updateSliderValue(contrastSlider, contrastValue);
                updateSliderValue(gammaSlider, gammaValue);
                updateSliderValue(sharpnessSlider, sharpnessValue);

                // Reset color mode to original
                modeButtons.forEach(btn => {
                    if (btn.getAttribute('data-mode') === 'original') {
                        btn.classList.add('active');
                    } else {
                        btn.classList.remove('active');
                    }
                });
                isOriginalColor = true;
                isMonochrome = false;
                isCustomTint = false;
                break;
        }

        // Note: We don't auto-generate here, user must click generate
    }

    function handleWheel(e) {
        e.preventDefault();
        const delta = e.deltaY < 0 ? 0.1 : -0.1;
        zoom(delta);
    }

    function handleMouseDown(e) {
        isDragging = true;
        lastMouseX = e.clientX;
        lastMouseY = e.clientY;
        previewContent.style.cursor = 'grabbing';
    }

    function handleMouseMove(e) {
        if (!isDragging) return;
        const dx = e.clientX - lastMouseX;
        const dy = e.clientY - lastMouseY;
        offsetX += dx;
        offsetY += dy;
        lastMouseX = e.clientX;
        lastMouseY = e.clientY;
        updatePreviewTransform();
    }

    function handleMouseUp() {
        isDragging = false;
        previewContent.style.cursor = 'grab';
    }

    function zoom(amount) {
        const oldScale = scale;
        scale = Math.max(0.1, Math.min(5, scale + amount));
        // Zoom towards cursor
        const rect = previewContent.getBoundingClientRect();
        const mouseX = (lastMouseX - rect.left) / rect.width;
        const mouseY = (lastMouseY - rect.top) / rect.height;
        offsetX = offsetX - (mouseX * rect.width) * (scale / oldScale - 1) + (mouseX * rect.width) * (scale / oldScale - 1);
        offsetY = offsetY - (mouseY * rect.height) * (scale / oldScale - 1) + (mouseY * rect.height) * (scale / oldScale - 1);
        updatePreviewTransform();
        zoomLabel.textContent = Math.round(scale * 100) + '%';
    }

    function fitToPreview() {
        // Reset view
        scale = 1;
        offsetX = 0;
        offsetY = 0;
        updatePreviewTransform();
        zoomLabel.textContent = '100%';
    }

    function updatePreviewTransform() {
        const previewContent = document.querySelector('.preview-content');
        previewContent.style.transform = `translate(${offsetX}px, ${offsetY}px) scale(${scale})`;
    }

    async function generateAsciiArt() {
        try {
            // Show loading state
            asciiOutput.textContent = 'Generating...';

            // Get prompt from input
            const prompt = promptInput.value.trim();
            if (!prompt) {
                asciiOutput.textContent = 'Please enter a prompt';
                return;
            }

            // Get parameters from UI
            const params = {
                character_set: getCharacterSet(),
                contrast: parseFloat(contrastSlider.value),
                brightness: parseFloat(brightnessSlider.value) + 100, // converted from -100..100 to 0..300
                detail_level: parseInt(widthSlider.value),
                transparent_background: !showBackground,
                invert_colors: isInverted,
                preserve_color: !isMonochrome && !isCustomTint && isOriginalColor,
                density_bias: parseFloat(densitySlider.value),
                // New parameters
                gamma: parseFloat(gammaSlider.value),
                sharpness: parseFloat(sharpnessSlider.value),
                height_scale: parseFloat(heightScaleSlider.value),
                pixelate: parseInt(pixelateSlider.value)
            };

            // Call backend API with proper error handling
            const response = await fetch('http://localhost:5000/generate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    prompt: prompt,
                    ...params
                })
            });

            // Check if the response is OK
            if (!response.ok) {
                // Try to get error message from response
                let errorMessage = `HTTP error! status: ${response.status}`;
                try {
                    const errorData = await response.json();
                    if (errorData.error) {
                        errorMessage = errorData.error;
                    }
                } catch (e) {
                    // If we can't parse JSON, use the status text
                    errorMessage = `${response.status} ${response.statusText}`;
                }
                throw new Error(errorMessage);
            }

            const data = await response.json();

            if (data.success) {
                currentAscii = data.ascii_art;
                // Update ASCII output
                // Check if the ASCII art contains HTML (for colored output)
                if (currentAscii.includes('<span')) {
                    // Sanitize HTML to prevent XSS - only allow span tags with color styles
                    asciiOutput.innerHTML = sanitizeAsciiHtml(currentAscii);
                } else {
                    asciiOutput.textContent = currentAscii;
                }

                // Update image preview if available
                if (data.image_preview) {
                    imagePreview.src = data.image_preview;
                    imagePreview.style.display = 'block';
                } else {
                    imagePreview.style.display = 'none';
                }

                // Show placeholder warning if used
                const warningDiv = document.getElementById('prompt-warning');
                if (data.placeholder_used) {
                    warningDiv.textContent = data.warning;
                    warningDiv.style.display = 'block';
                } else {
                    warningDiv.style.display = 'none';
                }

                currentImage = data.image_preview; // Store for reference
            } else {
                throw new Error(data.error || 'Unknown error from server');
            }
        } catch (error) {
            console.error('Error generating ASCII art:', error);
            asciiOutput.textContent = `Error: ${error.message}`;
            imagePreview.style.display = 'none';
        }
    }

    function getCharacterSet() {
        const ramp = characterRampInput.value.trim();
        // Simple mapping based on ramp content
        if (ramp.includes('█')) return 'blocks';
        if (ramp.includes('$@B%8&WM')) return 'dense';
        if (ramp === '#+-.') return 'minimal';
        return 'standard';
    }

    function copyAsciiToClipboard() {
        if (currentAscii) {
            navigator.clipboard.writeText(currentAscii).then(() => {
                // Show temporary feedback
                const originalTitle = copyBtn.title;
                copyBtn.title = 'Copied!';
                setTimeout(() => {
                    copyBtn.title = originalTitle;
                }, 1500);
            }).catch(err => {
                console.error('Failed to copy: ', err);
            });
        }
    }

    function downloadAsciiText() {
        if (currentAscii) {
            const blob = new Blob([currentAscii], {type: 'text/plain'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'ascii_art.txt';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }
    }

    function downloadImagePreview() {
        if (currentImage) {
            const a = document.createElement('a');
            a.href = currentImage;
            a.download = 'image_preview.png';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
        }
    }

    function loadPreferences() {
        // Load from localStorage if available
        const savedScale = localStorage.getItem('ascii-preview-scale');
        if (savedScale) {
            scale = parseFloat(savedScale);
            zoomLabel.textContent = Math.round(scale * 100) + '%';
        }

        const savedOffsetX = localStorage.getItem('ascii-preview-offset-x');
        const savedOffsetY = localStorage.getItem('ascii-preview-offset-y');
        if (savedOffsetX && savedOffsetY) {
            offsetX = parseFloat(savedOffsetX);
            offsetY = parseFloat(savedOffsetY);
        }

        // Load theme preference
        const savedThemeDark = localStorage.getItem('ascii-theme-dark');
        if (savedThemeDark !== null) {
            isDarkMode = savedThemeDark === 'true';
        }

        updatePreviewTransform();
    }

    function savePreferences() {
        localStorage.setItem('ascii-preview-scale', scale);
        localStorage.setItem('ascii-preview-offset-x', offsetX);
        localStorage.setItem('ascii-preview-offset-y', offsetY);
        localStorage.setItem('ascii-theme-dark', isDarkMode);
    }

    // Preset configurations
    const presets = {
        default: {
            character_set: 'standard',
            contrast: 100,
            brightness: 0,
            detail_level: 120,
            transparent_background: false,
            invert_colors: false,
            preserve_color: true,
            density_bias: 1.0,
            color_mode: 'original',
            background: true
        },
        bold: {
            character_set: 'blocks',
            contrast: 120,
            brightness: 10,
            detail_level: 100,
            transparent_background: false,
            invert_colors: false,
            preserve_color: false,
            density_bias: 0.8,
            color_mode: 'monochrome',
            background: true
        },
        detailed: {
            character_set: 'detailed',
            contrast: 110,
            brightness: 0,
            detail_level: 200,
            transparent_background: false,
            invert_colors: false,
            preserve_color: true,
            density_bias: 1.2,
            color_mode: 'original',
            background: true
        },
        minimal: {
            character_set: 'minimal',
            contrast: 90,
            brightness: 0,
            detail_level: 80,
            transparent_background: false,
            invert_colors: false,
            preserve_color: true,
            density_bias: 1.0,
            color_mode: 'original',
            background: true
        },
        artistic: {
            character_set: 'detailed',
            contrast: 130,
            brightness: -10,
            detail_level: 150,
            transparent_background: true,
            invert_colors: true,
            preserve_color: false,
            density_bias: 0.9,
            color_mode: 'tint',
            background: false
        }
    };

    function applyPreset(presetName) {
        const preset = presets[presetName];
        if (!preset) return;

        // Apply character set
        const rampMap = {
            standard: '@%#*+=-:. ',
            blocks: '█▓▒░ ',
            detailed: '$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\^"`\'\ ',
            minimal: '#+-.'
        };
        setCharacterRamp(rampMap[preset.character_set] || preset.character_set);

        // Update ramp tabs
        rampTabs.forEach(tab => {
            if (tab.getAttribute('data-ramp') === preset.character_set) {
                tab.classList.add('active');
            } else {
                tab.classList.remove('active');
            }
        });

        // Apply sampling settings
        widthSlider.value = preset.detail_level;
        widthValue.textContent = preset.detail_level;

        // Apply tone settings
        brightnessSlider.value = preset.brightness;
        brightnessValue.textContent = preset.brightness;

        contrastSlider.value = preset.contrast;
        contrastValue.textContent = preset.contrast;

        // Apply color mode
        modeButtons.forEach(btn => {
            if (btn.getAttribute('data-mode') === preset.color_mode) {
                btn.classList.add('active');
            } else {
                btn.classList.remove('active');
            }
        });
        isOriginalColor = preset.color_mode === 'original';
        isMonochrome = preset.color_mode === 'monochrome';
        isCustomTint = preset.color_mode === 'tint';

        // Apply background toggle
        backgroundToggle.checked = preset.background;
        showBackground = preset.background;

        // Apply density bias
        densitySlider.value = preset.density_bias;
        densityValue.textContent = preset.density_bias.toFixed(2);
    }

    // Save preferences when changing view
    window.addEventListener('beforeunload', savePreferences);

    // Initialize with empty output (wait for user to generate)
    asciiOutput.textContent = '';
    imagePreview.style.display = 'none';

    // Expose functions for debugging
    window.asciiApp = {
        generateAsciiArt,
        resetAll,
        updatePreview,
        zoom,
        fitToPreview,
        toggleTheme,
        downloadAsciiText,
        downloadImagePreview,
        applyPreset
    };
});