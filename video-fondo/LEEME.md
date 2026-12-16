# Video de fondo del launcher

`render.c` dibuja el video de fondo: un paisaje de Minecraft al atardecer, con sombras, agua, nubes y bloom, y el jugador con su skin en primer plano. El video dura 24 s y se repite en bucle sin cortes. Sale a 1920x1080 y 30 fps, con 4 muestras por píxel.

Necesita Linux o WSL con `gcc` y `ffmpeg`:

```console
gcc -O3 -march=native -ffast-math -fopenmp -o render render.c -lm
python3 -c "from PIL import Image; open('skin.rgba','wb').write(Image.open('MI_SKIN.png').convert('RGBA').tobytes())"
./hacer_video.sh skin.rgba fondo.mp4 0     # usa 1 en lugar de 0 si la skin tiene brazos finos
```

Copia `fondo.mp4` a `src/assets/video/fondo.mp4` y vuelve a compilar el launcher.
Con 2 núcleos tarda unos 25 minutos.
