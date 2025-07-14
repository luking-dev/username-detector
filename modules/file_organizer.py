"""
Módulo para organizar archivos por nombre de usuario
"""

import os
import shutil
from typing import Dict, List, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class FileOrganizer:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        self.ensure_output_dir()
        
    def ensure_output_dir(self):
        """
        Asegura que el directorio de salida exista
        """
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            
    def create_user_folder(self, username: str) -> str:
        """
        Crea una carpeta para un usuario específico
        """
        # Sanitizar nombre de usuario para usar como nombre de carpeta
        safe_username = self.sanitize_folder_name(username)
        user_folder = os.path.join(self.output_dir, safe_username)
        
        if not os.path.exists(user_folder):
            os.makedirs(user_folder)
            logger.info(f"Creada carpeta para usuario: {user_folder}")
            
        return user_folder
    
    def sanitize_folder_name(self, name: str) -> str:
        """
        Sanitiza un nombre para usar como nombre de carpeta
        """
        # Caracteres no permitidos en nombres de carpeta
        invalid_chars = '<>:"/\\|?*'
        
        sanitized = name
        for char in invalid_chars:
            sanitized = sanitized.replace(char, '_')
            
        # Limitar longitud
        sanitized = sanitized[:50]
        
        # Asegurar que no esté vacío
        if not sanitized:
            sanitized = "unknown_user"
            
        return sanitized
    
    def move_file_to_user_folder(self, file_path: str, username: str) -> bool:
        """
        Mueve un archivo a la carpeta del usuario correspondiente
        """
        try:
            # Crear carpeta del usuario
            user_folder = self.create_user_folder(username)
            
            # Obtener nombre del archivo
            filename = os.path.basename(file_path)
            destination = os.path.join(user_folder, filename)
            
            # Manejar archivos duplicados
            if os.path.exists(destination):
                destination = self.get_unique_filename(destination)
                
            # Mover archivo
            shutil.move(file_path, destination)
            logger.info(f"Movido {file_path} -> {destination}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error moviendo archivo {file_path}: {e}")
            return False
    
    def copy_file_to_user_folder(self, file_path: str, username: str) -> bool:
        """
        Copia un archivo a la carpeta del usuario (mantiene original)
        """
        try:
            # Crear carpeta del usuario
            user_folder = self.create_user_folder(username)
            
            # Obtener nombre del archivo
            filename = os.path.basename(file_path)
            destination = os.path.join(user_folder, filename)
            
            # Manejar archivos duplicados
            if os.path.exists(destination):
                destination = self.get_unique_filename(destination)
                
            # Copiar archivo
            shutil.copy2(file_path, destination)
            logger.info(f"Copiado {file_path} -> {destination}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error copiando archivo {file_path}: {e}")
            return False
    
    def get_unique_filename(self, filepath: str) -> str:
        """
        Genera un nombre único para evitar sobrescribir archivos
        """
        base_path = Path(filepath)
        counter = 1
        
        while base_path.exists():
            stem = base_path.stem
            suffix = base_path.suffix
            parent = base_path.parent
            
            new_name = f"{stem}_{counter}{suffix}"
            base_path = parent / new_name
            counter += 1
            
        return str(base_path)
    
    def move_to_unprocessed(self, file_path: str) -> bool:
        """
        Mueve archivos que no se pudieron procesar a una carpeta especial
        """
        try:
            unprocessed_folder = os.path.join(self.output_dir, "_unprocessed")
            if not os.path.exists(unprocessed_folder):
                os.makedirs(unprocessed_folder)
                
            filename = os.path.basename(file_path)
            destination = os.path.join(unprocessed_folder, filename)
            
            if os.path.exists(destination):
                destination = self.get_unique_filename(destination)
                
            shutil.move(file_path, destination)
            logger.info(f"Movido archivo no procesado: {file_path} -> {destination}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error moviendo archivo no procesado {file_path}: {e}")
            return False
    
    def get_folder_statistics(self) -> Dict[str, int]:
        """
        Obtiene estadísticas de archivos por carpeta
        """
        stats = {}
        
        if not os.path.exists(self.output_dir):
            return stats
            
        for folder_name in os.listdir(self.output_dir):
            folder_path = os.path.join(self.output_dir, folder_name)
            if os.path.isdir(folder_path):
                file_count = len([f for f in os.listdir(folder_path) 
                                if os.path.isfile(os.path.join(folder_path, f))])
                stats[folder_name] = file_count
                
        return stats
    
    def clean_empty_folders(self):
        """
        Elimina carpetas vacías del directorio de salida
        """
        if not os.path.exists(self.output_dir):
            return
            
        for folder_name in os.listdir(self.output_dir):
            folder_path = os.path.join(self.output_dir, folder_name)
            if os.path.isdir(folder_path):
                try:
                    if not os.listdir(folder_path):  # Carpeta vacía
                        os.rmdir(folder_path)
                        logger.info(f"Eliminada carpeta vacía: {folder_path}")
                except Exception as e:
                    logger.error(f"Error eliminando carpeta vacía {folder_path}: {e}")
