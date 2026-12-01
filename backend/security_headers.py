"""
Security Headers Middleware for Flask

This module provides security headers to protect against common web vulnerabilities:
- Content Security Policy (CSP)
- HTTP Strict Transport Security (HSTS)
- X-Frame-Options
- X-Content-Type-Options
- Referrer-Policy
- Permissions-Policy
- Cross-Origin-Opener-Policy
- Cross-Origin-Resource-Policy
"""

import os
from functools import wraps
from flask import request, current_app


def get_csp_header():
    """
    Generate Content Security Policy header value.

    For the ASCII AI Generator:
    - default-src: Only allow same-origin content
    - script-src: Allow inline scripts for theme initialization (required)
    - style-src: Allow inline styles for dynamic theming
    - img-src: Allow data: URIs for base64 images, same-origin
    - font-src: Allow fonts from Google Fonts (preconnect)
    - connect-src: Allow API calls to localhost:5000
    - base-uri: Restrict to same origin
    - form-action: Restrict to same origin
    - frame-ancestors: Deny framing
    """
    # Get API URL from environment or use default
    api_origin = os.getenv('API_ORIGIN', 'http://localhost:5000')

    csp_directives = [
        "default-src 'self'",
        "script-src 'self' 'unsafe-inline'",  # 'unsafe-inline' needed for theme init script
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",  # inline styles + Google Fonts
        "img-src 'self' data: blob:",  # data: for base64 images, blob: for generated images
        "font-src 'self' https://fonts.gstatic.com",  # Google Fonts
        f"connect-src 'self' {api_origin}",  # API calls
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
        "object-src 'none'",
        "upgrade-insecure-requests",  # Upgrade HTTP to HTTPS
    ]

    return "; ".join(csp_directives)


def get_hsts_header():
    """
    Generate HSTS header value.

    Only enable in production with HTTPS. For development, we skip HSTS
    to avoid issues with localhost HTTP.
    """
    if os.getenv('FLASK_ENV') == 'production' or os.getenv('FORCE_HTTPS') == 'true':
        # 1 year = 31536000 seconds
        # includeSubDomains: Apply to all subdomains
        # preload: Allow submission to HSTS preload lists
        return "max-age=31536000; includeSubDomains; preload"
    return None


def security_headers_middleware(app):
    """
    Flask middleware to add security headers to all responses.

    Usage:
        from security_headers import security_headers_middleware
        security_headers_middleware(app)
    """

    @app.after_request
    def add_security_headers(response):
        # Content Security Policy
        csp = get_csp_header()
        if csp:
            response.headers['Content-Security-Policy'] = csp

        # HTTP Strict Transport Security
        hsts = get_hsts_header()
        if hsts:
            response.headers['Strict-Transport-Security'] = hsts

        # Prevent clickjacking
        response.headers['X-Frame-Options'] = 'DENY'

        # Prevent MIME type sniffing
        response.headers['X-Content-Type-Options'] = 'nosniff'

        # Referrer Policy
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'

        # Permissions Policy (Feature Policy)
        permissions_policy = [
            'accelerometer=()',
            'camera=()',
            'geolocation=()',
            'gyroscope=()',
            'magnetometer=()',
            'microphone=()',
            'payment=()',
            'usb=()',
        ]
        response.headers['Permissions-Policy'] = ", ".join(permissions_policy)

        # Cross-Origin-Opener-Policy
        response.headers['Cross-Origin-Opener-Policy'] = 'same-origin'

        # Cross-Origin-Resource-Policy
        response.headers['Cross-Origin-Resource-Policy'] = 'same-origin'

        # X-DNS-Prefetch-Control
        response.headers['X-DNS-Prefetch-Control'] = 'off'

        # Remove server header for security by obscurity
        response.headers.pop('Server', None)

        return response

    return app


def init_security_headers(app):
    """
    Initialize security headers for the Flask app.

    This is the main entry point - call this in your app factory or main app file.

    Args:
        app: Flask application instance
    """
    security_headers_middleware(app)

    # Log that security headers are enabled
    app.logger.info("Security headers middleware initialized")

    return app