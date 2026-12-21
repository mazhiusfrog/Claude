"""Hands-free voice input for Claude Code (Windows).

Listens to the microphone all the time. When you speak it records; when you stop it
transcribes locally with faster-whisper. If the sentence starts with the wake word
("Claude, ..."), the rest is typed into the Claude Code window and Enter is pressed.

Say only "Claude" and the next sentence within a few seconds is sent without it.
Say "Claude pause" / "Claude resume" to mute / unmute.

Run:  run.bat            (or: .venv\\Scripts\\python listener.py --help)
"""
import argparse
import ctypes
import ctypes.wintypes as wt
import glob
import os
import queue
import re
import subprocess
import sys
import time
import winsound

import numpy as np

# CUDA libraries installed via pip (nvidia-cublas-cu12, nvidia-cudnn-cu12)
for _d in glob.glob(os.path.join(sys.prefix, "Lib", "site-packages", "nvidia", "*", "bin")):
    os.add_dll_directory(_d)
    os.environ["PATH"] = _d + os.pathsep + os.environ.get("PATH", "")

import sounddevice as sd  # noqa: E402

RATE = 16000
BLOCK = 480  # 30 ms
MAX_SEGMENT_S = 120  # default for --max-segment

LEAD_INS = {"hey", "ok", "okay", "hi", "so"}
# How Whisper may write "Claude". "cloud"/"clod" are real words, so they only count
# when followed by a comma or other punctuation ("Cloud, open the list").
WAKE_STRICT = {"claude", "claud", "klaud", "clawed", "claudia"}
WAKE_NEEDS_PUNCT = {"cloud", "clod", "clyde", "klod"}
HALLUCINATIONS = {"", "you", "thank you", "thanks", "thank you so much", "thanks for watching",
                  "thank you for watching", "bye", "bye bye", "okay", "oh", "uh", "um", "hmm"}


def parse_args():
    p = argparse.ArgumentParser(description="Hands-free voice input for Claude Code")
    p.add_argument("--wake", default="claude", help="wake word (default: claude); 'none' sends everything (risky)")
    p.add_argument("--model", default="small", help="whisper model: tiny, base, small, medium, large-v3 (default: small)")
    p.add_argument("--language", default="en", help="speech language code, or 'auto' (default: en)")
    p.add_argument("--device", default="auto", help="cpu, cuda or auto (default: auto)")
    p.add_argument("--silence", type=float, default=0.9, help="seconds of silence that end a sentence (default: 0.9)")
    p.add_argument("--max-segment", type=float, default=MAX_SEGMENT_S,
                   help="longest message in seconds before it is cut and sent (default: 120)")
    p.add_argument("--follow", type=float, default=6.0, help="seconds after a bare wake word to keep listening (default: 6)")
    p.add_argument("--title", default=r"^[^\w\s]|claude",
                   help="regex the Windows Terminal tab title must match. Default matches Claude Code's "
                        "title (it starts with a symbol like ✳) and skips plain shell tabs")
    p.add_argument("--send", default="auto", choices=["auto", "tmux", "keys"],
                   help="tmux: send to the Claude Code tmux session in the background (no focus needed); "
                        "keys: type into the focused window; auto (default): tmux if the session exists, else keys")
    p.add_argument("--tmux-session", default="claude", help="tmux session running Claude Code (default: claude)")
    p.add_argument("--no-enter", action="store_true", help="type the text but don't press Enter")
    p.add_argument("--no-beep", action="store_true", help="no sounds")
    p.add_argument("--dry-run", action="store_true", help="only print what would be sent")
    p.add_argument("--test-file", help="process a 16 kHz mono WAV file instead of the microphone (implies --dry-run)")
    p.add_argument("--mic", default=None, help="microphone index or name part (see --list-mics)")
    p.add_argument("--list-mics", action="store_true", help="list microphones and exit")
    return p.parse_args()


# ---------- Windows: focused window and typing ----------
user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

ULONG_PTR = ctypes.c_size_t


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wt.WORD), ("wScan", wt.WORD), ("dwFlags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ULONG_PTR)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wt.LONG), ("dy", wt.LONG), ("mouseData", wt.DWORD), ("dwFlags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ULONG_PTR)]


class _INPUTUNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wt.DWORD), ("u", _INPUTUNION)]


INPUT_KEYBOARD, KEYEVENTF_KEYUP, KEYEVENTF_UNICODE = 1, 0x0002, 0x0004
VK_RETURN = 0x0D
MODIFIER_KEYS = (0x10, 0x11, 0x12, 0x5B, 0x5C)  # shift, ctrl, alt, left/right win
user32.SendInput.argtypes = [wt.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wt.UINT
user32.GetForegroundWindow.restype = wt.HWND
user32.GetAsyncKeyState.restype = ctypes.c_short


def _send(inputs):
    arr = (INPUT * len(inputs))(*inputs)
    n = user32.SendInput(len(inputs), arr, ctypes.sizeof(INPUT))
    if n != len(inputs):
        raise RuntimeError(f"SendInput blocked ({n}/{len(inputs)}); is the terminal running as administrator?")


def _key(vk=0, scan=0, flags=0):
    return INPUT(type=INPUT_KEYBOARD, u=_INPUTUNION(ki=KEYBDINPUT(vk, scan, flags, 0, 0)))


def type_text(text):
    """Type text as Unicode key events (no clipboard involved)."""
    units = text.encode("utf-16-le")
    events = []
    for i in range(0, len(units), 2):
        code = int.from_bytes(units[i:i + 2], "little")
        events += [_key(scan=code, flags=KEYEVENTF_UNICODE),
                   _key(scan=code, flags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP)]
    for i in range(0, len(events), 64):
        _send(events[i:i + 64])
        time.sleep(0.005)


def press_enter():
    _send([_key(vk=VK_RETURN), _key(vk=VK_RETURN, flags=KEYEVENTF_KEYUP)])


def modifiers_held():
    return any(user32.GetAsyncKeyState(vk) & 0x8000 for vk in MODIFIER_KEYS)


def focused_window():
    """Return (process exe name, window title) of the focused window."""
    hwnd = user32.GetForegroundWindow()
    n = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(hwnd, buf, n + 1)
    pid = wt.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    exe = ""
    h = kernel32.OpenProcess(0x1000, False, pid.value)  # PROCESS_QUERY_LIMITED_INFORMATION
    if h:
        try:
            size = wt.DWORD(1024)
            pbuf = ctypes.create_unicode_buffer(1024)
            if kernel32.QueryFullProcessImageNameW(h, 0, pbuf, ctypes.byref(size)):
                exe = os.path.basename(pbuf.value)
        finally:
            kernel32.CloseHandle(h)
    return exe, buf.value


# ---------- background sending via tmux in WSL ----------
NO_WINDOW = 0x08000000  # CREATE_NO_WINDOW


def _tmux(*args):
    return subprocess.run(["wsl.exe", "-e", "tmux", *args], capture_output=True,
                          creationflags=NO_WINDOW, timeout=10)


_tmux_cache = {"t": 0.0, "ok": False}


def tmux_available(session, max_age=30):
    if time.time() - _tmux_cache["t"] < max_age:
        return _tmux_cache["ok"]
    try:
        ok = _tmux("has-session", "-t", session).returncode == 0
    except Exception:
        ok = False
    _tmux_cache.update(t=time.time(), ok=ok)
    return ok


# Claude Code is asking a question (permission prompt / menu): typed text or Enter would answer it.
PROMPT_PATTERN = r"Do you want to|proceed\?|Yes, and don't ask|\(y/n\)|Esc to cancel"

TMUX_SCRIPT = r"""
s="$1"; enter="$2"
if tmux capture-pane -p -t "$s" | grep -v '^[[:space:]]*$' | tail -n 15 | grep -qE "$3"; then exit 3; fi
tmux load-buffer -b voice - || exit 4
tmux paste-buffer -d -b voice -t "$s" || exit 5
if [ "$enter" = 1 ]; then sleep 0.15; tmux send-keys -t "$s" Enter || exit 6; fi
"""


def tmux_send(session, text, enter):
    text = " ".join(text.split())  # no newlines: a newline would submit early
    r = subprocess.run(["wsl.exe", "-e", "sh", "-c", TMUX_SCRIPT, "sh", session, "1" if enter else "0",
                        PROMPT_PATTERN], input=text.encode("utf-8"), capture_output=True,
                       creationflags=NO_WINDOW, timeout=15)
    if r.returncode == 3:
        raise RuntimeError("Claude Code is asking a question; answer it yourself")
    if r.returncode != 0:
        raise RuntimeError(f"tmux step {r.returncode}: {r.stderr.decode(errors='replace').strip()}")


# ---------- audio segmentation ----------
class Segmenter:
    """Energy-based voice activity detection. The noise floor is a low percentile of the
    last ~5 s, so it follows steady noise (fan, music) instead of locking up."""

    def __init__(self, silence_s, max_segment_s=MAX_SEGMENT_S):
        self.max_segment_s = max_segment_s
        self.history = []
        self.silence_blocks = int(silence_s * RATE / BLOCK)
        self.pre, self.buf = [], []
        self.active = False
        self.loud_run = self.quiet_run = self.voiced = 0
        self.mute_until = 0.0

    def floor(self):
        return float(np.percentile(self.history, 20)) if self.history else 0.002

    def feed(self, block, now):
        """Feed one 30 ms block; returns a finished utterance (np.array) or None."""
        rms = float(np.sqrt(np.mean(block ** 2)) + 1e-9)
        if not self.active:
            self.history.append(rms)
            self.history = self.history[-170:]  # ~5 s
        if now < self.mute_until:  # ignore our own beeps
            return None
        loud = rms > max(self.floor() * 3.0, 0.006)
        if not self.active:
            self.pre = (self.pre + [block])[-10:]  # 300 ms pre-roll
            self.loud_run = self.loud_run + 1 if loud else 0
            if self.loud_run >= 3:
                self.active, self.buf, self.quiet_run, self.voiced = True, list(self.pre), 0, 3
            return None
        self.buf.append(block)
        if loud:
            self.quiet_run = 0
            self.voiced += 1
        else:
            self.quiet_run += 1
        if self.quiet_run >= self.silence_blocks or len(self.buf) * BLOCK > self.max_segment_s * RATE:
            audio, voiced = np.concatenate(self.buf), self.voiced
            self.active, self.loud_run, self.pre, self.buf = False, 0, [], []
            if voiced * BLOCK < 0.25 * RATE:  # clicks, coughs
                return None
            return audio
        return None


# ---------- wake word ----------
def norm(s):
    return " ".join(re.sub(r"[^\w\s']", " ", s.lower()).split())


def strip_wake(text):
    """Return (heard_wake, rest). Wake word must be the first word, or second after hey/ok."""
    words = text.strip().split()
    for i in range(min(2, len(words))):
        raw = words[i]
        w = re.sub(r"[^\w]", "", raw.lower())
        if i == 1 and re.sub(r"[^\w]", "", words[0].lower()) not in LEAD_INS:
            break
        punct_after = bool(re.search(r"[,.!?:;]$", raw)) or i == len(words) - 1
        if w in WAKE_STRICT or (w in WAKE_NEEDS_PUNCT and punct_after):
            return True, " ".join(words[i + 1:]).lstrip(",.!?:; ")
    return False, text


# ---------- speech model ----------
def load_model(args):
    from faster_whisper import WhisperModel
    device = args.device
    if device == "auto":
        try:
            import ctranslate2
            device = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
        except Exception:
            device = "cpu"
    tries = [("cuda", "float16"), ("cuda", "int8_float16"), ("cpu", "int8")] if device == "cuda" else [("cpu", "int8")]
    for dev, ctype in tries:
        try:
            m = WhisperModel(args.model, device=dev, compute_type=ctype)
            list(m.transcribe(np.zeros(RATE, dtype=np.float32), language="en")[0])  # warm-up, catches missing DLLs
            print(f"Model '{args.model}' loaded on {dev}.")
            return m
        except Exception as e:
            print(f"Could not use {dev}: {e}")
    sys.exit("No usable device for the speech model.")


HALLUCINATION_RE = re.compile(r"amara\.org|subtitles by|subscribe|like and subscribe|transcribed by", re.I)


def is_hallucination(text):
    n = norm(text)
    if n in HALLUCINATIONS or HALLUCINATION_RE.search(text):
        return True
    words = n.split()
    half = len(words) // 2
    return bool(words) and len(words) % 2 == 0 and words[:half] == words[half:] and " ".join(words[:half]) in HALLUCINATIONS


def transcribe(model, audio, language):
    segs, _ = model.transcribe(audio, language=None if language == "auto" else language,
                               beam_size=5, condition_on_previous_text=False)
    good = [s.text.strip() for s in segs if s.no_speech_prob < 0.6 and s.avg_logprob > -1.0]
    return " ".join(good).strip()


# ---------- audio sources ----------
def blocks_from_file(path):
    """Yields (timestamp, block)."""
    import wave
    with wave.open(path) as w:
        assert w.getframerate() == RATE and w.getnchannels() == 1, "need 16 kHz mono WAV"
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    data = np.concatenate([np.zeros(RATE, np.float32), data, np.zeros(7 * RATE, np.float32)])
    for i in range(0, len(data) - BLOCK, BLOCK):
        yield time.time(), data[i:i + BLOCK]


def blocks_from_mic(mic):
    """Yields (timestamp when recorded, block). Reopens the mic if it stops delivering audio."""
    q = queue.Queue()

    def cb(indata, frames, t, status):
        if status.input_overflow:
            print("  (audio overflow)")
        q.put((time.time(), indata[:, 0].copy()))

    while True:
        try:
            with sd.InputStream(samplerate=RATE, blocksize=BLOCK, channels=1, dtype="float32",
                                device=mic, callback=cb):
                while True:
                    yield q.get(timeout=5)
        except queue.Empty:
            print("  (microphone silent for 5 s, reopening)")
        except sd.PortAudioError as e:
            print(f"  (microphone error: {e}; retrying in 3 s)")
            time.sleep(3)


# ---------- main ----------
def main():
    sys.stdout.reconfigure(errors="replace")
    args = parse_args()
    if args.list_mics:
        print(sd.query_devices())
        return
    if args.test_file:
        args.dry_run = True
    mic = int(args.mic) if args.mic and args.mic.isdigit() else args.mic
    use_wake = args.wake.lower() != "none"
    if use_wake and args.wake.lower() != "claude":
        WAKE_STRICT.clear(); WAKE_NEEDS_PUNCT.clear(); WAKE_STRICT.add(args.wake.lower())
    model = load_model(args)
    seg = Segmenter(args.silence, args.max_segment)
    armed_until, paused = 0.0, False

    def beep(kind):
        if args.no_beep or args.test_file:
            return
        try:
            winsound.Beep({"wake": 880, "sent": 1320, "skip": 300}[kind], 70)
        except Exception:
            pass
        seg.mute_until = time.time() + 0.25

    src = blocks_from_file(args.test_file) if args.test_file else blocks_from_mic(mic)
    if not args.test_file and args.send != "keys":
        print(f"tmux session '{args.tmux_session}': " + ("found, sending in the background."
              if tmux_available(args.tmux_session, 0) else "not running; start Claude Code with claude-voice "
              "for background sending. Until then text is typed into the focused Claude Code window."))
    print(f"Listening. Start sentences with '{args.wake}'. Ctrl+C to quit." if use_wake
          else "Listening. Everything you say is sent. Say 'pause listening' to mute. Ctrl+C to quit.")
    tmux_used = False

    for stamp, block in src:
        audio = seg.feed(block, stamp)
        if audio is None:
            continue
        try:
            text = transcribe(model, audio, args.language)
        except Exception as e:  # e.g. CUDA error: fall back to CPU and keep running
            print(f"  (speech model error: {e}; switching to CPU)")
            args.device = "cpu"
            model = load_model(args)
            continue
        if is_hallucination(text):
            continue
        now = time.time()
        heard_wake, rest = strip_wake(text)
        if not use_wake:
            heard = True
        else:
            heard = heard_wake or now < armed_until
            if not heard_wake:
                rest = text
        if not heard:
            print(f"  (ignored) {text}")
            continue
        cmd = norm(rest)
        if cmd in ("pause", "pause listening", "stop listening"):
            paused = True; print("Paused. Say 'resume listening'."); beep("skip"); continue
        if cmd in ("resume", "resume listening", "start listening"):
            paused = False; print("Resumed."); beep("wake"); continue
        if paused:
            continue
        if not cmd:  # only the wake word
            if use_wake:
                armed_until = now + args.follow
                print("  Wake word heard, listening..."); beep("wake")
            continue
        armed_until = 0.0
        if args.dry_run:
            print(f"SEND: {rest}")
            continue
        try:
            if args.send == "tmux" or (args.send == "auto" and (tmux_used or tmux_available(args.tmux_session))):
                try:
                    tmux_send(args.tmux_session, rest, not args.no_enter)
                    tmux_used = True
                except Exception as e:
                    print(f"  (not sent: {e}) {rest}"); beep("skip")
                    continue
                print(f"SENT (background): {rest}"); beep("sent")
                continue
            exe, title = focused_window()
            if exe.lower() != "windowsterminal.exe" or not re.search(args.title, title, re.I):
                print(f"  (not sent: focused window is {exe} '{title}') {rest}"); beep("skip")
                continue
            if modifiers_held():
                print(f"  (not sent: a Ctrl/Alt/Shift/Win key is held) {rest}"); beep("skip")
                continue
            type_text(rest)
            if not args.no_enter:
                time.sleep(0.15)
                press_enter()
            print(f"SENT: {rest}"); beep("sent")
        except Exception as e:
            print(f"  (not sent: {e}) {rest}"); beep("skip")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
