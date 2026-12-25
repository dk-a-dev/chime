"""Turn the lines into speech with Kokoro, on this computer: sound, then the joke, then the plain fact.

`python -m vibenchime.voice` renders all that is missing for the current settings."""
import fcntl
import shutil
import subprocess
import sys
import tempfile
import urllib.request

from . import config, library, player

RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MODELS = {"kokoro.onnx": "kokoro-v1.0.fp16.onnx", "voices.bin": "voices-v1.0.bin"}
RATE = 24000
SOUND_SECONDS = 2.6
EFFECTS = {  # ffmpeg filters
    "": "anull",
    "chipmunk": f"asetrate={RATE}*1.45,aresample={RATE},atempo=0.85",
    "demon": f"asetrate={RATE}*0.72,aresample={RATE},atempo=1.2,aecho=0.8:0.6:40:0.3",
    "radio": "highpass=f=400,lowpass=f=2800,acrusher=bits=8:mix=0.3,volume=1.5",
    "robot": "aecho=0.8:0.8:8:0.7,aecho=0.8:0.7:14:0.5",
}


def problem():
    """What is missing on this computer, or None."""
    try:
        import kokoro_onnx  # noqa: F401
        import soundfile  # noqa: F401
    except ImportError:
        return "the voice packages are not installed. Install chime again with [voice], see the README"
    return None if shutil.which("ffmpeg") else "ffmpeg is not installed"


def download():
    """Get the voice model, about 190 MB, once."""
    folder = config.HOME / "models"
    folder.mkdir(parents=True, exist_ok=True)
    for name, remote in MODELS.items():
        if not (folder / name).exists():
            print(f"download {remote} ...", flush=True)
            part = folder / f"{name}.part"
            urllib.request.urlretrieve(RELEASE + remote, part)
            part.replace(folder / name)


def load():
    import onnxruntime
    from kokoro_onnx import Kokoro

    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = 2  # the computer has other work
    options.log_severity_level = 3  # only errors
    folder = config.HOME / "models"
    session = onnxruntime.InferenceSession(str(folder / "kokoro.onnx"), options, providers=["CPUExecutionProvider"])
    return Kokoro.from_session(session, str(folder / "voices.bin"))


def missing(c):
    """All (line, speaker, fact, sound, file) without a rendered voice. The current theme comes first."""
    now, facts, seen = library.theme_now(c), {n: t["say"] for n, t in library.tags().items()}, set()
    known = library.themes(adult=bool(c["adult"]))
    for name in sorted(known, key=lambda n: n != now):
        for tag, fact in facts.items():
            for line in library.lines(tag, name):
                sound = library.sound_file(line.get("sound", ""), name)
                for speaker in player.speakers(line, known[name], c):
                    path = player.spoken_file(line, speaker, fact, sound)
                    if path not in seen and not path.exists():
                        seen.add(path)
                        yield line, speaker, fact, sound, path


def render(model, line, speaker, fact, sound, path):
    import soundfile

    person, _, effect = speaker.partition("+")
    with tempfile.TemporaryDirectory() as folder:
        for name, text in (("joke", line["say"]), ("fact", fact)):
            samples, rate = model.create(text, voice=person, speed=1.0, lang="en-gb" if person[0] == "b" else "en-us")
            soundfile.write(f"{folder}/{name}.wav", samples, rate)
        inputs = [f"{folder}/joke.wav", f"{folder}/fact.wav", *([str(sound)] if sound else [])]
        # the fact has no effect, so a failure is always easy to understand
        graph = f"[0]{EFFECTS[effect]},loudnorm=I=-15:TP=-1.5,aresample={RATE},apad=pad_dur=0.25[j];[1]loudnorm=I=-16:TP=-1.5,aresample={RATE}[f];"
        if sound:
            fade = f"atrim=0:{SOUND_SECONDS},afade=t=out:st={SOUND_SECONDS - 0.5}:d=0.5"
            graph += f"[2]{fade},aresample={RATE},aformat=channel_layouts=mono,loudnorm=I=-18:TP=-2,aresample={RATE}[s];[s][j][f]concat=n=3:v=0:a=1"
        else:
            graph += "[j][f]concat=n=2:v=0:a=1"
        part = path.with_suffix(".part.wav")
        files = [x for i in inputs for x in ("-i", i)]
        subprocess.run(["ffmpeg", "-v", "error", "-y", *files, "-filter_complex", graph, "-ar", str(RATE), str(part)], check=True)
        part.replace(path)


def main():
    if text := problem():
        sys.exit(f"chime: {text}")
    folder = config.HOME / "spoken"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / ".lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # one renderer at a time
        jobs = list(missing(config.settings()))
        model = load() if jobs else None
        for i, job in enumerate(jobs, 1):
            line, speaker = job[:2]
            if speaker.partition("+")[0] not in model.get_voices():
                print(f"skip: no voice {speaker!r}")
                continue
            if speaker.partition("+")[2] not in EFFECTS:
                print(f"skip: no effect in {speaker!r}. Effects: {', '.join(filter(None, EFFECTS))}")
                continue
            render(model, *job)
            print(f"{i}/{len(jobs)}  {speaker}  {line['say']}", flush=True)


if __name__ == "__main__":
    main()
