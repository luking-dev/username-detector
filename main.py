"""
Script principal para detectar nombres de usuario en archivos multimedia
"""

import os
import sys
import logging
from pathlib import Path
from typing import List, Dict
import argparse

# Configurar logging
from config import LOG_LEVEL, LOG_FILE, INPUT_DIR, OUTPUT_DIR
from config import SUPPORTED_IMAGE_FORMATS, SUPPORTED_VIDEO_FORMATS

from modules import ImageProcessor, VideoProcessor, FileOrganizer

# Configurar logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class UsernameDetectorApp:
    def __init__(self, input_dir: str = INPUT_DIR, output_dir: str = OUTPUT_DIR):
        self.input_dir = input_dir
        self.output_dir = output_dir

        # Inicializar procesadores
        self.image_processor = ImageProcessor()
        self.video_processor = VideoProcessor()
        self.file_organizer = FileOrganizer(output_dir)

        # Estadísticas
        self.stats = {
            'total_files': 0,
            'processed_files': 0,
            'successful_detections': 0,
            'failed_detections': 0,
            'errors': 0
        }

    def get_media_files(self) -> List[str]:
        """
        Obtiene todos los archivos multimedia del directorio de entrada
        """
        media_files = []

        if not os.path.exists(self.input_dir):
            logger.error(f"Directorio de entrada no existe: {self.input_dir}")
            return media_files

        for filename in os.listdir(self.input_dir):
            file_path = os.path.join(self.input_dir, filename)

            if os.path.isfile(file_path):
                file_ext = Path(filename).suffix.lower()

                if (file_ext in SUPPORTED_IMAGE_FORMATS or
                    file_ext in SUPPORTED_VIDEO_FORMATS):
                    media_files.append(file_path)

        logger.info(f"Encontrados {len(media_files)} archivos multimedia")
        return media_files

    def is_image_file(self, file_path: str) -> bool:
        """
        Determina si un archivo es una imagen
        """
        ext = Path(file_path).suffix.lower()
        return ext in SUPPORTED_IMAGE_FORMATS

    def is_video_file(self, file_path: str) -> bool:
        """
        Determina si un archivo es un video
        """
        ext = Path(file_path).suffix.lower()
        return ext in SUPPORTED_VIDEO_FORMATS

    def process_file(self, file_path: str) -> bool:
        """
        Procesa un archivo individual
        """
        logger.info(f"Procesando archivo: {file_path}")

        try:
            username = None

            # Procesar según tipo de archivo
            if self.is_image_file(file_path):
                username = self.image_processor.detect_username_in_image_file(file_path)
                # Segundo intento con preprocesamiento alternativo si falla el primero
                if not username:
                    logger.info(f"Reintentando con preprocesamiento alternativo: {file_path}")
                    if hasattr(self.image_processor, 'detect_username_in_image_file_alternative'):
                        username = self.image_processor.detect_username_in_image_file_alternative(file_path)
            elif self.is_video_file(file_path):
                username = self.video_processor.detect_username_in_video_file(file_path)
            else:
                logger.warning(f"Tipo de archivo no soportado: {file_path}")
                return False

            self.stats['processed_files'] += 1

            # Organizar archivo
            if username:
                success = self.file_organizer.move_file_to_user_folder(file_path, username)
                if success:
                    self.stats['successful_detections'] += 1
                    logger.info(f"Archivo procesado exitosamente: {file_path} -> {username}")
                    return True
                else:
                    self.stats['errors'] += 1
                    return False
            else:
                # Mover a carpeta de no procesados
                self.file_organizer.move_to_unprocessed(file_path)
                self.stats['failed_detections'] += 1
                logger.warning(f"No se pudo detectar username en: {file_path}")
                return False

        except Exception as e:
            logger.error(f"Error procesando archivo {file_path}: {e}")
            self.stats['errors'] += 1
            return False

    def process_all_files(self) -> Dict[str, int]:
        """
        Procesa todos los archivos del directorio de entrada
        """
        media_files = self.get_media_files()
        self.stats['total_files'] = len(media_files)

        if not media_files:
            logger.warning("No se encontraron archivos multimedia para procesar")
            return self.stats

        logger.info(f"Iniciando procesamiento de {len(media_files)} archivos")

        for file_path in media_files:
            self.process_file(file_path)

        # Limpiar carpetas vacías
        self.file_organizer.clean_empty_folders()

        # Mostrar estadísticas finales
        self.print_final_stats()

        return self.stats

    def print_final_stats(self):
        """
        Muestra las estadísticas finales del procesamiento
        """
        logger.info("=" * 50)
        logger.info("ESTADÍSTICAS FINALES")
        logger.info("=" * 50)
        logger.info(f"Archivos totales: {self.stats['total_files']}")
        logger.info(f"Archivos procesados: {self.stats['processed_files']}")
        logger.info(f"Detecciones exitosas: {self.stats['successful_detections']}")
        logger.info(f"Detecciones fallidas: {self.stats['failed_detections']}")
        logger.info(f"Errores: {self.stats['errors']}")

        if self.stats['processed_files'] > 0:
            success_rate = (self.stats['successful_detections'] / self.stats['processed_files']) * 100
            logger.info(f"Tasa de éxito: {success_rate:.2f}%")

        # Mostrar estadísticas por carpeta
        folder_stats = self.file_organizer.get_folder_statistics()
        if folder_stats:
            logger.info("\nArchivos por usuario:")
            for folder, count in sorted(folder_stats.items()):
                logger.info(f"  {folder}: {count} archivos")

        logger.info("=" * 50)

    def process_single_file(self, file_path: str) -> str:
        """
        Procesa un solo archivo y devuelve el resultado
        """
        if not os.path.exists(file_path):
            logger.error(f"Archivo no encontrado: {file_path}")
            return "Error: Archivo no encontrado"

        try:
            username = None

            if self.is_image_file(file_path):
                username = self.image_processor.detect_username_in_image_file(file_path)
            elif self.is_video_file(file_path):
                username = self.video_processor.detect_username_in_video_file(file_path)
            else:
                return "Error: Tipo de archivo no soportado"

            return username if username else "No se pudo detectar username"

        except Exception as e:
            logger.error(f"Error procesando archivo {file_path}: {e}")
            return f"Error: {str(e)}"


def main():
    """
    Función principal
    """
    parser = argparse.ArgumentParser(description='Detector de nombres de usuario en archivos multimedia')
    parser.add_argument('--input', '-i', default=INPUT_DIR, help='Directorio de entrada')
    parser.add_argument('--output', '-o', default=OUTPUT_DIR, help='Directorio de salida')
    parser.add_argument('--file', '-f', help='Procesar un archivo específico')
    parser.add_argument('--test', '-t', action='store_true', help='Modo de prueba (no mover archivos)')

    args = parser.parse_args()

    # Crear aplicación
    app = UsernameDetectorApp(args.input, args.output)

    if args.file:
        # Procesar archivo individual
        result = app.process_single_file(args.file)
        print(f"Resultado: {result}")
    else:
        # Procesar todos los archivos
        stats = app.process_all_files()

        # Mostrar resumen
        print(f"\nProcesamiento completado:")
        print(f"  - {stats['successful_detections']} archivos organizados")
        print(f"  - {stats['failed_detections']} archivos no procesados")
        print(f"  - {stats['errors']} errores")


if __name__ == "__main__":
    main()
