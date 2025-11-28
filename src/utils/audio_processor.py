"""
Módulo de procesamiento de audio
Maneja la conversión de archivos MP3 a WAV y validación de archivos de audio
"""

import os
import tempfile
import shutil
from pathlib import Path
from typing import Optional, Tuple, Dict
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError

# Configurar ruta de FFmpeg
def _find_ffmpeg() -> tuple:
    """Encuentra las rutas de ffmpeg y ffprobe"""
    ffmpeg_path = None
    ffprobe_path = None
    
    try:
        # Método 1: Buscar ffmpeg en el PATH usando shutil.which
        ffmpeg_path = shutil.which("ffmpeg")
        if ffmpeg_path and os.path.exists(ffmpeg_path):
            ffprobe_path = shutil.which("ffprobe")
            if not ffprobe_path or not os.path.exists(ffprobe_path):
                # Intentar ffprobe en el mismo directorio que ffmpeg
                ffprobe_path = os.path.join(os.path.dirname(ffmpeg_path), "ffprobe.exe")
                if not os.path.exists(ffprobe_path):
                    ffprobe_path = None
            return ffmpeg_path, ffprobe_path
        
        # Método 2: Usar where.exe en Windows (más confiable en Windows)
        if os.name == 'nt':  # Windows
            try:
                import subprocess
                result = subprocess.run(
                    ["where.exe", "ffmpeg"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0 and result.stdout.strip():
                    ffmpeg_path = result.stdout.strip().split('\n')[0].strip()
                    if os.path.exists(ffmpeg_path):
                        # Buscar ffprobe en el mismo directorio
                        ffprobe_path = os.path.join(os.path.dirname(ffmpeg_path), "ffprobe.exe")
                        if not os.path.exists(ffprobe_path):
                            ffprobe_path = None
                        return ffmpeg_path, ffprobe_path
            except Exception:
                pass
        
        # Método 3: Buscar en rutas comunes de instalación de winget
        user_profile = os.path.expanduser("~")
        winget_base = os.path.join(user_profile, r"AppData\Local\Microsoft\WinGet\Packages")
        
        if os.path.exists(winget_base):
            # Buscar en subdirectorios que contengan "FFmpeg"
            for item in os.listdir(winget_base):
                if "ffmpeg" in item.lower():
                    item_path = os.path.join(winget_base, item)
                    if os.path.isdir(item_path):
                        # Buscar en subdirectorios
                        for subitem in os.listdir(item_path):
                            subitem_path = os.path.join(item_path, subitem)
                            if os.path.isdir(subitem_path):
                                bin_path = os.path.join(subitem_path, "bin", "ffmpeg.exe")
                                if os.path.exists(bin_path):
                                    ffmpeg_path = bin_path
                                    ffprobe_path = os.path.join(subitem_path, "bin", "ffprobe.exe")
                                    if not os.path.exists(ffprobe_path):
                                        ffprobe_path = None
                                    return ffmpeg_path, ffprobe_path
    except Exception as e:
        print(f"Advertencia al buscar FFmpeg: {e}")
    
    return None, None


def setup_ffmpeg():
    """Configura la ruta de FFmpeg para pydub"""
    try:
        ffmpeg_path, ffprobe_path = _find_ffmpeg()
        
        if ffmpeg_path and os.path.exists(ffmpeg_path):
            # Configurar pydub directamente
            AudioSegment.converter = ffmpeg_path
            AudioSegment.ffmpeg = ffmpeg_path
            
            if ffprobe_path and os.path.exists(ffprobe_path):
                AudioSegment.ffprobe = ffprobe_path
            
            # También configurar variables de entorno para pydub
            os.environ["PATH"] = os.path.dirname(ffmpeg_path) + os.pathsep + os.environ.get("PATH", "")
            
            # Forzar que pydub use nuestras rutas sobrescribiendo su función which
            from pydub import utils
            original_which = utils.which
            
            def custom_which(program):
                if program == "ffmpeg":
                    return ffmpeg_path
                elif program == "ffprobe" and ffprobe_path:
                    return ffprobe_path
                return original_which(program)
            
            utils.which = custom_which
            
            return True
        else:
            print("Advertencia: No se pudo encontrar FFmpeg. La conversión de audio puede fallar.")
            return False
    except Exception as e:
        print(f"Advertencia: No se pudo configurar FFmpeg automáticamente: {e}")
        return False

# Configurar FFmpeg al importar el módulo
setup_ffmpeg()


def validate_audio_file(file_path: str) -> Tuple[bool, str]:
    """
    Valida que el archivo de audio exista y sea un formato soportado
    
    Args:
        file_path: Ruta al archivo de audio
        
    Returns:
        Tupla (es_válido, mensaje)
    """
    if not file_path:
        return False, "No se proporcionó una ruta de archivo"
    
    path = Path(file_path)
    
    # Verificar que el archivo exista
    if not path.exists():
        return False, f"El archivo no existe: {file_path}"
    
    # Verificar que sea un archivo (no un directorio)
    if not path.is_file():
        return False, f"La ruta no es un archivo: {file_path}"
    
    # Verificar extensión
    extension = path.suffix.lower()
    if extension not in ['.mp3', '.mpeg']:
        return False, f"Formato no soportado: {extension}. Se requiere MP3"
    
    # Verificar que el archivo no esté vacío
    if path.stat().st_size == 0:
        return False, "El archivo está vacío"
    
    return True, "Archivo válido"


def get_audio_info(file_path: str) -> Dict[str, any]:
    """
    Obtiene información sobre el archivo de audio
    
    Args:
        file_path: Ruta al archivo de audio
        
    Returns:
        Diccionario con información del audio (duración, sample rate, canales, etc.)
    """
    try:
        audio = AudioSegment.from_mp3(file_path)
        
        info = {
            "duracion_segundos": len(audio) / 1000.0,
            "duracion_formato": f"{len(audio) / 1000.0:.2f} segundos",
            "sample_rate": audio.frame_rate,
            "canales": audio.channels,
            "frame_width": audio.frame_width,
            "tamaño_archivo_mb": Path(file_path).stat().st_size / (1024 * 1024)
        }
        
        return info
    except Exception as e:
        raise ValueError(f"Error al obtener información del audio: {str(e)}")


def load_audio_file(file_path: str) -> AudioSegment:
    """
    Carga un archivo de audio MP3
    
    Args:
        file_path: Ruta al archivo MP3
        
    Returns:
        Objeto AudioSegment de pydub
        
    Raises:
        ValueError: Si el archivo no es válido o no se puede cargar
    """
    # Validar archivo primero
    es_valido, mensaje = validate_audio_file(file_path)
    if not es_valido:
        raise ValueError(mensaje)
    
    try:
        audio = AudioSegment.from_mp3(file_path)
        return audio
    except CouldntDecodeError:
        raise ValueError(f"No se pudo decodificar el archivo MP3: {file_path}. El archivo puede estar corrupto.")
    except Exception as e:
        raise ValueError(f"Error al cargar el archivo de audio: {str(e)}")


def convert_mp3_to_wav(mp3_path: str, output_path: Optional[str] = None) -> str:
    """
    Convierte un archivo MP3 a WAV con parámetros optimizados para Whisper
    
    Args:
        mp3_path: Ruta al archivo MP3 de entrada
        output_path: Ruta opcional para el archivo WAV de salida.
                    Si no se proporciona, se crea un archivo temporal.
        
    Returns:
        Ruta al archivo WAV generado
        
    Raises:
        ValueError: Si hay un error en la conversión
    """
    # Validar archivo de entrada
    es_valido, mensaje = validate_audio_file(mp3_path)
    if not es_valido:
        raise ValueError(mensaje)
    
    try:
        # Cargar archivo MP3
        audio = AudioSegment.from_mp3(mp3_path)
        
        # Convertir a mono si es estéreo (Whisper funciona mejor con mono)
        if audio.channels > 1:
            audio = audio.set_channels(1)
        
        # Convertir a 16kHz sample rate (requerido por Whisper)
        audio = audio.set_frame_rate(16000)
        
        # Generar ruta de salida si no se proporciona
        if output_path is None:
            # Crear archivo temporal
            temp_dir = tempfile.gettempdir()
            base_name = Path(mp3_path).stem
            output_path = os.path.join(temp_dir, f"{base_name}_temp_{os.getpid()}.wav")
        
        # Asegurar que el directorio de salida existe
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Exportar a WAV
        audio.export(output_path, format="wav")
        
        return output_path
        
    except CouldntDecodeError:
        raise ValueError(f"No se pudo decodificar el archivo MP3: {mp3_path}")
    except Exception as e:
        raise ValueError(f"Error al convertir MP3 a WAV: {str(e)}")


def cleanup_temp_file(file_path: str) -> bool:
    """
    Elimina un archivo temporal
    
    Args:
        file_path: Ruta al archivo a eliminar
        
    Returns:
        True si se eliminó correctamente, False en caso contrario
    """
    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    except Exception as e:
        print(f"Advertencia: No se pudo eliminar el archivo temporal {file_path}: {e}")
        return False

