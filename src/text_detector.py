"""
Módulo para detectar texto en la esquina superior izquierda de imágenes y videos
"""

import cv2
import pytesseract
import numpy as np
import logging
from typing import Optional

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextDetector:
    """Clase para detectar texto en imágenes usando OCR"""

    def __init__(self, tesseract_cmd: Optional[str] = None):
        """
        Inicializar el detector de texto

        Args:
            tesseract_cmd: Ruta al ejecutable de tesseract (opcional)
        """
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

        # Configuración de OCR optimizada para nombres de usuario
        self.ocr_config = '--oem 3 --psm 4 -c tessedit_char_whitelist=abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._'

    def extract_corner_region(self, image: np.ndarray, corner_size: float = 0.25) -> np.ndarray:
        """
        Extraer la región de la esquina superior izquierda de la imagen

        Args:
            image: Imagen en formato numpy array
            corner_size: Porcentaje del tamaño de la imagen para la esquina (0.0 a 1.0)

        Returns:
            Región extraída de la esquina superior izquierda
        """
        height, width = image.shape[:2]
        corner_height = int(height * corner_size)
        corner_width = int(width * corner_size)

        # Extraer esquina superior izquierda
        corner_region = image[0:corner_height, 0:corner_width]

        return corner_region

    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocesar la imagen para mejorar la detección de texto

        Args:
            image: Imagen en formato numpy array

        Returns:
            Imagen preprocesada
        """
        # Convertir a escala de grises si es necesario
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Aplicar filtro bilateral para reducir ruido manteniendo los bordes
        denoised = cv2.bilateralFilter(gray, 9, 75, 75)

        # Aplicar umbralización adaptativa para manejar diferentes condiciones de iluminación
        thresh = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )

        # Aplicar operaciones morfológicas para limpiar el texto
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

        return cleaned

    def detect_text_in_image(self, image_path: str) -> Optional[str]:
        """
        Detectar texto en una imagen

        Args:
            image_path: Ruta a la imagen

        Returns:
            Texto detectado o None si no se encuentra texto
        """
        try:
            # Cargar imagen
            image = cv2.imread(image_path)
            if image is None:
                logger.error(f"No se pudo cargar la imagen: {image_path}")
                return None

            # Extraer región de la esquina superior izquierda
            corner_region = self.extract_corner_region(image)

            # Preprocesar la imagen
            processed_image = self.preprocess_image(corner_region)

            # Aplicar OCR
            text = pytesseract.image_to_string(processed_image, config=self.ocr_config)

            # Limpiar y procesar el texto
            cleaned_text = self.clean_username(text)

            if cleaned_text:
                logger.info(f"Texto detectado en {image_path}: {cleaned_text}")
                return cleaned_text
            else:
                logger.warning(f"No se detectó texto válido en {image_path}")
                return None

        except Exception as e:
            logger.error(f"Error al procesar imagen {image_path}: {str(e)}")
            return None

    def detect_text_in_video(self, video_path: str, frame_sample_rate: int = 30) -> Optional[str]:
        """
        Detectar texto en un video tomando muestras de frames

        Args:
            video_path: Ruta al video
            frame_sample_rate: Tomar un frame cada N frames

        Returns:
            Texto detectado o None si no se encuentra texto
        """
        try:
            # Abrir video
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                logger.error(f"No se pudo abrir el video: {video_path}")
                return None

            frame_count = 0
            detected_texts = []

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Procesar solo algunos frames para eficiencia
                if frame_count % frame_sample_rate == 0:
                    # Extraer región de la esquina superior izquierda
                    corner_region = self.extract_corner_region(frame)

                    # Preprocesar la imagen
                    processed_frame = self.preprocess_image(corner_region)

                    # Aplicar OCR
                    text = pytesseract.image_to_string(processed_frame, config=self.ocr_config)
                    cleaned_text = self.clean_username(text)

                    if cleaned_text:
                        detected_texts.append(cleaned_text)

                frame_count += 1

                # Limitar a los primeros 300 frames para eficiencia
                if frame_count > 300:
                    break

            cap.release()

            # Devolver el texto más común detectado
            if detected_texts:
                most_common = max(set(detected_texts), key=detected_texts.count)
                logger.info(f"Texto detectado en video {video_path}: {most_common}")
                return most_common
            else:
                logger.warning(f"No se detectó texto válido en video {video_path}")
                return None

        except Exception as e:
            logger.error(f"Error al procesar video {video_path}: {str(e)}")
            return None

    def clean_username(self, text: str) -> Optional[str]:
        """
        Limpiar y validar el texto detectado como nombre de usuario

        Args:
            text: Texto crudo detectado por OCR

        Returns:
            Nombre de usuario limpio o None si no es válido
        """
        if not text:
            return None

        # Limpiar el texto
        cleaned = text.strip().replace('\n', '').replace('\r', '')

        # Remover caracteres especiales excepto . y _
        cleaned = ''.join(char for char in cleaned if char.isalnum() or char in '._')

        # Validar formato de nombre de usuario de Instagram
        if (len(cleaned) >= 2 and
            len(cleaned) <= 30 and
            cleaned.replace('.', '').replace('_', '').isalnum()):
            return cleaned

        return None
