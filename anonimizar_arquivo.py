#!/usr/bin/env python3
import sys
import subprocess
from pathlib import Path

VIDEO_EXTS = {'.mp4', '.mov', '.avi', '.mkv', '.flv', '.webm'}
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.tiff', '.bmp', '.webp', '.heic', '.avif'}


def _run(cmd, label):
    """Executa subprocesso com captura de stderr para diagnóstico."""
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        print(f"Erro em {label}:\n{result.stderr.strip()}")
        sys.exit(1)


def verificar_dependencias():
    for tool, flag in {'ffmpeg': '-version', 'exiftool': '-ver'}.items():
        try:
            result = subprocess.run(
                [tool, flag],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            if result.returncode != 0:
                print(f"Erro: {tool} falhou.\n{result.stderr.strip()}")
                sys.exit(1)
        except FileNotFoundError:
            print(f"Erro: {tool} não encontrado no PATH.")
            sys.exit(1)


def anonimizar_video(input_file, output_file):
    """Remove metadados e recompila vídeos."""
    print(f"Anonimizando vídeo: {input_file} → {output_file}")
    _run([
        "ffmpeg", "-i", input_file,
        "-map_metadata", "-1",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-y", output_file,
    ], "ffmpeg")


def anonimizar_imagem(input_file, output_file):
    """Remove metadados de imagens com 3 camadas: ffmpeg + exiftool + Pillow."""

    # Camada 1: ffmpeg re-encode + strip de metadados padrão
    print(f"[1/3] ffmpeg re-encode + strip: {input_file} → {output_file}")
    _run([
        "ffmpeg", "-i", input_file,
        "-map_metadata", "-1",
        "-y", output_file,
    ], "ffmpeg")

    if not Path(output_file).exists():
        print("Erro: ffmpeg não gerou o arquivo de saída.")
        sys.exit(1)

    # Camada 2: exiftool zera qualquer campo remanescente
    print(f"[2/3] exiftool strip: {output_file}")
    _run([
        "exiftool", "-all=", "-overwrite_original", output_file,
    ], "exiftool")

    # Camada 3: Pillow reconstrói a imagem a partir dos bytes de pixel puros,
    # eliminando chunks não-padrão (tEXt/iTXt do PNG, blocos APP* do JPEG, etc.)
    try:
        from PIL import Image
        print(f"[3/3] Pillow pixel-rebuild: {output_file}")
        with Image.open(output_file) as img:
            clean = Image.frombytes(img.mode, img.size, img.tobytes())
        clean.save(output_file)
    except ImportError:
        print("[3/3] Pillow não instalado — etapa ignorada. (pip install Pillow)")


def main():
    if len(sys.argv) != 3:
        print("Uso: py anonimizar_arquivo.py <arquivo_entrada> <arquivo_saida>")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    if input_path.resolve() == output_path.resolve():
        print("Erro: entrada e saída não podem ser o mesmo arquivo.")
        sys.exit(1)

    if not input_path.is_file():
        print(f"Erro: arquivo '{input_path}' não encontrado.")
        sys.exit(1)

    verificar_dependencias()

    ext = input_path.suffix.lower()
    if ext in VIDEO_EXTS:
        anonimizar_video(str(input_path), str(output_path))
    elif ext in IMAGE_EXTS:
        anonimizar_imagem(str(input_path), str(output_path))
    else:
        print(f"Erro: extensão '{ext}' não suportada.")
        sys.exit(1)

    print("\nProcesso concluído. Verifique metadados restantes com:")
    if ext in VIDEO_EXTS:
        print(f"  ffprobe {output_path}")
    elif ext in IMAGE_EXTS:
        print(f"  exiftool {output_path}")


if __name__ == "__main__":
    main()