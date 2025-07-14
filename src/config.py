"""
Archivo de configuración para el detector de nombres de usuario
"""

from pathlib import Path

# Configuración de directorios
PROJECT_ROOT = Path(__file__).parent
INPUT_DIR = PROJECT_ROOT / "input"
OUTPUT_DIR = PROJECT_ROOT / "output"

# Configuración de OCR
TESSERACT_CMD = None  # Se detectará automáticamente o se puede especificar aquí

# Configuración de procesamiento
DEFAULT_MAX_WORKERS = 4
DEFAULT_CORNER_SIZE = 0.25  # Porcentaje de la imagen para la esquina superior izquierda
DEFAULT_FRAME_SAMPLE_RATE = 30  # Para videos, procesar 1 frame cada N frames

# Configuración de logging
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_LEVEL = 'INFO'

# Extensiones de archivo soportadas
SUPPORTED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
SUPPORTED_VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv', '.webm', '.m4v'}

# Configuración de OCR para nombres de usuario
OCR_CONFIG = '--oem 3 --psm 7 -c tessedit_char_whitelist=abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._'

# Validación de nombres de usuario
MIN_USERNAME_LENGTH = 2
MAX_USERNAME_LENGTH = 30
