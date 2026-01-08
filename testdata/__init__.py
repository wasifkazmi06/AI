"""Configuration module for the test automation framework."""

from .test_data import TestData


__all__ = [
    'TestData'
]

# Create instances for easy access
test_data = TestData()