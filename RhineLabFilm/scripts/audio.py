"""Extract only the chosen audio interval. No video output."""
from pathlib import Path
import imageio_ffmpeg,subprocess,os
os.chdir(Path(__file__).resolve().parents[1])
ff=imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ff,'-loglevel','error','-y','-i','reference/source.mp4','-map','0:a:0','-vn','-ss','6.76','-t','34.24','-ar','48000','-c:a','pcm_s16le','assets/visit.wav'],check=True)
