# Anonimizar Arquivo

Ferramenta de linha de comando para remover metadados de arquivos de vídeo e imagem, preservando a privacidade ao compartilhar mídia.

## Como funciona

- **Vídeos**: recompila o arquivo com `ffmpeg`, descartando todos os metadados embutidos (câmera, GPS, datas, etc.)
- **Imagens**: aplica **3 camadas** de limpeza em sequência:
  1. `ffmpeg` — re-encode + `‑map_metadata -1` (remove campos EXIF/XMP padrão)
  2. `exiftool` — zera qualquer campo remanescente no arquivo gerado
  3. `Pillow` — reconstrói a imagem a partir dos pixels puros, eliminando chunks não-padrão (ex.: `tEXt`/`iTXt` do PNG, blocos `APP*` do JPEG)

## Formatos suportados

| Tipo   | Extensões                                                          |
|--------|--------------------------------------------------------------------|
| Vídeo  | `.mp4`, `.mov`, `.avi`, `.mkv`, `.flv`, `.webm`                   |
| Imagem | `.jpg`, `.jpeg`, `.png`, `.tiff`, `.bmp`, `.webp`, `.heic`, `.avif` |

## Dependências

### Ferramentas externas

#### Linux / Debian-Ubuntu

```bash
sudo apt install ffmpeg libimage-exiftool-perl
```

#### macOS

```bash
brew install ffmpeg exiftool
```

#### Windows

Baixe os binários e adicione ao `PATH`:
- ffmpeg: https://ffmpeg.org/download.html
- exiftool: https://exiftool.org/

### Python

```bash
pip install Pillow
```

> Pillow é opcional. Se não estiver instalado, a camada 3 é ignorada com aviso.

## Uso

```bash
py anonimizar_arquivo.py <arquivo_entrada> <arquivo_saida>
```

### Exemplos

```bash
# Anonimizar um vídeo
py anonimizar_arquivo.py video_original.mp4 video_anonimo.mp4

# Anonimizar uma imagem
py anonimizar_arquivo.py foto_original.jpg foto_anonima.jpg
```

> Mantenha a extensão original ao nomear o arquivo de saída.

## Verificar metadados residuais

Após a anonimização, inspecione o arquivo resultante:

```bash
# Vídeo
ffprobe video_anonimo.mp4

# Imagem
exiftool foto_anonima.jpg
```

## Licença

MIT License. Veja o arquivo [LICENSE.md](LICENSE.md) para detalhes.
