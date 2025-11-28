# Conversor de Audio a Texto (MP3 a TXT)

Aplicación de código abierto que permite convertir archivos de audio en formato MP3 a texto plano (TXT) utilizando procesamiento local, sin depender de APIs de pago o servicios en la nube.

## Características

- Conversión de archivos MP3 a texto
- Procesamiento local (sin conexión a internet después de la descarga inicial del modelo)
- Interfaz web amigable con Streamlit
- Soporte para español
- Descarga automática de archivos de transcripción

## Requisitos del Sistema

### Software Requerido

1. **Python 3.8 o superior**
   - Verificar instalación: `python --version` o `python3 --version`

2. **FFmpeg**
   - Necesario para la conversión de audio
   - **Windows**: Descargar desde [ffmpeg.org](https://ffmpeg.org/download.html) o usar [chocolatey](https://chocolatey.org/): `choco install ffmpeg`
   - **Linux**: `sudo apt-get install ffmpeg` (Ubuntu/Debian) o `sudo yum install ffmpeg` (CentOS/RHEL)
   - **macOS**: `brew install ffmpeg`
   - Verificar instalación: `ffmpeg -version`

### Hardware Recomendado

- Mínimo 4GB RAM
- Espacio en disco: ~200MB (para el modelo Whisper base)
- CPU: Procesador moderno (la transcripción es más rápida con GPU, pero funciona en CPU)

## Instalación

1. **Clonar o descargar el repositorio**

2. **Crear un entorno virtual (recomendado)**
   ```bash
   python -m venv venv
   ```

3. **Activar el entorno virtual**
   - **Windows**: `venv\Scripts\activate`
   - **Linux/macOS**: `source venv/bin/activate`

4. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

5. **Verificar el entorno**
   ```bash
   python check_environment.py
   ```

## Uso

1. **Iniciar la aplicación**
   ```bash
   streamlit run app.py
   ```

2. **En el navegador**
   - Se abrirá automáticamente en `http://localhost:8501`
   - Cargar un archivo MP3 usando el botón de carga
   - Hacer clic en "Iniciar Transcripción"
   - Esperar a que se complete el proceso
   - Revisar el texto transcrito
   - Descargar el archivo TXT resultante

## Estructura del Proyecto

```
Repositorio/
├── app.py                      # Aplicación principal Streamlit
├── requirements.txt            # Dependencias Python
├── README.md                   # Este archivo
├── .gitignore                  # Archivos a ignorar en Git
├── check_environment.py        # Script de verificación
├── src/
│   ├── __init__.py
│   └── utils/
│       ├── __init__.py
│       ├── audio_processor.py  # Conversión MP3 → WAV
│       ├── transcriber.py      # Transcripción con Whisper
│       └── file_manager.py      # Gestión de archivos de salida
├── output/                     # Archivos TXT generados
└── tests/                      # Pruebas (opcional)
```

## Notas Importantes

- **Primera ejecución**: El modelo Whisper base (~150MB) se descargará automáticamente en la primera ejecución
- **Tiempo de procesamiento**: Depende de la duración del audio y el hardware disponible
- **Idioma**: Actualmente configurado para español. El modelo base soporta múltiples idiomas si se requiere modificar el código

## Troubleshooting

### Error: "ffmpeg no encontrado"
- Asegúrate de que FFmpeg esté instalado y disponible en el PATH del sistema
- Verifica con: `ffmpeg -version`

### Error: "No se puede cargar el modelo"
- Verifica tu conexión a internet para la descarga inicial del modelo
- El modelo se guarda en caché local después de la primera descarga

### La transcripción es muy lenta
- Esto es normal en CPU. El modelo base es un balance entre velocidad y precisión
- Para mejor rendimiento, considera usar un modelo más pequeño (tiny) o hardware con GPU

### Error de memoria
- Cierra otras aplicaciones que consuman mucha memoria
- Considera usar un modelo más pequeño (tiny) si tienes poca RAM

## Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## Contribuciones

Las contribuciones son bienvenidas. Por favor, abre un issue o pull request para cualquier mejora.

