"""Local video-only timeline. Input audio is excluded to avoid double dialogue."""
from pathlib import Path
import re,hashlib,subprocess,uuid
import imageio_ffmpeg as ff
from PIL import Image
bank=Path('shot-library')
def valid(mode):return bool(re.fullmatch('clip-[0-9a-f]{64}',str(mode)))
def path(mode):
    if not valid(mode):raise ValueError('Select a video clip.')
    return bank/(mode[5:]+'.mp4')
def ingest(buf):
    if len(buf)>80000000:raise ValueError('Choose a clip under 80 MB.')
    if buf[4:8]!=b'ftyp' and not buf.startswith(b'\x1aE\xdf\xa3'):raise ValueError('Choose MP4, MOV or WebM.')
    bank.mkdir(exist_ok=True)
    mode='clip-'+hashlib.sha256(buf).hexdigest()
    dst=path(mode)
    if dst.exists():return mode
    src=bank/(uuid.uuid4().hex+'.input')
    temp=src.with_suffix('.mp4')
    try:
        src.write_bytes(buf)
        cmd=[ff.get_ffmpeg_exe(),'-v','error','-nostdin','-protocol_whitelist','file','-f','mov' if buf[4:8]==b'ftyp' else 'matroska','-threads','3','-i',str(src),'-t','15','-an','-map','0:v:0','-vf',"fps=24,scale=1280:1280:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1",'-c:v','libx264','-threads','4','-preset','veryfast','-crf','17',str(temp)]
        subprocess.run(cmd,check=True,timeout=120,capture_output=True)
        if ff.count_frames_and_secs(str(temp))[0]<12:raise ValueError('Choose at least half a second of video.')
        temp.replace(dst)
    except (subprocess.SubprocessError,RuntimeError):raise ValueError('Could not decode this video.')
    finally:
        src.unlink(missing_ok=True);temp.unlink(missing_ok=True)
    return mode
def frames(mode,size,total):
    w,h=size
    file=str(path(mode))
    length=ff.count_frames_and_secs(file)[0]
    if total>length*1.6:raise ValueError('Clip too short. Use a longer take or shorten this line.')
    stream=ff.read_frames(file,output_params=['-vf',f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}','-threads','3'])
    try:
        next(stream)
        current=-1
        for i in range(total):
            target=int(i*min(1,length/total))
            while current<target:
                raw=next(stream);current+=1
            yield Image.frombytes('RGB',size,raw)
    finally:stream.close()
def preview(mode,size):
    it=frames(mode,size,1)
    try:return next(it)
    finally:it.close()
