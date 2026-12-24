"""Independent format and full-decode validation for the silent test only."""
import hashlib,json,pathlib,subprocess,sys
from fractions import Fraction
p=pathlib.Path(__file__).resolve().parents[1]/"films/001-test/cosmic-journey-silent.mp4"
if not p.is_file() or not 0<p.stat().st_size<=20_000_000:raise SystemExit("size bound")
d=json.loads(subprocess.check_output(["ffprobe","-v","error","-f","mov","-count_frames","-show_streams","-show_format","-of","json",str(p)],timeout=45))
v=d["streams"]
assert len(v)==1 and v[0]["codec_type"]=="video"
s=v[0]
assert (s["width"],s["height"],s["codec_name"],s["pix_fmt"])==(1920,1080,"h264","yuv420p")
assert Fraction(s["avg_frame_rate"])==30 and int(s["nb_read_frames"])==360
assert abs(float(d["format"]["duration"])-12)<0.04
subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-f","mov","-i",str(p),"-map","0:v:0","-f","null","-"],check=True,timeout=45)
result={"file":p.name,"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"width":1920,"height":1080,"fps":30,"frames":360,"duration_seconds":12,
        "video_codec":"h264","audio_streams":0,"full_decode":True,"scope":"silent prototype, not final 15-minute film"}
print(json.dumps(result,indent=2))
