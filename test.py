#!/usr/bin/env python3
"""
Script de prueba para el detector de nombres de usuario
"""

import sys
from pathlib import Path
import tempfile
import shutil
from PIL import Image, ImageDraw, ImageFont

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from text_detector import TextDetector


def create_test_image(username: str, width: int = 800, height: int = 600) -> str:
    """
    Crear una imagen de prueba con un nombre de usuario en la esquina superior izquierda
    
    Args:
        username: Nombre de usuario a incluir
        width: Ancho de la imagen
        height: Alto de la imagen
        
    Returns:
        Ruta del archivo de imagen creado
    """
    # Crear imagen
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    # Intentar usar fuente del sistema
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
        except:
            font = ImageFont.load_default()
    
    # Dibujar nombre de usuario en esquina superior izquierda
    draw.text((20, 20), username, fill='black', font=font)
    
    # Guardar imagen temporal
    temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
    img.save(temp_file.name)
    
    return temp_file.name


def test_text_detection():
    """Probar la detección de texto"""
    
    print("🧪 Probando detección de texto...")
    
    # Crear detector
    detector = TextDetector()
    
    # Nombres de usuario de prueba
    test_usernames = [
        "usuario_test",
        "test.user",
        "testuser123",
        "user_name_long",
        "u"  # Demasiado corto, debería fallar
    ]
    
    results = []
    
    for username in test_usernames:
        print(f"\n🔍 Probando detección de: '{username}'")
        
        # Crear imagen de prueba
        test_image = create_test_image(username)
        
        try:
            # Detectar texto
            detected = detector.detect_text_in_image(test_image)
            
            if detected:
                if detected == username:
                    print(f"✅ Éxito: Detectado correctamente '{detected}'")
                    results.append(('success', username, detected))
                else:
                    print(f"⚠️  Detectado pero diferente: '{detected}' (esperado: '{username}')")
                    results.append(('partial', username, detected))
            else:
                print(f"❌ No se detectó texto")
                results.append(('fail', username, None))
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            results.append(('error', username, str(e)))
        
        finally:
            # Limpiar archivo temporal
            Path(test_image).unlink(missing_ok=True)
    
    # Mostrar resumen
    print("\n" + "="*50)
    print("📊 RESUMEN DE PRUEBAS")
    print("="*50)
    
    success_count = sum(1 for r in results if r[0] == 'success')
    partial_count = sum(1 for r in results if r[0] == 'partial')
    fail_count = sum(1 for r in results if r[0] == 'fail')
    error_count = sum(1 for r in results if r[0] == 'error')
    
    print(f"✅ Exitosos: {success_count}")
    print(f"⚠️  Parciales: {partial_count}")
    print(f"❌ Fallidos: {fail_count}")
    print(f"💥 Errores: {error_count}")
    
    if results:
        success_rate = (success_count / len(results)) * 100
        print(f"📈 Tasa de éxito: {success_rate:.1f}%")


def test_corner_extraction():
    """Probar extracción de esquina"""
    
    print("\n🧪 Probando extracción de esquina...")
    
    detector = TextDetector()
    
    # Crear imagen de prueba
    test_image = create_test_image("test_corner", 800, 600)
    
    try:
        import cv2
        
        # Cargar imagen
        img = cv2.imread(test_image)
        print(f"📐 Imagen original: {img.shape}")
        
        # Extraer esquina
        corner = detector.extract_corner_region(img, 0.25)
        print(f"📐 Esquina extraída: {corner.shape}")
        
        # Verificar que la esquina sea más pequeña
        if corner.shape[0] < img.shape[0] and corner.shape[1] < img.shape[1]:
            print("✅ Extracción de esquina exitosa")
        else:
            print("❌ Error en extracción de esquina")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    finally:
        Path(test_image).unlink(missing_ok=True)


if __name__ == "__main__":
    print("🚀 Iniciando pruebas del Username Detector")
    print("="*50)
    
    try:
        test_corner_extraction()
        test_text_detection()
        
        print("\n🎉 Pruebas completadas")
        
    except Exception as e:
        print(f"\n💥 Error general en pruebas: {str(e)}")
        sys.exit(1)
