"""
Aplicación principal Streamlit
Conversor de Audio a Texto (MP3 a TXT)
"""

import streamlit as st
import os
import time
import re
from pathlib import Path
from datetime import datetime

# Importar módulos del proyecto
from src.utils.audio_processor import (
    validate_audio_file,
    convert_mp3_to_wav,
    get_audio_info,
    cleanup_temp_file,
    setup_ffmpeg
)
from src.utils.transcriber import Transcriber
from src.utils.file_manager import ensure_output_directory, cleanup_temp_directory

# Asegurar que FFmpeg esté configurado al iniciar la app
setup_ffmpeg()


# Configuración de la página
st.set_page_config(
    page_title="Conversor Audio-Texto",
    page_icon="🎤",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inicializar estado de sesión
if 'transcriber' not in st.session_state:
    st.session_state.transcriber = None
if 'transcription_result' not in st.session_state:
    st.session_state.transcription_result = None
if 'temp_wav_file' not in st.session_state:
    st.session_state.temp_wav_file = None
if 'processing_time' not in st.session_state:
    st.session_state.processing_time = None


def format_text_with_line_breaks(text: str) -> str:
    """
    Formatea el texto para que cada oración (terminada en punto) esté en una línea separada
    
    Args:
        text: Texto a formatear
        
    Returns:
        Texto formateado con saltos de línea después de cada punto
    """
    if not text:
        return text
    
    # Limpiar espacios múltiples
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Dividir por puntos seguidos de espacio
    # Usar lookbehind para incluir el punto en la división
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    # Filtrar y limpiar oraciones
    formatted_lines = []
    for sentence in sentences:
        sentence = sentence.strip()
        if sentence:
            # Asegurar que termine con punto si no tiene signo de puntuación al final
            if sentence and sentence[-1] not in '.!?':
                sentence += '.'
            formatted_lines.append(sentence)
    
    # Unir con saltos de línea
    return '\n'.join(formatted_lines)


def initialize_transcriber():
    """Inicializa el transcriber si no está inicializado"""
    if st.session_state.transcriber is None:
        with st.spinner("Cargando modelo Whisper (esto solo ocurre la primera vez)..."):
            try:
                st.session_state.transcriber = Transcriber(
                    model_size="base",
                    device="auto",
                    compute_type="default"
                )
                st.session_state.transcriber.load_model()
            except Exception as e:
                st.error(f"Error al cargar el modelo: {str(e)}")
                st.stop()


def main():
    """Función principal de la aplicación"""
    
    # Asegurar que los directorios necesarios existen
    ensure_output_directory()
    
    # Título y descripción
    st.title("🎤 Conversor de Audio a Texto")
    st.markdown("**Convierte archivos MP3 a texto usando procesamiento local**")
    st.markdown("---")
    
    # Sidebar con información
    with st.sidebar:
        st.header("ℹ️ Información")
        st.markdown("""
        ### Cómo usar:
        1. Carga un archivo MP3
        2. Haz clic en "Iniciar Transcripción"
        3. Espera a que se complete el proceso
        4. Revisa y descarga el texto
        
        ### Requisitos:
        - Archivo MP3 válido
        - FFmpeg instalado
        - Modelo Whisper base (~150MB en primera ejecución)
        """)
        
        st.markdown("---")
        st.markdown("**Idioma:** Español")
        st.markdown("**Modelo:** Whisper Base")
        
        # Información del modelo
        if st.session_state.transcriber:
            model_info = st.session_state.transcriber.get_model_info()
            if model_info["loaded"]:
                st.success("✓ Modelo cargado")
                st.caption(f"Tamaño: {model_info['model_size']}")
                st.caption(f"Dispositivo: {model_info['device']}")
    
    # Área principal
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📁 Cargar Archivo MP3")
        
        # Cargador de archivos
        uploaded_file = st.file_uploader(
            "Selecciona un archivo MP3",
            type=['mp3', 'mpeg'],
            help="Solo se aceptan archivos en formato MP3"
        )
        
        # Información del archivo cargado
        if uploaded_file is not None:
            # Guardar archivo temporalmente
            temp_dir = Path("temp")
            temp_dir.mkdir(exist_ok=True)
            temp_mp3_path = temp_dir / uploaded_file.name
            
            with open(temp_mp3_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            # Validar archivo
            es_valido, mensaje = validate_audio_file(str(temp_mp3_path))
            
            if es_valido:
                st.success(f"✓ {uploaded_file.name} cargado correctamente")
                
                # Mostrar información del audio
                try:
                    audio_info = get_audio_info(str(temp_mp3_path))
                    st.info(f"**Duración:** {audio_info['duracion_formato']} | "
                           f"**Tamaño:** {audio_info['tamaño_archivo_mb']:.2f} MB")
                except Exception as e:
                    st.warning(f"No se pudo obtener información del audio: {e}")
                
                # Botón de transcripción
                if st.button("🚀 Iniciar Transcripción", type="primary", use_container_width=True):
                    process_transcription(str(temp_mp3_path), uploaded_file.name)
            else:
                st.error(f"✗ {mensaje}")
                if temp_mp3_path.exists():
                    temp_mp3_path.unlink()
    
    with col2:
        st.subheader("📊 Estado")
        
        if st.session_state.transcription_result:
            st.success("✓ Transcripción completada")
            if st.session_state.processing_time:
                st.caption(f"Tiempo: {st.session_state.processing_time:.2f}s")
        else:
            st.info("Esperando archivo...")
    
    # Área de resultados
    if st.session_state.transcription_result:
        st.markdown("---")
        st.subheader("📝 Texto Transcrito")
        
        # Mostrar texto transcrito
        transcribed_text = st.text_area(
            "Texto:",
            value=st.session_state.transcription_result,
            height=300,
            help="Puedes editar el texto antes de descargarlo"
        )
        
        # Botones de acción
        col_download, col_copy, col_clear = st.columns([1, 1, 1])
        
        with col_download:
            # Generar nombre de archivo de salida
            if uploaded_file:
                output_filename = Path(uploaded_file.name).stem + "_transcripcion.txt"
            else:
                output_filename = f"transcripcion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            # Botón de descarga
            st.download_button(
                label="💾 Descargar TXT",
                data=transcribed_text,
                file_name=output_filename,
                mime="text/plain",
                use_container_width=True
            )
        
        with col_copy:
            if st.button("📋 Copiar al Portapapeles", use_container_width=True):
                st.write("💡 Usa Ctrl+C en el área de texto para copiar")
        
        with col_clear:
            if st.button("🔄 Nueva Transcripción", use_container_width=True):
                reset_session()
                st.rerun()


def process_transcription(mp3_path: str, original_filename: str):
    """Procesa la transcripción del archivo MP3"""
    
    start_time = time.time()
    temp_wav_path = None
    
    try:
        # Inicializar transcriber
        initialize_transcriber()
        
        # Paso 1: Convertir MP3 a WAV
        with st.spinner("🔄 Convirtiendo MP3 a WAV..."):
            try:
                temp_wav_path = convert_mp3_to_wav(mp3_path)
                st.session_state.temp_wav_file = temp_wav_path
                st.success("✓ Conversión completada")
            except Exception as e:
                st.error(f"Error en la conversión: {str(e)}")
                return
        
        # Paso 2: Transcribir audio
        progress_placeholder = st.empty()
        
        def progress_callback(message):
            progress_placeholder.info(f"🔄 {message}")
        
        with st.spinner("🎙️ Transcribiendo audio (esto puede tomar varios minutos)..."):
            try:
                result = st.session_state.transcriber.transcribe_audio(
                    temp_wav_path,
                    language="es",
                    progress_callback=progress_callback
                )
                
                # Formatear el texto con saltos de línea después de cada punto
                raw_text = result["text"]
                formatted_text = format_text_with_line_breaks(raw_text)
                st.session_state.transcription_result = formatted_text
                processing_time = time.time() - start_time
                st.session_state.processing_time = processing_time
                
                progress_placeholder.empty()
                st.success("✓ Transcripción completada")
                
                # Mostrar estadísticas
                st.info(f"**Duración del audio:** {result['duration']:.2f} segundos | "
                       f"**Tiempo de procesamiento:** {processing_time:.2f} segundos")
                
            except Exception as e:
                st.error(f"Error en la transcripción: {str(e)}")
                progress_placeholder.empty()
                return
        
    except Exception as e:
        st.error(f"Error general: {str(e)}")
    
    finally:
        # Limpiar archivo MP3 temporal
        if os.path.exists(mp3_path):
            try:
                os.remove(mp3_path)
            except Exception:
                pass
        
        # Nota: El archivo WAV temporal se limpiará después de mostrar resultados
        # o cuando se inicie una nueva transcripción


def reset_session():
    """Resetea el estado de la sesión"""
    # Limpiar archivo WAV temporal
    if st.session_state.temp_wav_file and os.path.exists(st.session_state.temp_wav_file):
        cleanup_temp_file(st.session_state.temp_wav_file)
    
    # Limpiar directorio temp
    cleanup_temp_directory()
    
    # Resetear variables de sesión
    st.session_state.transcription_result = None
    st.session_state.temp_wav_file = None
    st.session_state.processing_time = None


# Limpiar archivos temporales al cerrar
if st.session_state.temp_wav_file and os.path.exists(st.session_state.temp_wav_file):
    # Solo limpiar si no hay resultado (para no eliminar mientras se muestra)
    if not st.session_state.transcription_result:
        cleanup_temp_file(st.session_state.temp_wav_file)


if __name__ == "__main__":
    main()

