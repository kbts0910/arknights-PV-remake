"""Extract only stream 0:a:0 from the supplied film. Preserve packet timing."""
from timeline import ROOT,DURATION,FPS
from pathlib import Path
import subprocess,imageio_ffmpeg,os,wave
os.chdir(ROOT)

def audio():
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    dest=ROOT/'assets/film'
    dest.mkdir(parents=True,exist_ok=True)
    command=[ff,'-v','error','-y','-i','reference/source.mp4','-vn','-map','0:a:0','-map_metadata','-1']
    duration=f'{DURATION/FPS:.2f}'
    # Use AAC packet copy for the MP4 and a 16 bit PCM track in Blender.
    subprocess.run([*command,'-t',duration,'-c:a','copy',str(dest/'original.m4a')],check=True)
    subprocess.run([*command,'-t',duration,'-c:a','pcm_s16le','-ar','48000',str(dest/'original.wav')],check=True)
    with wave.open(str(dest/'original.wav')) as w:
        assert w.getnchannels()==2 and w.getframerate()==48000
        assert w.getnframes()==DURATION*48000//FPS
if __name__=='__main__':audio()
