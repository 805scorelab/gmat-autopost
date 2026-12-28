"""Narration: Kokoro v1.0, voice af_heart ("heart"; owner 5 and 10 Dec), speed 0.9, US English, no extra EQ, through the sherpa-onnx command-line binaries
(Apache 2.0; synthetic voice, nobody cloned). Every line is checked with Parakeet speech-to-text: the transcript must
match the script word for word (wer 0) or the line is re-synthesised with a slightly different speed, up to 4 tries.

Script rules: every number in words in the spoken line ("twenty percent", "one hundred dollars"): Kokoro through
sherpa drops digits with % or $ (21 Nov). Digits go on screen. Short sentences;
contractions. The narrator has no name, face, credentials or past.

    from voice import say
    wav, take = say("When n is divided by six, the remainder is four.", "/tmp/line1.wav")
"""
import json
import os
import re
import subprocess
import wave

import numpy as np

T = os.path.expanduser(os.environ.get("VOICE_TOOLS", "~/voice-tools"))
SHERPA = f"{T}/sherpa-onnx-v2.0.1-linux-x64-shared"
K = f"{T}/kokoro-multi-lang-v1_0"
P = f"{T}/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"
AF_HEART = 3            # speaker id of af_heart in kokoro-multi-lang-v1_0
BF_EMMA = 21            # speaker id of bf_emma (EMMA, used 28 Nov to 5 Dec; retired by the owner 5 Dec)
# Owner, 5 Dec 2026: "change the voice back to the one we used before" -> af_heart, speed 0.9, no extra EQ.
VOICE_NAME = "af_heart"
VOICE_SID = AF_HEART
SPEED = 0.9
USE_EMMA_EQ = False     # EMMA's 70 Hz high-pass / -1.5 dB at 7.2 kHz belonged to EMMA only
SR = 24000
ENV = dict(os.environ, LD_LIBRARY_PATH=f"{SHERPA}/lib")

# Words Kokoro (through sherpa's lexicon) drops or garbles, found by the word check. Expanded before synthesis.
EXPAND = {r"\bwhat's\b": "what is", r"\bWhat's\b": "What is", r"\bthat's\b": "that is", r"\bThat's\b": "That is"}   # 21 Nov: "what's" was silent in 4 of 4 takes

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
       "seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def num_words(n):
    n = int(n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return ONES[n // 100] + " hundred" + ("" if rest == 0 else " " + num_words(rest))
    if n < 1_000_000:
        rest = n % 1000
        return num_words(n // 1000) + " thousand" + ("" if rest == 0 else " " + num_words(rest))
    return str(n)


def norm(text):
    """Compare words, not formatting: numbers spelled out, $N read as 'N dollars', % as 'percent', '2n' as '2 n'."""
    text = text.lower().replace("\u2019", "'").replace("-", " ").replace("\u2212", " minus ")
    text = re.sub(r"(\d),(\d{3})", r"\1\2", text)          # 1,400 -> 1400
    text = re.sub(r"\$(\d+)", r"\1 dollars", text)
    text = text.replace("%", " percent")
    text = text.replace("\u03c0", " pi ")                 # the recogniser writes "2π" for "two pi"
    text = re.sub(r"(\d+)\.5\b", r"\1 and a half", text)  # "12.5" == "twelve and a half"
    text = re.sub(r"(\d+)\.(\d+)\b", lambda m: m.group(1) + " point " + " ".join(m.group(2)), text)  # "1.6" == "one point six" (26 Dec, frost)
    text = text.replace("per cent", "percent")
    text = re.sub(r"\bave[ y]?ridges\b", "averages", text)     # the recogniser's spellings ("ave ridges", "aveyridges") of the synthesiser's "ave-ridges"
    text = re.sub(r"\bthee\b", "the", text)                    # recogniser spelling of a stressed "the"
    text = re.sub(r"\bpies?\b", "pi", text)                   # recogniser spelling of "pi" (23 Dec, studio-buffon-v1)
    text = re.sub(r"\bpains?\b", lambda m: m.group(0).replace("ai", "a").replace("pan", "pane"), text)  # homophone "pane" (26 Dec, glass)
    text = re.sub(r"\bsemi circle", "semicircle", text)          # recogniser hyphenates (27 Dec, jets)
    text = re.sub(r"\bhalve\b", "have", text)                    # homophones, equated on both sides (27 Dec, jets)
    text = re.sub(r"\bwhole\b", "hole", text)
    ords = {"1st": "first", "2nd": "second", "3rd": "third", "4th": "fourth", "5th": "fifth", "6th": "sixth",
            "7th": "seventh", "8th": "eighth", "9th": "ninth", "10th": "tenth", "12th": "twelfth"}
    text = re.sub(r"\b(\d+(?:st|nd|rd|th))\b", lambda m: ords.get(m.group(1), m.group(1)), text)  # "1 8th" (23 Dec, overhang)
    teens = ["eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
    text = re.sub(r"\b(" + "|".join(teens) + r") hundred\b", lambda m: str((teens.index(m.group(1)) + 11) * 100), text)  # "sixteen hundred" == "1600"
    text = re.sub(r"(\d)([a-z])\b", r"\1 \2", text)
    text = re.sub(r"\d+", lambda m: " " + num_words(m.group()) + " ", text)
    text = re.sub(r"\band\b", " ", text)            # "one hundred and twenty" == "one hundred twenty"
    return re.findall(r"[a-z']+", text)


def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = np.zeros((len(r) + 1, len(h) + 1), int)
    d[:, 0] = range(len(r) + 1)
    d[0, :] = range(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1]))
    return d[-1, -1] / max(len(r), 1)


def synth(text, out, speed=SPEED):
    subprocess.run([f"{SHERPA}/bin/sherpa-onnx-offline-tts", f"--kokoro-model={K}/model.onnx",
                    f"--kokoro-voices={K}/voices.bin", f"--kokoro-tokens={K}/tokens.txt",
                    f"--kokoro-data-dir={K}/espeak-ng-data", f"--kokoro-dict-dir={K}/dict",
                    f"--kokoro-lexicon={K}/lexicon-us-en.txt", f"--kokoro-length-scale={1 / speed:.4f}",
                    "--num-threads=4", f"--sid={VOICE_SID}", f"--output-filename={out}", text],
                   check=True, capture_output=True, env=ENV)


def finish(wav_path):
    """EMMA's finishing EQ, as specified by the owner: a 70 Hz high-pass and a -1.5 dB cut at 7.2 kHz."""
    tmp = wav_path + ".eq.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav_path, "-af",
                    "highpass=f=70,equalizer=f=7200:t=q:w=1:g=-1.5", "-ar", str(SR), tmp], check=True)
    os.replace(tmp, wav_path)


def transcribe(wav_path):
    w16 = wav_path + ".16k.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav_path, "-ar", "16000", "-ac", "1", w16], check=True)
    res = subprocess.run([f"{SHERPA}/bin/sherpa-onnx-offline", f"--encoder={P}/encoder.int8.onnx",
                          f"--decoder={P}/decoder.int8.onnx", f"--joiner={P}/joiner.int8.onnx",
                          f"--tokens={P}/tokens.txt", "--model-type=nemo_transducer", w16],
                         capture_output=True, text=True, env=ENV)
    os.remove(w16)
    for line in (res.stdout + res.stderr).splitlines():
        if line.strip().startswith("{") and '"text"' in line:
            return json.loads(line)["text"]
    return ""


def read_wav(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768, w.getframerate()


def trim(x, thresh=0.01):
    idx = np.where(np.abs(x) > thresh)[0]
    if not len(idx):
        return x
    return x[max(0, idx[0] - int(0.03 * SR)): idx[-1] + int(0.08 * SR)]


PRONOUNCE = {r"\bkilometers\b": "kilo-meters", r"\bcentimeters\b": "centi-meters", r"\baverages\b": "ave-ridges", r"\bzeros\b": "zee-rows"}   # Kokoro drops all three (20 Dec: "zeros")   # 19 Dec: Kokoro drops "centimeters"; the hyphenated spelling is heard


def say(text, out, tries=4):
    """Synthesise one line and prove every word is heard. Returns (mono float32 at 24 kHz, take record)."""
    last = None
    for pattern, repl in EXPAND.items():
        text = re.sub(pattern, repl, text)
    for attempt in range(tries):
        speed = SPEED + (0, -0.03, 0.03, -0.05)[attempt]
        spoken = text
        for pattern, repl in PRONOUNCE.items():          # spelling for the synthesiser only; the check uses text
            spoken = re.sub(pattern, repl, spoken)
        synth(spoken, out, speed)
        if USE_EMMA_EQ:
            finish(out)
        heard = transcribe(out)
        score = wer(text, heard)
        last = dict(text=text, heard=heard, wer=round(score, 3), speed=speed, attempt=attempt + 1, voice=VOICE_NAME)
        if score == 0:
            x, sr = read_wav(out)
            assert sr == SR, sr
            return trim(x), last
    raise RuntimeError(f"narration failed the word check after {tries} tries: {last}")
