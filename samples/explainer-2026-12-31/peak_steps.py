"""Where does the true peak of a narration rise? A made-up sound, measured after every step.

Run: python3 peak_steps.py   (needs ffmpeg on PATH; checked with ffmpeg 6.1.1; about 10 seconds)

The sound: 16 s of a quiet speech-like tone with a sharp 4 ms burst every 2 seconds, the same in left and right.
The steps and the numbers of the loop follow pull request 107 of nghiep-motion-studio: aim at -14 LUFS and -2 dBTP,
encode to AAC, measure the encoded file, and lower the target when its true peak is above -1.2 dBTP.
"""
import json
import re
import subprocess
import tempfile
from pathlib import Path

VOICE = ("(0.1*(sin(2*PI*140*t)+0.6*sin(2*PI*280*t)+0.4*sin(2*PI*420*t)+0.25*sin(2*PI*2300*t))"
         "+0.03*(2*random(0)-1))*pow(abs(sin(2*PI*3.3*t))\\,4)")
BURST = "0.35*(-1+2*gt(sin(2*PI*8000*t)\\,0))*lt(mod(t\\,2)\\,0.004)"
TRIGGER, AIM, MAX_PASSES = -1.2, -1.5, 2


def ffmpeg(*args):
    cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-y", *map(str, args)]
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stderr


def report(text):
    """The JSON block that loudnorm prints at the end."""
    return json.loads(text[text.rindex("{"):text.rindex("}") + 1])


def normalise(source, out, target):
    """Two passes of loudnorm; return the true peak that the filter itself reports."""
    goal = f"loudnorm=I=-14:TP={target:.2f}:LRA=11:print_format=json"
    m = report(ffmpeg("-i", source, "-af", goal, "-f", "null", "-"))
    known = (f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
             f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    return float(report(ffmpeg("-i", source, "-af", goal + known, "-ar", 48000, out))["output_tp"])


def encode(wav, out, pns):
    ffmpeg("-i", wav, "-c:a", "aac", "-aac_pns", pns, "-b:a", "192k", "-ar", 48000, "-ac", 2, out)


def measure(path):
    """Loudness and true peak of a finished file."""
    m = report(ffmpeg("-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"))
    return float(m["input_i"]), float(m["input_tp"])


def side_peak(path):
    """Peak of left minus right."""
    text = ffmpeg("-i", path, "-af", "pan=mono|c0=c0-c1,volumedetect", "-f", "null", "-")
    return float(re.search(r"max_volume: (\S+) dB", text).group(1))


def ship(source, wav, out):
    """Encode, measure the file, and correct it: at most MAX_PASSES more times."""
    target = -2.0
    normalise(source, wav, target)
    for done in range(MAX_PASSES + 1):
        encode(wav, out, pns=0)
        loudness, peak = measure(out)
        print(f"pass {done}: target {target:.2f}   file {loudness:.1f} LUFS, {peak:+.2f} dBTP")
        if peak <= TRIGGER or done == MAX_PASSES:
            return peak
        target -= peak - AIM
        normalise(source, wav, target)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        source, wav, m4a = (Path(tmp) / name for name in ("source.wav", "mix.wav", "file.m4a"))
        ffmpeg("-f", "lavfi", "-i", f"aevalsrc='{VOICE}+{BURST}':s=48000:d=16", "-ac", 2, source)
        said = normalise(source, wav, -2.0)
        print("step                          true peak   left minus right")
        print(f"loudnorm reports               {said:+.2f}")
        print(f"the WAV, measured              {measure(wav)[1]:+.2f}      {side_peak(wav):.1f} dB")
        for label, pns in (("AAC, noise substitution off", 0), ("AAC, noise substitution on ", 1)):
            encode(wav, m4a, pns)
            print(f"{label}    {measure(m4a)[1]:+.2f}      {side_peak(m4a):.1f} dB")
        print()
        ship(source, wav, m4a)
