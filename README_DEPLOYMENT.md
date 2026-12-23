# Circadian Alertness System — deployment patch

This patch changes webcam capture from the Flask server's local camera to the visitor's browser camera.

## Files in this patch
- `main.py`: Flask API accepts browser frames and runs OpenCV Haar-cascade face/eye detection.
- `templates/index.html`: browser camera UI, status display, and browser-side looping MP3 alarm.
- `requirements.txt`: headless OpenCV, NumPy, Flask, Gunicorn.
- `Procfile` and `render.yaml`: Render startup/deployment configuration.

## Apply it to your existing repository
1. Download and extract this ZIP.
2. Copy/replace the included files into the root of your existing cloned repository. Keep your existing `1.mp3` in the repository root.
3. Keep your existing `Haarcascades/` folder if you want, although this version uses the Haar cascade XML files bundled with `opencv-python-headless`.
4. From the repository root, run:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   pip install -r requirements.txt
   python main.py
   ```
5. Open `http://127.0.0.1:5000`, allow camera access, then click **Start monitoring**.
6. Commit and push the changes:
   ```bash
   git add main.py templates/index.html requirements.txt Procfile render.yaml
   git commit -m "Move webcam detection to browser for cloud deployment"
   git push origin main
   ```

## Render configuration
Create a Render **Web Service** connected to this GitHub repository. The included `render.yaml` configures the service. If entering settings manually:
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn --workers 1 --threads 4 --timeout 120 main:app`
- Health check path: `/health`

Keep `1.mp3` at the repository root; the app serves it at `/alarm.mp3`.

## Detection limitations
This uses Haar-cascade eye-region detection as a lightweight demonstration. Failure to detect eyes for 12 consecutive frames is treated as *possible* drowsiness, not proof of closed eyes or sleep. Glasses, lighting, camera angle, and face position can cause false alerts or missed alerts. This is not a medical device and must not be relied on for driving or other safety-critical work.

Camera permission requires HTTPS in production (Render provides HTTPS) or localhost during local testing. Browsers may require the user to interact with the page before audio playback; the Start button primes audio playback.
