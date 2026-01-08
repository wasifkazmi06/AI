"""Configuration module for the test automation framework."""

from .urls import UrlConfig


__all__ = [
    'UrlConfig'
]

# Create instances for easy access
urls = UrlConfig()