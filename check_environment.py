"""
Script de verificación del entorno
Comprueba que todas las dependencias necesarias estén instaladas y disponibles
"""

import sys
import subprocess
import shutil
from pathlib import Path


def check_python_version():
    """Verifica que Python 3.8+ esté instalado"""
    print("Verificando versión de Python...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} instalado correctamente")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} detectado")
        print("  Se requiere Python 3.8 o superior")
        return False


def check_ffmpeg():
    """Verifica que FFmpeg esté instalado y disponible"""
    print("\nVerificando FFmpeg...")
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                version_line = result.stdout.split('\n')[0]
                print(f"✓ FFmpeg encontrado: {ffmpeg_path}")
                print(f"  {version_line}")
                return True
        except subprocess.TimeoutExpired:
            print("✗ FFmpeg no responde")
            return False
        except Exception as e:
            print(f"✗ Error al verificar FFmpeg: {e}")
            return False
    else:
        print("✗ FFmpeg no encontrado en el PATH")
        print("  Por favor, instala FFmpeg desde https://ffmpeg.org/download.html")
        return False


def check_python_packages():
    """Verifica que los paquetes Python requeridos estén instalados"""
    print("\nVerificando paquetes Python...")
    required_packages = {
        "streamlit": "Streamlit",
        "faster_whisper": "faster-whisper",
        "pydub": "pydub",
        "dotenv": "python-dotenv"
    }
    
    all_installed = True
    for package, name in required_packages.items():
        try:
            __import__(package)
            print(f"✓ {name} instalado")
        except ImportError:
            print(f"✗ {name} no instalado")
            print(f"  Instalar con: pip install {name}")
            all_installed = False
    
    return all_installed


def check_directories():
    """Verifica que la estructura de directorios esté creada"""
    print("\nVerificando estructura de directorios...")
    required_dirs = ["src", "src/utils", "output"]
    all_exist = True
    
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists() and path.is_dir():
            print(f"✓ Directorio '{dir_path}' existe")
        else:
            print(f"✗ Directorio '{dir_path}' no existe")
            all_exist = False
    
    return all_exist


def main():
    """Función principal de verificación"""
    print("=" * 60)
    print("Verificación del Entorno - Conversor Audio-Texto")
    print("=" * 60)
    
    checks = [
        ("Python 3.8+", check_python_version),
        ("FFmpeg", check_ffmpeg),
        ("Paquetes Python", check_python_packages),
        ("Estructura de directorios", check_directories)
    ]
    
    results = []
    for name, check_func in checks:
        result = check_func()
        results.append((name, result))
    
    print("\n" + "=" * 60)
    print("Resumen de Verificación")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
        if not result:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✓ Todos los requisitos están cumplidos. El entorno está listo.")
        return 0
    else:
        print("\n✗ Algunos requisitos no están cumplidos. Por favor, corrige los errores antes de continuar.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

