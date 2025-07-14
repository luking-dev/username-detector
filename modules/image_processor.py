"""
Módulo para procesar archivos de imagen
"""

import cv2
import numpy as np
import os
from typing import Optional
import logging
from .text_detector import TextDetector

logger = logging.getLogger(__name__)

class ImageProcessor:
    def __init__(self):
        self.text_detector = TextDetector()

    def load_image(self, file_path: str) -> Optional[np.ndarray]:
        """
        Carga una imagen desde archivo
        """
        try:
            image = cv2.imread(file_path)
            if image is None:
                logger.error(f"No se pudo cargar la imagen: {file_path}")
                return None
            return image
        except Exception as e:
            logger.error(f"Error cargando imagen {file_path}: {e}")
            return None

    def resize_image_if_needed(self, image: np.ndarray, max_width: int = 1920) -> np.ndarray:
        """
        Redimensiona la imagen si es muy grande para mejorar el procesamiento
        """
        height, width = image.shape[:2]

        if width > max_width:
            ratio = max_width / width
            new_width = max_width
            new_height = int(height * ratio)

            resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
            return resized

        return image

    def detect_username_in_image_file(self, file_path: str) -> Optional[str]:
        """
        Detecta el nombre de usuario en un archivo de imagen
        """
        # Cargar imagen
        image = self.load_image(file_path)
        if image is None:
            return None

        # Redimensionar si es necesario
        image = self.resize_image_if_needed(image)

        # Detectar username
        # username = self.text_detector.detect_username_with_multiple_regions(image)  # Para comprobar todos los tipos de contenido
        username = self.text_detector.detect_username_in_image(image)  # Para stories

        if username:
            logger.info(f"Username detectado en {file_path}: {username}")
        else:
            logger.warning(f"No se pudo detectar username en {file_path}")

        return username

    def detect_username_in_image_file_alternative(self, file_path: str) -> Optional[str]:
        """
        Detecta el nombre de usuario en un archivo de imagen usando un preprocesamiento alternativo (umbral fijo).
        """
        image = self.load_image(file_path)
        if image is None:
            return None

        image = self.resize_image_if_needed(image)

        # Preprocesamiento alternativo: binarización simple
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

        # Usar el detector de texto sobre la imagen binarizada
        username = self.text_detector.detect_username_in_image(binary)

        if username:
            logger.info(f"[Alternativo] Username detectado en {file_path}: {username}")
        else:
            logger.warning(f"[Alternativo] No se pudo detectar username en {file_path}")

        return username

    def create_debug_image(self, image: np.ndarray, username: str, region: dict, output_path: str):
        """
        Crea una imagen de debug mostrando la región procesada
        """
        debug_image = image.copy()
        height, width = image.shape[:2]

        # Dibujar rectángulo en la región
        x = int(region['x'] * width)
        y = int(region['y'] * height)
        w = int(region['width'] * width)
        h = int(region['height'] * height)

        cv2.rectangle(debug_image, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # Agregar texto
        cv2.putText(debug_image, f"Username: {username}", (x, y - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Guardar imagen
        cv2.imwrite(output_path, debug_image)

    def get_image_info(self, file_path: str) -> dict:
        """
        Obtiene información básica de la imagen
        """
        try:
            image = self.load_image(file_path)
            if image is None:
                return {}

            height, width = image.shape[:2]
            channels = image.shape[2] if len(image.shape) == 3 else 1

            return {
                'width': width,
                'height': height,
                'channels': channels,
                'size': os.path.getsize(file_path)
            }
        except Exception as e:
            logger.error(f"Error obteniendo info de imagen {file_path}: {e}")
            return {}

    def process_all_unprocessed_images(self, unprocessed_dir: str, file_organizer=None):
        """
        Procesa todos los archivos de imagen en la carpeta _unprocessed usando el método alternativo.
        Si file_organizer se pasa, mueve los archivos detectados a la carpeta del usuario.
        """
        import glob
        import os

        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']
        files = []
        for ext in image_extensions:
            files.extend(glob.glob(os.path.join(unprocessed_dir, f'*{ext}')))

        logger.info(f"Procesando {len(files)} archivos en {unprocessed_dir} con preprocesamiento alternativo...")
        for file_path in files:
            username = self.detect_username_in_image_file_alternative(file_path)
            if username:
                print(f"[Alternativo] {file_path} -> {username}")
                if file_organizer:
                    file_organizer.move_file_to_user_folder(file_path, username)
            else:
                print(f"[Alternativo] No se detectó username en {file_path}")
