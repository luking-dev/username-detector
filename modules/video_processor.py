"""
Módulo para procesar archivos de video
"""

import cv2
import numpy as np
import os
from typing import Optional, List
import logging
from .text_detector import TextDetector

logger = logging.getLogger(__name__)

class VideoProcessor:
    def __init__(self):
        self.text_detector = TextDetector()
        
    def extract_frames(self, video_path: str, max_frames: int = 10, frame_interval: int = 30) -> List[np.ndarray]:
        """
        Extrae frames representativos del video
        """
        frames = []
        
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                logger.error(f"No se pudo abrir el video: {video_path}")
                return frames
                
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            logger.info(f"Procesando video: {video_path} - {total_frames} frames, {fps:.2f} FPS")
            
            frame_count = 0
            extracted_count = 0
            
            while cap.isOpened() and extracted_count < max_frames:
                ret, frame = cap.read()
                if not ret:
                    break
                    
                # Extraer frame cada 'frame_interval' frames
                if frame_count % frame_interval == 0:
                    frames.append(frame)
                    extracted_count += 1
                    
                frame_count += 1
                
            cap.release()
            logger.info(f"Extraídos {len(frames)} frames del video")
            
        except Exception as e:
            logger.error(f"Error procesando video {video_path}: {e}")
            
        return frames
    
    def detect_username_in_video_file(self, video_path: str) -> Optional[str]:
        """
        Detecta el nombre de usuario en un archivo de video
        """
        from config import VIDEO_CONFIG
        
        # Extraer frames
        frames = self.extract_frames(
            video_path, 
            max_frames=VIDEO_CONFIG['max_frames'],
            frame_interval=VIDEO_CONFIG['frame_interval']
        )
        
        if not frames:
            return None
            
        # Intentar detectar username en cada frame
        username_candidates = {}
        
        for i, frame in enumerate(frames):
            try:
                username = self.text_detector.detect_username_with_multiple_regions(frame)
                if username:
                    if username in username_candidates:
                        username_candidates[username] += 1
                    else:
                        username_candidates[username] = 1
                        
                    logger.info(f"Username detectado en frame {i}: {username}")
                    
            except Exception as e:
                logger.error(f"Error procesando frame {i}: {e}")
                continue
        
        # Seleccionar el username más frecuente
        if username_candidates:
            best_username = max(username_candidates, key=username_candidates.get)
            confidence = username_candidates[best_username] / len(frames)
            
            logger.info(f"Username más probable: {best_username} (confianza: {confidence:.2f})")
            return best_username
            
        logger.warning(f"No se pudo detectar username en el video: {video_path}")
        return None
    
    def get_video_info(self, video_path: str) -> dict:
        """
        Obtiene información básica del video
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return {}
                
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            duration = frame_count / fps if fps > 0 else 0
            
            cap.release()
            
            return {
                'fps': fps,
                'frame_count': frame_count,
                'width': width,
                'height': height,
                'duration': duration,
                'size': os.path.getsize(video_path)
            }
            
        except Exception as e:
            logger.error(f"Error obteniendo info del video {video_path}: {e}")
            return {}
    
    def extract_thumbnail(self, video_path: str, output_path: str, frame_number: int = 0) -> bool:
        """
        Extrae una miniatura del video
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return False
                
            # Ir al frame específico
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ret, frame = cap.read()
            
            if ret:
                cv2.imwrite(output_path, frame)
                cap.release()
                return True
                
            cap.release()
            return False
            
        except Exception as e:
            logger.error(f"Error extrayendo thumbnail de {video_path}: {e}")
            return False
