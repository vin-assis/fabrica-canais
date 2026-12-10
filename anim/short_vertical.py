"""Corta um trecho de um vídeo 16:9 e monta um Short 1080x1920.

Fundo: o próprio vídeo ampliado e desfocado. Meio: o vídeo inteiro, levemente cortado nas laterais.
Em cima: chamada em duas linhas. Embaixo: convite para o vídeo completo.

python short_vertical.py entrada.mp4 saida.mp4 inicio fim "linha 1" "linha 2" "rodapé" [cor_hex]
"""
import subprocess
import sys
from pathlib import Path

FONTE = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"


def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def main():
    ent, sai, ini, fim, l1, l2, rodape = sys.argv[1:8]
    cor = sys.argv[8] if len(sys.argv) > 8 else "FFD23F"
    corte = float(sys.argv[9]) if len(sys.argv) > 9 else 0.86
    ini, fim = float(ini), float(fim)
    dur = fim - ini
    txt = (f"drawtext=fontfile={FONTE}:text='{esc(l1)}':fontsize=74:fontcolor=white:borderw=7:bordercolor=0x2A1E46:"
           f"x=(w-tw)/2:y=250,"
           f"drawtext=fontfile={FONTE}:text='{esc(l2)}':fontsize=92:fontcolor=0x{cor}:borderw=8:bordercolor=0x2A1E46:"
           f"x=(w-tw)/2:y=350,"
           f"drawtext=fontfile={FONTE}:text='{esc(rodape)}':fontsize=54:fontcolor=white:borderw=6:bordercolor=0x2A1E46:"
           f"x=(w-tw)/2:y=1560")
    filtro = ("[0:v]split[a][b];"
              "[a]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.12[fundo];"
              f"[b]crop=iw*{corte}:ih,scale=1080:-2[meio];"
              f"[fundo][meio]overlay=0:(H-h)/2,{txt},"
              f"fade=t=in:st=0:d=0.25,fade=t=out:st={dur - 0.4:.2f}:d=0.4[v];"
              f"[0:a]afade=t=in:st=0:d=0.15,afade=t=out:st={dur - 0.5:.2f}:d=0.5[a2]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ini), "-t", str(dur), "-i", ent,
                    "-filter_complex", filtro, "-map", "[v]", "-map", "[a2]", "-r", "30",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-b:v", "0",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sai], check=True)
    print(Path(sai).name, f"{dur:.1f} s")


if __name__ == "__main__":
    main()
