"""Descarga la versión más reciente de las colecciones de prompts y reorganiza las carpetas.

Uso (desde la carpeta principal del repositorio):
    python3 herramientas/actualizar_prompts.py
Requiere git y Python 3.
"""
import os, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(AQUI)
FUENTES = {
    "a": "https://github.com/f/awesome-chatgpt-prompts.git",
    "b": "https://github.com/YouMind-OpenLab/awesome-gpt-image-2.git",
}

with tempfile.TemporaryDirectory() as tmp:
    rutas = {}
    for k, url in FUENTES.items():
        destino = os.path.join(tmp, k)
        print("Descargando", url)
        subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:limit=2m", "-q", url, destino], check=True)
        rutas[k] = destino
    subprocess.run([sys.executable, "-I", os.path.join(AQUI, "organizar_prompts.py"), rutas["a"], rutas["b"], REPO], check=True)
print("Listo. Revisa los cambios y súbelos a GitHub.")
