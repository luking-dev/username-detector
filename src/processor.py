"""
Módulo principal para procesar archivos multimedia y detectar nombres de usuario
"""

import logging
from pathlib import Path
from typing import Dict, List
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

from .text_detector import TextDetector
from .file_manager import FileManager

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class UsernameDetectorProcessor:
    """Procesador principal para detectar nombres de usuario en archivos multimedia"""

    def __init__(self, input_dir: str, output_dir: str, max_workers: int = 4):
        """
        Inicializar el procesador

        Args:
            input_dir: Directorio de archivos de entrada
            output_dir: Directorio de salida
            max_workers: Número máximo de hilos para procesamiento paralelo
        """
        self.text_detector = TextDetector()
        self.file_manager = FileManager(input_dir, output_dir)
        self.max_workers = max_workers

        # Estadísticas de procesamiento
        self.stats = {
            'processed': 0,
            'successful': 0,
            'failed': 0,
            'start_time': None,
            'end_time': None
        }

    def process_single_file(self, file_path: Path) -> Dict[str, any]:
        """
        Procesar un archivo individual

        Args:
            file_path: Ruta del archivo

        Returns:
            Diccionario con resultado del procesamiento
        """
        result = {
            'file_path': file_path,
            'username': None,
            'success': False,
            'error': None
        }

        try:
            logger.info(f"Procesando archivo: {file_path.name}")

            # Determinar si es imagen o video
            if self.file_manager.is_image(file_path):
                username = self.text_detector.detect_text_in_image(str(file_path))
            elif self.file_manager.is_video(file_path):
                username = self.text_detector.detect_text_in_video(str(file_path))
            else:
                raise ValueError(f"Tipo de archivo no soportado: {file_path.suffix}")

            if username:
                # Mover archivo a carpeta del usuario
                success = self.file_manager.move_file_to_user_folder(file_path, username)
                result.update({
                    'username': username,
                    'success': success
                })

                if success:
                    logger.info(f"✓ Archivo procesado exitosamente: {file_path.name} -> {username}")
                else:
                    logger.error(f"✗ Error al mover archivo: {file_path.name}")
                    result['error'] = "Error al mover archivo"
            else:
                logger.warning(f"⚠ No se detectó nombre de usuario en: {file_path.name}")
                result['error'] = "No se detectó nombre de usuario"

        except Exception as e:
            logger.error(f"✗ Error procesando archivo {file_path.name}: {str(e)}")
            result['error'] = str(e)

        return result

    def process_all_files(self, use_parallel: bool = True) -> Dict[str, any]:
        """
        Procesar todos los archivos multimedia

        Args:
            use_parallel: Si usar procesamiento paralelo

        Returns:
            Diccionario con resultados del procesamiento
        """
        logger.info("Iniciando procesamiento de archivos multimedia")
        self.stats['start_time'] = time.time()

        # Obtener lista de archivos
        multimedia_files = self.file_manager.get_multimedia_files()

        if not multimedia_files:
            logger.warning("No se encontraron archivos multimedia para procesar")
            return {
                'total_files': 0,
                'successful': 0,
                'failed': 0,
                'results': [],
                'processing_time': 0
            }

        results = []
        failed_files = []

        if use_parallel and len(multimedia_files) > 1:
            # Procesamiento paralelo
            logger.info(f"Procesando {len(multimedia_files)} archivos en paralelo ({self.max_workers} hilos)")

            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                # Enviar trabajos
                future_to_file = {
                    executor.submit(self.process_single_file, file_path): file_path
                    for file_path in multimedia_files
                }

                # Recopilar resultados
                for future in as_completed(future_to_file):
                    result = future.result()
                    results.append(result)

                    self.stats['processed'] += 1

                    if result['success']:
                        self.stats['successful'] += 1
                    else:
                        self.stats['failed'] += 1
                        failed_files.append(result['file_path'])

                    # Mostrar progreso
                    progress = (self.stats['processed'] / len(multimedia_files)) * 100
                    logger.info(f"Progreso: {progress:.1f}% ({self.stats['processed']}/{len(multimedia_files)})")

        else:
            # Procesamiento secuencial
            logger.info(f"Procesando {len(multimedia_files)} archivos secuencialmente")

            for i, file_path in enumerate(multimedia_files):
                result = self.process_single_file(file_path)
                results.append(result)

                self.stats['processed'] += 1

                if result['success']:
                    self.stats['successful'] += 1
                else:
                    self.stats['failed'] += 1
                    failed_files.append(result['file_path'])

                # Mostrar progreso
                progress = ((i + 1) / len(multimedia_files)) * 100
                logger.info(f"Progreso: {progress:.1f}% ({i + 1}/{len(multimedia_files)})")

        # Mover archivos fallidos
        if failed_files:
            logger.info(f"Moviendo {len(failed_files)} archivos no procesados")
            self.file_manager.move_unprocessed_files(failed_files)

        # Calcular tiempo de procesamiento
        self.stats['end_time'] = time.time()
        processing_time = self.stats['end_time'] - self.stats['start_time']

        # Obtener estadísticas finales
        file_stats = self.file_manager.get_processing_stats()

        # Resumen final
        summary = {
            'total_files': len(multimedia_files),
            'successful': self.stats['successful'],
            'failed': self.stats['failed'],
            'processing_time': processing_time,
            'results': results,
            'file_stats': file_stats
        }

        logger.info("=" * 50)
        logger.info("RESUMEN DE PROCESAMIENTO")
        logger.info("=" * 50)
        logger.info(f"Total de archivos procesados: {summary['total_files']}")
        logger.info(f"Exitosos: {summary['successful']}")
        logger.info(f"Fallidos: {summary['failed']}")
        logger.info(f"Tiempo de procesamiento: {processing_time:.2f} segundos")
        logger.info(f"Usuarios únicos encontrados: {file_stats['total_users']}")
        logger.info(f"Archivos organizados: {file_stats['total_files']}")
        logger.info(f"Archivos no procesados: {file_stats['unprocessed_files']}")

        return summary

    def get_detected_usernames(self) -> List[str]:
        """
        Obtener lista de nombres de usuario detectados

        Returns:
            Lista de nombres de usuario únicos
        """
        usernames = []

        for item in self.file_manager.output_dir.iterdir():
            if item.is_dir() and item.name != 'unprocessed':
                usernames.append(item.name)

        return sorted(usernames)

    def get_user_files(self, username: str) -> List[Path]:
        """
        Obtener archivos de un usuario específico

        Args:
            username: Nombre de usuario

        Returns:
            Lista de archivos del usuario
        """
        user_dir = self.file_manager.output_dir / username

        if not user_dir.exists():
            return []

        return [f for f in user_dir.iterdir() if f.is_file()]
