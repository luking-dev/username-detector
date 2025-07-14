"""
Configuración para el detector de nombres de usuario
"""


# Directorios
INPUT_DIR = "input"
OUTPUT_DIR = "output"
TEMP_DIR = "temp"

# Formatos de archivo soportados
SUPPORTED_IMAGE_FORMATS = ['.jpg', '.jpeg', '.png', '.webp']
SUPPORTED_VIDEO_FORMATS = ['.mp4', '.mov', '.avi', '.mkv']

# Configuración de OCR
OCR_CONFIG = {
    'lang': 'eng',
    'oem': 3,
    'psm': 3,
    'config': '--psm 3'
}

# Regiones de búsqueda para nombres de usuario en Instagram
# Estas son coordenadas relativas (porcentajes) para diferentes tipos de contenido
USERNAME_REGIONS = {
    'story': {
        'x': 0.12,  # 12% desde la izquierda
        'y': 0.036,  # 3.6% desde arriba
        'width': 0.5,  # 50% del ancho
        'height': 0.028  # 2.8% de la altura
    },
    'post': {
        'x': 0.05,
        'y': 0.02,
        'width': 0.5,
        'height': 0.1
    },
    'reels': {
        'x': 0.05,
        'y': 0.02,
        'width': 0.4,
        'height': 0.08
    }
}

# Configuración de procesamiento de texto
TEXT_PROCESSING = {
    'min_confidence': 12,  # Confianza mínima para OCR
    'username_pattern': r'^[a-zA-Z0-9._]{1,30}$',  # Patrón de username válido
    'min_username_length': 3,
    'max_username_length': 30
}

# Configuración de video
VIDEO_CONFIG = {
    'frame_interval': 30,  # Procesar cada 30 frames
    'max_frames': 10,  # Máximo 10 frames por video
    'frame_timeout': 5  # Timeout por frame en segundos
}

# Logging
LOG_LEVEL = 'INFO'
LOG_FILE = 'username_detector.log'
