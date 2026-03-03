#!/usr/bin/env python3
"""
Script de conversion audio WAV -> OGG
Nécessite ffmpeg : https://ffmpeg.org/download.html
Sur Windows : winget install ffmpeg
Sur Mac     : brew install ffmpeg
Sur Linux   : sudo apt install ffmpeg

Utilisation : python convert_audio.py
"""

import os
import subprocess
import sys


def convert_wav_to_ogg(folder="audio"):
    if not os.path.isdir(folder):
        print(
            f"Dossier '{folder}' introuvable. Lance ce script depuis la racine du projet."
        )
        sys.exit(1)

    wav_files = [f for f in os.listdir(folder) if f.lower().endswith(".wav")]

    if not wav_files:
        print("Aucun fichier .wav trouvé dans le dossier audio/")
        sys.exit(0)

    print(f"Conversion de {len(wav_files)} fichier(s)...\n")
    errors = []

    for wav_file in wav_files:
        input_path = os.path.join(folder, wav_file)
        output_name = os.path.splitext(wav_file)[0] + ".ogg"
        output_path = os.path.join(folder, output_name)

        if os.path.exists(output_path):
            print(f"  [SKIP] {output_name} existe déjà")
            continue

        try:
            result = subprocess.run(
                [
                    "ffmpeg",
                    "-i",
                    input_path,
                    "-c:a",
                    "libvorbis",
                    "-q:a",
                    "4",
                    output_path,
                    "-y",
                ],
                capture_output=True,
                text=True,
            )
            if result.returncode == 0:
                print(f"  [OK]   {wav_file} -> {output_name}")
            else:
                print(f"  [ERR]  {wav_file} : {result.stderr[-200:]}")
                errors.append(wav_file)
        except FileNotFoundError:
            print("ERREUR : ffmpeg n'est pas installé ou pas dans le PATH.")
            print("Installe-le depuis https://ffmpeg.org/download.html")
            sys.exit(1)

    if errors:
        print(f"\n{len(errors)} fichier(s) en erreur : {errors}")
    else:
        print("\nConversion terminée avec succès !")


if __name__ == "__main__":
    convert_audio_to_ogg = convert_wav_to_ogg
    convert_audio_to_ogg()
