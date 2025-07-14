#!/bin/bash

# Script de instalación para el detector de nombres de usuario

echo "=== Instalación del Detector de Nombres de Usuario ==="
echo

# Verificar que Python esté instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 no está instalado. Por favor instálalo primero."
    exit 1
fi

echo "✅ Python3 encontrado"

# Verificar que pip esté instalado
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 no está instalado. Por favor instálalo primero."
    exit 1
fi

echo "✅ pip3 encontrado"

# Crear entorno virtual (opcional pero recomendado)
echo "🔧 Creando entorno virtual..."
python3 -m venv .venv

# Activar entorno virtual
echo "🔧 Activando entorno virtual..."
source .venv/bin/activate

# Actualizar pip
echo "🔧 Actualizando pip..."
pip install --upgrade pip

# Instalar dependencias
echo "📦 Instalando dependencias..."
pip install -r requirements.txt

# Verificar instalación de Tesseract
echo "🔧 Verificando Tesseract OCR..."
if ! command -v tesseract &> /dev/null; then
    echo "⚠️  Tesseract OCR no está instalado."
    echo "   Por favor instálalo usando:"
    echo "   - macOS: brew install tesseract"
    echo "   - Ubuntu/Debian: sudo apt-get install tesseract-ocr"
    echo "   - CentOS/RHEL: sudo yum install tesseract"
    echo "   - Windows: Descargar desde https://github.com/UB-Mannheim/tesseract/wiki"
else
    echo "✅ Tesseract OCR encontrado"
fi

# Crear directorios necesarios
echo "📁 Creando directorios..."
mkdir -p input
mkdir -p output
mkdir -p temp

# Configurar permisos
echo "🔐 Configurando permisos..."
chmod +x main.py

echo
echo "✅ Instalación completada!"
echo
echo "📖 Para usar el detector:"
echo "   1. Coloca tus archivos multimedia en la carpeta 'input/'"
echo "   2. Ejecuta: python3 main.py"
echo "   3. Los archivos organizados aparecerán en 'output/'"
echo
echo "📖 Comandos útiles:"
echo "   - Procesar archivo específico: python3 main.py --file ruta/archivo.jpg"
echo "   - Ayuda: python3 main.py --help"
echo
echo "🔧 Para activar el entorno virtual en el futuro:"
echo "   source .venv/bin/activate"
