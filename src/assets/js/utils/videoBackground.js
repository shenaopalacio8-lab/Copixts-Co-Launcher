/**
 * Copixts Co. — fondo en video (renderizado en alta calidad, en bucle).
 * Se pausa cuando la ventana no está en primer plano para no gastar recursos.
 * Modos: 'on' | 'off'
 */
class VideoBackground {
    init(mode = 'on') {
        this.video = document.getElementById('video-bg');
        if (!this.video) return false;
        this.video.muted = true;
        const fail = () => {
            console.warn('No se pudo reproducir el video de fondo: se usa la imagen fija');
            this.failed = true;
            this.video.style.display = 'none';
            document.body.classList.remove('video-on');
        };
        this.video.addEventListener('error', fail);
        if (this.video.error) fail();
        window.addEventListener('blur', () => this.pause());
        window.addEventListener('focus', () => this.resume());
        document.addEventListener('visibilitychange', () => document.hidden ? this.pause() : this.resume());
        this.setQuality(mode);
        return true;
    }

    setQuality(mode) {
        this.mode = (mode === 'off') ? 'off' : 'on';
        if (!this.video) return;
        if (this.mode === 'off') {
            this.video.pause();
            this.video.style.display = 'none';
            document.body.classList.remove('video-on');
        } else if (!this.failed) {
            this.video.style.display = 'block';
            document.body.classList.add('video-on');
            this.resume();
        }
    }

    pause() { if (this.video && !this.video.paused) this.video.pause(); }
    // Mientras se juega (launcher oculto) se suelta el video del todo: libera el decodificador y sus búferes.
    liberar() {
        if (!this.video || this.liberado) return;
        this.liberado = true;
        this.src = this.video.getAttribute('src');
        this.video.pause();
        this.video.removeAttribute('src');
        this.video.load();
    }
    restaurar() {
        if (!this.video || !this.liberado) return;
        this.liberado = false;
        if (this.src) this.video.setAttribute('src', this.src);
        this.video.load();
        this.resume();
    }
    resume() {
        if (!this.video || this.mode === 'off' || document.hidden) return;
        this.video.play().catch(() => {});
    }
}

export default new VideoBackground();
