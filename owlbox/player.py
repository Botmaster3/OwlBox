"""Audio playback via an mpv subprocess controlled over its JSON IPC socket.

Volume is controlled through the ALSA hardware mixer (amixer) rather than mpv's
software volume, since the HiFiBerry boards do hardware volume control and that
avoids clipping/quality loss from software attenuation.

If mpv isn't installed, or config.simulate is set, StubPlayer is used instead so
the rest of the app (web UI, engine loop) keeps working on a dev machine.
"""
from __future__ import annotations

import json
import os
import queue
import shutil
import socket
import subprocess
import threading
import time
from typing import Optional, Protocol

from . import multiroom


class PlayerError(Exception):
    pass


class AlsaMixer:
    def __init__(self, control: str, card: str = "0"):
        self.control = control
        self.card = card

    def set_percent(self, percent: int) -> None:
        percent = max(0, min(100, percent))
        subprocess.run(
            ["amixer", "-c", self.card, "sset", self.control, f"{percent}%"],
            capture_output=True,
            check=False,
        )

    def get_percent(self) -> int:
        try:
            result = subprocess.run(
                ["amixer", "-c", self.card, "sget", self.control],
                capture_output=True,
                text=True,
                check=False,
                timeout=2,
            )
        except (OSError, subprocess.TimeoutExpired):
            return 0
        for line in result.stdout.splitlines():
            if "%" in line and "[" in line:
                start = line.index("[") + 1
                end = line.index("%", start)
                try:
                    return int(line[start:end])
                except ValueError:
                    continue
        return 0


class _MpvIpc:
    """Line-delimited JSON IPC client for mpv's --input-ipc-server socket."""

    def __init__(self, socket_path: str):
        self._socket_path = socket_path
        self._sock: Optional[socket.socket] = None
        self._send_lock = threading.Lock()
        self._pending: dict[int, "queue.Queue"] = {}
        self._next_id = 1
        self._stop = False

    def connect(self, timeout: float = 5.0) -> None:
        deadline = time.monotonic() + timeout
        last_err: Optional[Exception] = None
        sock = None
        while time.monotonic() < deadline:
            try:
                sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                sock.connect(self._socket_path)
                break
            except OSError as exc:
                last_err = exc
                sock = None
                time.sleep(0.1)
        if sock is None:
            raise PlayerError(f"could not connect to mpv ipc socket: {last_err}")
        self._sock = sock
        threading.Thread(target=self._read_loop, daemon=True).start()

    def _read_loop(self) -> None:
        buffer = b""
        while not self._stop and self._sock is not None:
            try:
                chunk = self._sock.recv(4096)
            except OSError:
                break
            if not chunk:
                break
            buffer += chunk
            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                if not line.strip():
                    continue
                try:
                    msg = json.loads(line)
                except json.JSONDecodeError:
                    continue
                self._dispatch(msg)

    def _dispatch(self, msg: dict) -> None:
        request_id = msg.get("request_id")
        if request_id is not None and request_id in self._pending:
            self._pending.pop(request_id).put(msg)

    def command(self, *args, timeout: float = 3.0):
        if self._sock is None:
            raise PlayerError("mpv ipc not connected")
        with self._send_lock:
            req_id = self._next_id
            self._next_id += 1
            response_q: "queue.Queue" = queue.Queue(maxsize=1)
            self._pending[req_id] = response_q
            payload = json.dumps({"command": list(args), "request_id": req_id}) + "\n"
            try:
                self._sock.sendall(payload.encode("utf-8"))
            except OSError as exc:
                self._pending.pop(req_id, None)
                raise PlayerError(f"failed to send mpv command {args}: {exc}") from exc
        try:
            msg = response_q.get(timeout=timeout)
        except queue.Empty as exc:
            self._pending.pop(req_id, None)
            raise PlayerError(f"mpv command timed out: {args}") from exc
        if msg.get("error") != "success":
            raise PlayerError(f"mpv error for {args}: {msg.get('error')}")
        return msg.get("data")

    def close(self) -> None:
        self._stop = True
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass


class PlayerBase(Protocol):
    def start(self, multiroom_role: str = "off") -> None: ...
    def stop(self) -> None: ...
    def load_playlist(self, filepaths: list[str], start_index: int = 0, start_seconds: float = 0.0) -> None: ...
    def set_repeat_mode(self, mode: str) -> None: ...
    def set_shuffle(self, enabled: bool) -> None: ...
    def play(self) -> None: ...
    def pause(self) -> None: ...
    def toggle_pause(self) -> None: ...
    def next(self) -> None: ...
    def previous(self) -> None: ...
    def seek(self, seconds: float, absolute: bool = True) -> None: ...
    def set_volume(self, percent: int) -> None: ...
    def get_volume(self) -> int: ...
    def get_status(self) -> dict: ...
    def is_idle(self) -> bool: ...


class MpvPlayer:
    def __init__(self, config):
        self._config = config.audio
        self._process: Optional[subprocess.Popen] = None
        self._ipc: Optional[_MpvIpc] = None
        self._mixer = AlsaMixer(self._config.mixer_control, self._config.mixer_card)

    def _audio_output_args(self, multiroom_role: str) -> list[str]:
        # Default (and by far the common) path: straight to the real ALSA
        # device, completely unchanged from before Mehrraum-Wiedergabe
        # existed - "off"/"slave" both take this branch, since a Slave
        # box's own mpv never has to feed anyone else, only its local
        # snapclient does (see owlbox/multiroom.py's module docstring).
        # Only "master" changes anything: mpv writes raw PCM into the named
        # pipe snapserver reads as its source instead, at a fixed sample
        # format matching snapserver.conf's declared one exactly (see
        # scripts/install.sh's multiroom stage) - mpv resamples/converts
        # whatever the source file actually is to this on its own, same as
        # it already silently adapts to the real ALSA device's supported
        # format today.
        if multiroom_role != "master":
            return [f"--audio-device=alsa/{self._config.alsa_device}"]
        # The FIFO is a special file (created via mknod, not just "a path
        # that happens not to exist yet") - opening a path that isn't
        # already one makes mpv create a perfectly ordinary regular file
        # there instead, silently going nowhere near snapserver. /tmp is
        # commonly a tmpfs that's empty again after every reboot, so this
        # has to happen on every start, not just once at install time -
        # same reasoning as the mpv IPC socket's own os.remove() just above
        # in start(), just the opposite direction (ensure it exists here,
        # instead of ensuring a stale one is gone).
        try:
            os.mkfifo(multiroom.FIFO_PATH)
        except FileExistsError:
            pass
        return [
            "--ao=pcm",
            f"--ao-pcm-file={multiroom.FIFO_PATH}",
            "--ao-pcm-waveheader=no",
            "--audio-samplerate=48000",
            "--audio-channels=stereo",
            "--audio-format=s16",
        ]

    def start(self, multiroom_role: str = "off") -> None:
        socket_path = self._config.mpv_ipc_socket
        try:
            os.remove(socket_path)
        except FileNotFoundError:
            pass
        args = [
            self._config.mpv_binary,
            "--idle=yes",
            "--no-video",
            "--no-terminal",
            f"--input-ipc-server={socket_path}",
            *self._audio_output_args(multiroom_role),
            "--volume=100",
            "--volume-max=100",
            # Confirmed on real hardware: the kiosk's fully software-rendered
            # Chromium (no GPU access at all, see docs/hardware.md) can
            # briefly starve this process of CPU time, and mpv's default
            # audio buffer is thin enough that even a short stall shows up
            # as audible crackling/dropouts. A full second of buffer gives
            # much more slack to absorb that without it ever reaching the
            # speaker - the tradeoff (up to ~1s extra latency on
            # play/pause/seek) is irrelevant for an audiobook/story player.
            "--audio-buffer=1.0",
        ]
        self._process = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self._ipc = _MpvIpc(socket_path)
        self._ipc.connect()
        self.set_volume(self._config.default_volume)
        self._disable_auto_mute()

    def _disable_auto_mute(self) -> None:
        # HiFiBerry Amp2/DAC+ (PCM512x) ships an "Auto Mute" mixer control
        # that mutes the amp after a period of digital silence and ramps
        # back up gradually once non-silent audio resumes - confirmed on
        # real hardware as "gets quieter during pauses, needs an extended
        # stretch of continuous audio to ramp back to full volume". A plain
        # `amixer sset` only changes the live kernel state, which does NOT
        # survive a reboot unless separately persisted via alsactl - rather
        # than depend on that persisting correctly, just re-apply it on
        # every player start. Swallows failures: some cards/boards (or the
        # simulate-mode dev machine) won't have this control at all.
        subprocess.run(
            ["amixer", "-c", self._config.mixer_card, "sset", "Auto Mute", "off"],
            capture_output=True,
            check=False,
        )

    def stop(self) -> None:
        if self._ipc is not None:
            self._ipc.close()
        if self._process is not None:
            self._process.terminate()
            try:
                self._process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self._process.kill()

    def load_playlist(self, filepaths: list[str], start_index: int = 0, start_seconds: float = 0.0) -> None:
        if not filepaths or self._ipc is None:
            return
        self._ipc.command("loadfile", filepaths[0], "replace")
        for f in filepaths[1:]:
            self._ipc.command("loadfile", f, "append")
        # start_index > 0, not just truthy: confirmed on real hardware that a
        # saved resume position of -1 (mpv's own "playlist-pos" reading when
        # nothing is loaded, e.g. queried during a transient idle moment and
        # persisted as-is by save_playback_state) is truthy in Python, so a
        # plain `if start_index:` sent mpv "set_property playlist-pos -1" -
        # an invalid position that broke the load before the final
        # pause=False below ever ran, leaving the story stuck at 0:00 with
        # no progress and no sound, indefinitely (every future play of that
        # story re-loads the same poisoned -1). 0 is the correct default
        # anyway (mpv already starts a freshly loaded playlist at position 0
        # on its own), so this only needs to act on genuinely positive
        # indices.
        if start_index > 0:
            self._ipc.command("set_property", "playlist-pos", start_index)
        if start_seconds:
            self._ipc.command("seek", start_seconds, "absolute")
        self._ipc.command("set_property", "pause", False)

    def set_repeat_mode(self, mode: str) -> None:
        if self._ipc is None:
            return
        # mpv handles both loop modes entirely on its own once these are set -
        # no engine-side end-of-file/advance logic needed for either. Both
        # properties are always set explicitly (not just the one that
        # matters for `mode`) so switching straight from one mode to another
        # - e.g. "track" to "folder" - can't leave the previous mode's
        # property still active underneath.
        self._ipc.command("set_property", "loop-file", "inf" if mode == "track" else "no")
        self._ipc.command("set_property", "loop-playlist", "inf" if mode == "folder" else "no")

    def set_shuffle(self, enabled: bool) -> None:
        if self._ipc is None:
            return
        # mpv's own playlist-shuffle/-unshuffle commands, not a persistent
        # property like the loop modes above - shuffle randomizes the
        # playlist array in place once, unshuffle restores mpv's remembered
        # original order. Both are safe to call on an already-playing
        # playlist (the currently playing entry keeps playing, only the
        # order of the rest changes) - swallowed like next()/previous()
        # below since there's nothing to recover into if e.g. unshuffle has
        # no original order left to restore to.
        try:
            self._ipc.command("playlist-shuffle" if enabled else "playlist-unshuffle")
        except PlayerError:
            pass

    def play(self) -> None:
        self._ipc.command("set_property", "pause", False)

    def pause(self) -> None:
        self._ipc.command("set_property", "pause", True)

    def toggle_pause(self) -> None:
        try:
            paused = self._ipc.command("get_property", "pause")
        except PlayerError:
            paused = False
        self._ipc.command("set_property", "pause", not paused)

    def next(self) -> None:
        try:
            self._ipc.command("playlist-next", "weak")
        except PlayerError:
            pass

    def previous(self) -> None:
        try:
            self._ipc.command("playlist-prev", "weak")
        except PlayerError:
            pass

    def seek(self, seconds: float, absolute: bool = True) -> None:
        self._ipc.command("seek", seconds, "absolute" if absolute else "relative")

    def set_volume(self, percent: int) -> None:
        self._mixer.set_percent(percent)

    def get_volume(self) -> int:
        return self._mixer.get_percent()

    def is_idle(self) -> bool:
        """True, sobald mpv nichts mehr abspielt - z.B. nach dem letzten Track
        einer Geschichte (--idle=yes). Eine einzelne IPC-Abfrage statt des ganzen
        get_status(), weil die Engine das jede Sekunde prüft."""
        if self._ipc is None:
            return True
        try:
            return bool(self._ipc.command("get_property", "idle-active"))
        except PlayerError:
            return False

    def get_status(self) -> dict:
        def prop(name, default=None):
            try:
                return self._ipc.command("get_property", name)
            except PlayerError:
                return default

        paused = bool(prop("pause", True))
        idle = bool(prop("idle-active", False))
        return {
            "playing": (not paused) and (not idle),
            "paused": paused,
            "time_pos": prop("time-pos", 0.0) or 0.0,
            "duration": prop("duration", 0.0) or 0.0,
            "playlist_pos": prop("playlist-pos", 0) or 0,
            "playlist_count": prop("playlist-count", 0) or 0,
            # NOT self.get_volume() here on purpose - confirmed on real
            # hardware as the actual cause of a "continuous crackling during
            # playback" complaint that had nothing to do with config.txt/
            # kernel overlays: get_status() is on a hot path (every engine
            # loop tick via _check_auto_sleep, every position-autosave tick,
            # and every /api/state poll - which fires every second from
            # every open page, kiosk included) and get_volume() forks an
            # `amixer` subprocess. None of get_status()'s callers actually
            # need "volume" except Engine.get_state(), which already
            # overrides this key with its own tracked value right after
            # calling here (see the comment there) - so this key is a
            # placeholder purely to keep the dict shape self-documenting;
            # its value is never read.
            "volume": 0,
            "eof": bool(prop("eof-reached", False)),
        }


class StubPlayer:
    """No-op player used in simulate mode or when mpv isn't installed."""

    def __init__(self, config):
        self._volume = config.audio.default_volume
        self._playlist: list[str] = []
        self._index = 0
        self._paused = True
        self._position = 0.0
        self._repeat_mode = "off"
        self._shuffle_enabled = False
        self._finished = False

    def start(self, multiroom_role: str = "off") -> None:
        pass

    def stop(self) -> None:
        pass

    def load_playlist(self, filepaths: list[str], start_index: int = 0, start_seconds: float = 0.0) -> None:
        self._playlist = list(filepaths)
        # Clamp to >= 0 first - a poisoned/negative saved start_index (see
        # MpvPlayer.load_playlist for how that can happen) would otherwise
        # leave self._index negative too instead of falling back to track 0.
        self._index = min(max(start_index, 0), max(len(filepaths) - 1, 0))
        self._position = start_seconds
        self._paused = False
        self._finished = False

    def simulate_finish(self) -> None:
        """Nur für Tests/Simulation: tut so, als wäre der letzte Track zu Ende."""
        self._finished = True

    def is_idle(self) -> bool:
        return self._finished or not self._playlist

    def set_repeat_mode(self, mode: str) -> None:
        # No actual playback loop to drive here (StubPlayer never simulates
        # time passing on its own) - just recorded so tests/dev mode can
        # confirm the Engine asked for the right mode.
        self._repeat_mode = mode

    def set_shuffle(self, enabled: bool) -> None:
        self._shuffle_enabled = enabled

    def play(self) -> None:
        self._paused = False

    def pause(self) -> None:
        self._paused = True

    def toggle_pause(self) -> None:
        self._paused = not self._paused

    def next(self) -> None:
        if self._index < len(self._playlist) - 1:
            self._index += 1
            self._position = 0.0

    def previous(self) -> None:
        if self._index > 0:
            self._index -= 1
            self._position = 0.0

    def seek(self, seconds: float, absolute: bool = True) -> None:
        self._position = max(0.0, seconds if absolute else self._position + seconds)

    def set_volume(self, percent: int) -> None:
        self._volume = max(0, min(100, percent))

    def get_volume(self) -> int:
        return self._volume

    def get_status(self) -> dict:
        return {
            "playing": (not self._paused) and bool(self._playlist) and not self._finished,
            "paused": self._paused,
            "time_pos": self._position,
            "duration": 0.0,
            "playlist_pos": self._index,
            "playlist_count": len(self._playlist),
            "volume": self._volume,
            "eof": False,
        }


def create_player(config) -> PlayerBase:
    if config.simulate or shutil.which(config.audio.mpv_binary) is None:
        return StubPlayer(config)
    return MpvPlayer(config)
