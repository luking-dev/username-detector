"""
Módulo para gestionar archivos multimedia y organizar por carpetas
"""

import shutil
from pathlib import Path
from typing import List, Dict
import logging

# Configurar logging
logger = logging.getLogger(__name__)


class FileManager:
    """Clase para gestionar archivos multimedia"""

    # Extensiones de archivo soportadas
    IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
    VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv', '.webm', '.m4v'}

    def __init__(self, input_dir: str, output_dir: str):
        """
        Inicializar el gestor de archivos

        Args:
            input_dir: Directorio de archivos de entrada
            output_dir: Directorio de salida para organizar archivos
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)

        # Crear directorios si no existen
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def get_multimedia_files(self) -> List[Path]:
        """
        Obtener lista de archivos multimedia en el directorio de entrada

        Returns:
            Lista de rutas de archivos multimedia
        """
        multimedia_files = []

        for file_path in self.input_dir.iterdir():
            if file_path.is_file():
                extension = file_path.suffix.lower()
                if extension in self.IMAGE_EXTENSIONS or extension in self.VIDEO_EXTENSIONS:
                    multimedia_files.append(file_path)

        logger.info(f"Encontrados {len(multimedia_files)} archivos multimedia")
        return multimedia_files

    def is_image(self, file_path: Path) -> bool:
        """
        Verificar si un archivo es una imagen

        Args:
            file_path: Ruta del archivo

        Returns:
            True si es una imagen, False en caso contrario
        """
        return file_path.suffix.lower() in self.IMAGE_EXTENSIONS

    def is_video(self, file_path: Path) -> bool:
        """
        Verificar si un archivo es un video

        Args:
            file_path: Ruta del archivo

        Returns:
            True si es un video, False en caso contrario
        """
        return file_path.suffix.lower() in self.VIDEO_EXTENSIONS

    def create_user_directory(self, username: str) -> Path:
        """
        Crear directorio para un usuario específico

        Args:
            username: Nombre de usuario

        Returns:
            Ruta del directorio creado
        """
        # Limpiar nombre de usuario para usar como nombre de carpeta
        clean_username = self.sanitize_folder_name(username)
        user_dir = self.output_dir / clean_username
        user_dir.mkdir(parents=True, exist_ok=True)

        return user_dir

    def sanitize_folder_name(self, name: str) -> str:
        """
        Limpiar nombre para usar como nombre de carpeta

        Args:
            name: Nombre original

        Returns:
            Nombre limpio para usar como carpeta
        """
        # Remover caracteres no válidos para nombres de carpeta
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            name = name.replace(char, '_')

        # Limitar longitud
        if len(name) > 100:
            name = name[:100]

        return name.strip()

    def move_file_to_user_folder(self, file_path: Path, username: str) -> bool:
        """
        Mover archivo a la carpeta del usuario

        Args:
            file_path: Ruta del archivo original
            username: Nombre de usuario

        Returns:
            True si se movió exitosamente, False en caso contrario
        """
        try:
            # Crear directorio del usuario
            user_dir = self.create_user_directory(username)

            # Ruta de destino
            destination = user_dir / file_path.name

            # Si ya existe un archivo con el mismo nombre, agregar sufijo
            counter = 1
            while destination.exists():
                name_parts = file_path.stem, counter, file_path.suffix
                destination = user_dir / f"{name_parts[0]}_{name_parts[1]}{name_parts[2]}"
                counter += 1

            # Mover archivo
            shutil.move(str(file_path), str(destination))
            logger.info(f"Archivo movido: {file_path.name} -> {username}/{destination.name}")

            return True

        except Exception as e:
            logger.error(f"Error al mover archivo {file_path.name}: {str(e)}")
            return False

    def move_unprocessed_files(self, failed_files: List[Path]) -> None:
        """
        Mover archivos que no se pudieron procesar a una carpeta especial

        Args:
            failed_files: Lista de archivos que fallaron
        """
        if not failed_files:
            return

        # Crear carpeta para archivos no procesados
        unprocessed_dir = self.output_dir / "unprocessed"
        unprocessed_dir.mkdir(parents=True, exist_ok=True)

        for file_path in failed_files:
            try:
                destination = unprocessed_dir / file_path.name

                # Manejar duplicados
                counter = 1
                while destination.exists():
                    name_parts = file_path.stem, counter, file_path.suffix
                    destination = unprocessed_dir / f"{name_parts[0]}_{name_parts[1]}{name_parts[2]}"
                    counter += 1

                shutil.move(str(file_path), str(destination))
                logger.info(f"Archivo no procesado movido: {file_path.name} -> unprocessed/{destination.name}")

            except Exception as e:
                logger.error(f"Error al mover archivo no procesado {file_path.name}: {str(e)}")

    def get_processing_stats(self) -> Dict[str, int]:
        """
        Obtener estadísticas de procesamiento

        Returns:
            Diccionario con estadísticas
        """
        stats = {
            'total_users': 0,
            'total_files': 0,
            'unprocessed_files': 0
        }

        # Contar carpetas de usuarios (excluir 'unprocessed')
        for item in self.output_dir.iterdir():
            if item.is_dir() and item.name != 'unprocessed':
                stats['total_users'] += 1
                # Contar archivos en cada carpeta de usuario
                for file_item in item.iterdir():
                    if file_item.is_file():
                        stats['total_files'] += 1

        # Contar archivos no procesados
        unprocessed_dir = self.output_dir / "unprocessed"
        if unprocessed_dir.exists():
            for file_item in unprocessed_dir.iterdir():
                if file_item.is_file():
                    stats['unprocessed_files'] += 1

        return stats
