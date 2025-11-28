"""
Módulo de transcripción de audio
Integra faster-whisper para convertir audio WAV a texto
"""

import os
from typing import Optional, Callable
from faster_whisper import WhisperModel
from pathlib import Path


class Transcriber:
    """
    Clase para manejar la transcripción de audio usando faster-whisper
    """
    
    def __init__(self, model_size: str = "base", device: str = "auto", compute_type: str = "default"):
        """
        Inicializa el transcriber
        
        Args:
            model_size: Tamaño del modelo Whisper ("tiny", "base", "small", "medium", "large")
            device: Dispositivo a usar ("cpu", "cuda", "auto")
            compute_type: Tipo de computación ("int8", "int8_float16", "int16", "float16", "float32", "default")
        """
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.model: Optional[WhisperModel] = None
        self._model_loaded = False
    
    def load_model(self) -> None:
        """
        Carga el modelo Whisper (lazy loading)
        El modelo se carga solo cuando se necesita por primera vez
        """
        if self._model_loaded and self.model is not None:
            return
        
        try:
            # Determinar device automáticamente si es necesario
            if self.device == "auto":
                # Intentar usar CUDA si está disponible, sino CPU
                try:
                    import torch
                    if torch.cuda.is_available():
                        device = "cuda"
                        if self.compute_type == "default":
                            compute_type = "float16"
                    else:
                        device = "cpu"
                        if self.compute_type == "default":
                            compute_type = "int8"
                except ImportError:
                    device = "cpu"
                    if self.compute_type == "default":
                        compute_type = "int8"
            else:
                device = self.device
                if self.compute_type == "default":
                    compute_type = "int8" if device == "cpu" else "float16"
            
            print(f"Cargando modelo Whisper '{self.model_size}' en {device}...")
            self.model = WhisperModel(
                self.model_size,
                device=device,
                compute_type=compute_type
            )
            self._model_loaded = True
            print("Modelo cargado correctamente")
            
        except Exception as e:
            raise RuntimeError(f"Error al cargar el modelo Whisper: {str(e)}")
    
    def transcribe_audio(
        self,
        audio_path: str,
        language: str = "es",
        progress_callback: Optional[Callable] = None
    ) -> dict:
        """
        Transcribe un archivo de audio a texto
        
        Args:
            audio_path: Ruta al archivo de audio WAV
            language: Código de idioma (ej: "es" para español, "en" para inglés)
            progress_callback: Función opcional para reportar progreso
        
        Returns:
            Diccionario con:
                - "text": Texto transcrito completo
                - "segments": Lista de segmentos con timestamps (opcional)
                - "language": Idioma detectado
                - "duration": Duración del audio en segundos
        """
        # Cargar modelo si no está cargado
        if not self._model_loaded:
            self.load_model()
        
        # Verificar que el archivo existe
        if not os.path.exists(audio_path):
            raise ValueError(f"El archivo de audio no existe: {audio_path}")
        
        try:
            if progress_callback:
                progress_callback("Iniciando transcripción...")
            
            # Transcribir audio
            segments, info = self.model.transcribe(
                audio_path,
                language=language,
                beam_size=5,
                vad_filter=True,  # Filtrar silencios
                vad_parameters=dict(min_silence_duration_ms=500)
            )
            
            if progress_callback:
                progress_callback("Procesando segmentos...")
            
            # Recolectar texto de todos los segmentos
            full_text = ""
            segments_list = []
            
            for segment in segments:
                segment_text = segment.text.strip()
                if segment_text:
                    full_text += segment_text + " "
                    segments_list.append({
                        "start": segment.start,
                        "end": segment.end,
                        "text": segment_text
                    })
            
            # Limpiar texto final
            full_text = full_text.strip()
            
            if progress_callback:
                progress_callback("Transcripción completada")
            
            return {
                "text": full_text,
                "segments": segments_list,
                "language": info.language,
                "language_probability": info.language_probability,
                "duration": info.duration
            }
            
        except Exception as e:
            raise RuntimeError(f"Error durante la transcripción: {str(e)}")
    
    def get_model_info(self) -> dict:
        """
        Obtiene información sobre el modelo cargado
        
        Returns:
            Diccionario con información del modelo
        """
        if not self._model_loaded:
            return {
                "loaded": False,
                "model_size": self.model_size,
                "device": self.device
            }
        
        return {
            "loaded": True,
            "model_size": self.model_size,
            "device": self.device,
            "compute_type": self.compute_type
        }


# Función de conveniencia para uso directo
def load_whisper_model(model_size: str = "base", device: str = "auto") -> Transcriber:
    """
    Crea y retorna una instancia de Transcriber con el modelo cargado
    
    Args:
        model_size: Tamaño del modelo ("tiny", "base", "small", "medium", "large")
        device: Dispositivo ("cpu", "cuda", "auto")
        
    Returns:
        Instancia de Transcriber
    """
    transcriber = Transcriber(model_size=model_size, device=device)
    return transcriber


def transcribe_audio(
    audio_path: str,
    language: str = "es",
    model_size: str = "base",
    device: str = "auto"
) -> str:
    """
    Función de conveniencia para transcribir audio directamente
    
    Args:
        audio_path: Ruta al archivo de audio WAV
        language: Código de idioma
        model_size: Tamaño del modelo Whisper
        device: Dispositivo a usar
        
    Returns:
        Texto transcrito
    """
    transcriber = load_whisper_model(model_size=model_size, device=device)
    result = transcriber.transcribe_audio(audio_path, language=language)
    return result["text"]

