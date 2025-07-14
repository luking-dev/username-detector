"""
Módulos para detección de nombres de usuario en archivos multimedia
"""

from .text_detector import TextDetector
from .image_processor import ImageProcessor
from .video_processor import VideoProcessor
from .file_organizer import FileOrganizer

__all__ = ['TextDetector', 'ImageProcessor', 'VideoProcessor', 'FileOrganizer']
