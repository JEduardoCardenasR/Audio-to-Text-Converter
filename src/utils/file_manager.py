"""
Módulo de gestión de archivos
Maneja la creación y organización de archivos de salida
"""

import os
from pathlib import Path
from datetime import datetime
from typing import Optional


def ensure_output_directory() -> Path:
    """
    Asegura que el directorio de salida existe
    
    Returns:
        Path al directorio de salida
    """
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    return output_dir


def save_transcription_to_file(text: str, original_filename: Optional[str] = None) -> str:
    """
    Guarda la transcripción en un archivo TXT en el directorio output
    
    Args:
        text: Texto transcrito a guardar
        original_filename: Nombre del archivo original (opcional)
        
    Returns:
        Ruta al archivo guardado
    """
    output_dir = ensure_output_directory()
    
    # Generar nombre de archivo
    if original_filename:
        base_name = Path(original_filename).stem
        output_filename = f"{base_name}_transcripcion.txt"
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"transcripcion_{timestamp}.txt"
    
    output_path = output_dir / output_filename
    
    # Guardar archivo
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(text)
        return str(output_path)
    except Exception as e:
        raise IOError(f"Error al guardar el archivo: {str(e)}")


def cleanup_temp_directory():
    """
    Limpia archivos temporales del directorio temp
    """
    temp_dir = Path("temp")
    if temp_dir.exists():
        try:
            for file in temp_dir.iterdir():
                if file.is_file():
                    try:
                        file.unlink()
                    except Exception:
                        pass  # Ignorar errores al eliminar archivos individuales
        except Exception:
            pass  # Ignorar errores generales


def get_file_size_mb(file_path: str) -> float:
    """
    Obtiene el tamaño de un archivo en MB
    
    Args:
        file_path: Ruta al archivo
        
    Returns:
        Tamaño en MB
    """
    try:
        size_bytes = Path(file_path).stat().st_size
        return size_bytes / (1024 * 1024)
    except Exception:
        return 0.0

