# Detector de Nombres de Usuario en Archivos Multimedia

Sistema automático para detectar nombres de usuario en archivos multimedia de Instagram y organizarlos en carpetas por usuario.

## 🎯 Características

- **Detección automática**: Identifica nombres de usuario en imágenes y videos
- **Múltiples formatos**: Soporta JPG, PNG, WebP, MP4, MOV, AVI, MKV
- **Organización automática**: Crea carpetas por usuario y mueve archivos
- **Procesamiento inteligente**: Utiliza OCR y múltiples regiones de búsqueda
- **Estadísticas detalladas**: Reportes de procesamiento y éxito
- **Manejo de errores**: Archivos no procesados van a carpeta especial

## 🛠️ Instalación

### Requisitos previos

1. **Python 3.7+**
2. **Tesseract OCR** (para reconocimiento de texto)
   - macOS: `brew install tesseract`
   - Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
   - Windows: [Descargar desde aquí](https://github.com/UB-Mannheim/tesseract/wiki)

### Instalación automática

```bash
# Hacer ejecutable el script de instalación
chmod +x install.sh

# Ejecutar instalación
./install.sh
```

### Instalación manual

```bash
# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Crear directorios
mkdir -p input output temp
```

## 📁 Estructura del proyecto

```
username-detector/
├── config.py              # Configuración del sistema
├── main.py                # Script principal
├── requirements.txt       # Dependencias
├── install.sh            # Script de instalación
├── README.md             # Este archivo
├── modules/               # Módulos del sistema
│   ├── __init__.py
│   ├── text_detector.py  # Detección de texto OCR
│   ├── image_processor.py # Procesamiento de imágenes
│   ├── video_processor.py # Procesamiento de videos
│   └── file_organizer.py  # Organización de archivos
├── input/                 # Archivos de entrada
├── output/                # Archivos organizados
└── temp/                  # Archivos temporales
```

## 🚀 Uso

### Procesamiento básico

1. **Colocar archivos**: Copia tus archivos multimedia en la carpeta `input/`
2. **Ejecutar**: `python3 main.py`
3. **Resultados**: Los archivos organizados aparecerán en `output/`

### Comandos avanzados

```bash
# Procesar archivo específico
python3 main.py --file ruta/archivo.jpg

# Usar directorios personalizados
python3 main.py --input /ruta/entrada --output /ruta/salida

# Modo de prueba (solo detectar, no mover archivos)
python3 main.py --test

# Ver ayuda
python3 main.py --help
```

### Ejemplo de salida

```
output/
├── usuario1/
│   ├── IMG_001.jpg
│   ├── VID_001.mp4
│   └── story_001.jpg
├── usuario2/
│   ├── IMG_002.jpg
│   └── reel_001.mp4
└── _unprocessed/
    ├── archivo_sin_username.jpg
    └── archivo_corrupto.mp4
```

## ⚙️ Configuración

### Regiones de búsqueda

El sistema busca nombres de usuario en diferentes regiones según el tipo de contenido:

```python
USERNAME_REGIONS = {
    'story': {
        'x': 0.05,      # 5% desde la izquierda
        'y': 0.02,      # 2% desde arriba
        'width': 0.4,   # 40% del ancho
        'height': 0.08  # 8% de la altura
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
```

### Configuración de OCR

```python
OCR_CONFIG = {
    'lang': 'eng',          # Idioma
    'oem': 3,               # Motor OCR
    'psm': 13,               # Modo de segmentación
    'config': '--psm 13'     # Configuración adicional
}
```

### Patrones de username

```python
TEXT_PROCESSING = {
    'min_confidence': 30,                    # Confianza mínima OCR
    'username_pattern': r'^[a-zA-Z0-9._]{1,30}$',  # Patrón válido
    'min_username_length': 3,                # Longitud mínima
    'max_username_length': 30                # Longitud máxima
}
```

## 📊 Monitoreo y logs

El sistema genera logs detallados en `username_detector.log`:

```
2024-01-15 10:30:15 - INFO - Encontrados 25 archivos multimedia
2024-01-15 10:30:20 - INFO - Username detectado: usuario123
2024-01-15 10:30:25 - INFO - Archivo procesado exitosamente: img.jpg -> usuario123
```

### Estadísticas finales

```
==================================================
ESTADÍSTICAS FINALES
==================================================
Archivos totales: 25
Archivos procesados: 23
Detecciones exitosas: 20
Detecciones fallidas: 3
Errores: 2
Tasa de éxito: 87.00%

Archivos por usuario:
  usuario1: 8 archivos
  usuario2: 5 archivos
  usuario3: 7 archivos
==================================================
```

## 🔧 Personalización

### Agregar nuevos formatos

Edita `config.py`:

```python
SUPPORTED_IMAGE_FORMATS = ['.jpg', '.jpeg', '.png', '.webp', '.bmp']
SUPPORTED_VIDEO_FORMATS = ['.mp4', '.mov', '.avi', '.mkv', '.flv']
```

### Ajustar regiones de búsqueda

Modifica las coordenadas en `USERNAME_REGIONS` según tus necesidades específicas.

### Mejorar detección de texto

Ajusta parámetros en `TEXT_PROCESSING` para mejor precisión.

## 🐛 Solución de problemas

### Tesseract no encontrado

```bash
# Verificar instalación
tesseract --version

# Instalar si no está disponible
brew install tesseract  # macOS
sudo apt-get install tesseract-ocr  # Ubuntu
```

### Problemas de permisos

```bash
# Dar permisos de ejecución
chmod +x main.py
chmod +x install.sh
```

### Errores de dependencias

```bash
# Reinstalar dependencias
pip install --upgrade -r requirements.txt
```

### Archivos no procesados

Los archivos que no se pueden procesar van a `output/_unprocessed/`. Revisa los logs para identificar el problema.

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la licencia MIT. Ver archivo LICENSE para más detalles.

## 🚨 Limitaciones

- La detección depende de la calidad de la imagen
- Funciona mejor con texto horizontal
- Requiere que el username sea visible en las regiones definidas
- No procesa archivos protegidos por contraseña

## 🔮 Roadmap

- [ ] Soporte para más idiomas en OCR
- [ ] Detección de texto rotado
- [ ] Interfaz gráfica
- [ ] Procesamiento por lotes mejorado
- [ ] Integración con APIs de redes sociales
- [ ] Machine Learning para mejor detección
