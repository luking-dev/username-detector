"""
Módulo para detectar texto en imágenes usando OCR
"""

import cv2
import numpy as np
import pytesseract
import re
from typing import List, Optional
import logging
from config import OCR_CONFIG, TEXT_PROCESSING

logger = logging.getLogger(__name__)

class TextDetector:
    def __init__(self):
        self.ocr_config = OCR_CONFIG
        self.text_config = TEXT_PROCESSING

    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocesa la imagen para mejorar la detección de texto
        """
        # Convertir a escala de grises
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        # Aplicar filtros para mejorar la legibilidad
        # Gaussian blur para reducir ruido
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)

        # Aumentar contraste
        enhanced = cv2.convertScaleAbs(blurred, alpha=1.5, beta=0)

        # Binarización adaptativa
        binary = cv2.adaptiveThreshold(
            enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )

        return binary

    def extract_text_from_region(self, image: np.ndarray, region: dict) -> List[str]:
        """
        Extrae texto de una región específica de la imagen
        """
        height, width = image.shape[:2]

        # Calcular coordenadas absolutas
        x = int(region['x'] * width)
        y = int(region['y'] * height)
        w = int(region['width'] * width)
        h = int(region['height'] * height)

        # Extraer región
        roi = image[y:y+h, x:x+w]

        if roi.size == 0:
            return []

        # Preprocesar región
        processed_roi = self.preprocess_image(roi)

        # Guardar la región extraída para depuración
        cv2.imwrite("debug_roi.png", processed_roi)
        # cv2.imshow("Processed ROI", processed_roi)
        # cv2.waitKey(0)
        # cv2.destroyAllWindows()

        # Aplicar OCR
        try:
            ocr_result = pytesseract.image_to_data(
                # processed_roi,
                roi,
                config=self.ocr_config['config'],
                output_type=pytesseract.Output.DICT,
                lang=self.ocr_config['lang']
            )

            # Filtrar texto por confianza
            texts = []
            for i, conf in enumerate(ocr_result['conf']):
                if int(conf) > self.text_config['min_confidence']:
                    text = ocr_result['text'][i].strip()
                    if text:
                        texts.append(text)

            return texts

        except Exception as e:
            logger.error(f"Error en OCR: {e}")
            return []

    def is_valid_username(self, text: str) -> bool:
        """
        Valida si el texto parece ser un nombre de usuario válido
        """
        # Limpiar texto
        text = text.strip().replace('@', '')

        # Verificar longitud
        if len(text) < self.text_config['min_username_length']:
            return False
        if len(text) > self.text_config['max_username_length']:
            return False

        # Verificar patrón
        pattern = self.text_config['username_pattern']
        if not re.match(pattern, text):
            return False

        # Verificar que no sea solo números o puntos
        if text.replace('.', '').replace('_', '').isdigit():
            return False

        return True

    def detect_username_in_image(self, image: np.ndarray, content_type: str = 'story') -> Optional[str]:
        """
        Detecta el nombre de usuario en una imagen
        """
        from config import USERNAME_REGIONS

        if content_type not in USERNAME_REGIONS:
            content_type = 'story'

        region = USERNAME_REGIONS[content_type]

        # Extraer texto de la región
        texts = self.extract_text_from_region(image, region)

        # Buscar nombres de usuario válidos
        valid_usernames = []
        for text in texts:
            # Dividir texto en palabras
            words = text.split()
            for word in words:
                if self.is_valid_username(word):
                    valid_usernames.append(word.replace('@', ''))

        # Devolver el primer username válido encontrado
        if valid_usernames:
            return valid_usernames[0]

        return None

    def detect_username_with_multiple_regions(self, image: np.ndarray) -> Optional[str]:
        """
        Intenta detectar username probando múltiples regiones
        """
        from config import USERNAME_REGIONS

        for content_type in USERNAME_REGIONS.keys():
            username = self.detect_username_in_image(image, content_type)
            if username:
                return username

        return None
