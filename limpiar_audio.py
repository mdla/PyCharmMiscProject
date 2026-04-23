"""
Reducción de ruido de fondo usando Demucs (Meta AI)
Requiere: pip install demucs
          ffmpeg instalado en el sistema
"""

import argparse
import subprocess
import sys
from pathlib import Path


def limpiar_audio(archivo_entrada: str, archivo_salida: str = None):
    """
    Extrae solo la voz de un archivo de audio/video usando Demucs.

    Args:
        archivo_entrada: Ruta al archivo de audio o video (mp4, mp3, wav, etc.)
        archivo_salida:  Ruta de salida. Si no se especifica, agrega '_limpio' al nombre.
    """

    entrada = Path(archivo_entrada)
    if not entrada.exists():
        print(f"❌ No se encontró el archivo: {archivo_entrada}")
        sys.exit(1)

    # Demucs guarda los resultados en: separated/htdemucs/<nombre_archivo>/vocals.wav
    carpeta_salida = Path("separated")

    print(f"Procesando: {entrada.name}")
    print("Esto puede tardar 1-3 minutos dependiendo del largo del audio...")
    print()

    # Ejecutar demucs
    resultado = subprocess.run(
        [
            sys.executable, "-m", "demucs",
            "--two-stems=vocals",   # Solo separar voz vs. resto
            "--out", str(carpeta_salida),
            str(entrada),
        ],
        capture_output=False,
    )

    if resultado.returncode != 0:
        print("❌ Demucs falló. Verificá que ffmpeg esté instalado y el archivo sea válido.")
        sys.exit(1)

    # Buscar el archivo vocals.wav generado
    vocals_path = carpeta_salida / "htdemucs" / entrada.stem / "vocals.wav"

    if not vocals_path.exists():
        print(f"❌ No se encontró el archivo de voz esperado en: {vocals_path}")
        print("Revisá la carpeta 'separated/' para ver qué generó Demucs.")
        sys.exit(1)

    # Mover al destino final
    if archivo_salida is None:
        archivo_salida = str(entrada.parent / f"{entrada.stem}_limpio.wav")

    vocals_path.rename(archivo_salida)
    print()
    print(f"✅ Voz limpia guardada en: {archivo_salida}")

    # Limpiar carpeta temporal de demucs
    import shutil
    shutil.rmtree(carpeta_salida, ignore_errors=True)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Extrae la voz limpia de un audio/video usando Demucs."
    )
    parser.add_argument("entrada", help="Archivo de entrada (mp4, mp3, wav, etc.)")
    parser.add_argument("-o", "--salida", help="Archivo de salida (opcional, default: _limpio.wav)")

    args = parser.parse_args()

    limpiar_audio(
        archivo_entrada=args.entrada,
        archivo_salida=args.salida,
    )