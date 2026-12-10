from __future__ import annotations

import logging
import os
import shutil
import tempfile
import uuid
import zipfile
from datetime import datetime
from pathlib import Path

from flask import Blueprint, after_this_request, current_app, jsonify, request, send_file, session
from werkzeug.utils import secure_filename

from .. import multiroom, network, repository, system_info
from ..db import backup_to
from ..engine import FUNCTION_ACTION_VALUES
from ..media_utils import is_allowed_audio, is_allowed_browser_audio, is_allowed_image, probe_audio
from .auth import admin_required

logger = logging.getLogger("owlbox.web")

api_bp = Blueprint("api", __name__)


def _engine():
    return current_app.config["ENGINE"]


def _config():
    return current_app.config["OWLBOX_CONFIG"]


def _is_loopback_request() -> bool:
    # Deliberately request.remote_addr (the actual TCP peer address the WSGI
    # server saw), not any client-supplied header - those can be spoofed by
    # anyone on the LAN, remote_addr can't. Good enough to trust a caller as
    # "running on this same Pi" without needing a shared secret in
    # config.yaml or an admin login flow a headless system script has no way
    # to complete - see /api/airplay/session-* below, the one place this is
    # used.
    return request.remote_addr in ("127.0.0.1", "::1")


def _story_to_dict(story: repository.Story) -> dict:
    tracks = [] if story.stream_url else repository.get_tracks(story.id)
    return {
        "id": story.id,
        "title": story.title,
        "uid": story.uid,
        "cover_url": f"/media/{story.id}/{story.cover_path}" if story.cover_path else None,
        "stream_url": story.stream_url,
        "shuffle": story.shuffle,
        "repeat": story.repeat,
        "play_count": story.play_count,
        "total_seconds": story.total_seconds,
        "last_played_at": story.last_played_at,
        "created_at": story.created_at,
        "track_count": len(tracks),
        "tracks": [
            {"id": t.id, "position": t.position, "filename": t.filename, "title": t.title, "duration": t.duration}
            for t in tracks
        ],
    }


# -- player state & controls -------------------------------------------------


@api_bp.route("/state")
def state():
    return jsonify(_engine().get_state())


@api_bp.route("/control/play", methods=["POST"])
def control_play():
    _engine().manual_play()
    return jsonify({"ok": True})


@api_bp.route("/control/pause", methods=["POST"])
def control_pause():
    _engine().manual_pause()
    return jsonify({"ok": True})


@api_bp.route("/control/toggle", methods=["POST"])
def control_toggle():
    _engine().manual_toggle_pause()
    return jsonify({"ok": True})


@api_bp.route("/control/next", methods=["POST"])
def control_next():
    _engine().manual_next()
    return jsonify({"ok": True})


@api_bp.route("/control/prev", methods=["POST"])
def control_prev():
    _engine().manual_prev()
    return jsonify({"ok": True})


@api_bp.route("/control/volume", methods=["POST"])
def control_volume():
    data = request.get_json(silent=True) or {}
    try:
        level = int(data["level"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "expected integer 'level'"}), 400
    _engine().manual_set_volume(level)
    return jsonify({"ok": True})


@api_bp.route("/control/seek", methods=["POST"])
def control_seek():
    data = request.get_json(silent=True) or {}
    try:
        seconds = float(data["seconds"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "expected number 'seconds'"}), 400
    _engine().manual_seek_to(seconds)
    return jsonify({"ok": True})


@api_bp.route("/control/stop", methods=["POST"])
def control_stop():
    _engine().stop_playback()
    return jsonify({"ok": True})


@api_bp.route("/game-mode/toggle", methods=["POST"])
@admin_required
def toggle_game_mode():
    # The only other way to reach toggle_game_mode() so far was scanning a
    # dedicated RFID function tag (see engine.py's _execute_function_action)
    # - this gives the same toggle to anyone logged into the admin UI,
    # without needing a chip for it at all. Admin-gated (unlike the plain
    # playback controls above, which the unauthenticated kiosk itself also
    # calls) since this button only ever lives behind a login.
    _engine().toggle_game_mode()
    return jsonify({"active": _engine().get_state()["game_mode"]["active"]})


# -- library ------------------------------------------------------------


@api_bp.route("/stories")
def list_stories():
    return jsonify([_story_to_dict(s) for s in repository.list_stories()])


@api_bp.route("/library/stats")
@admin_required
def library_stats():
    return jsonify(repository.get_listening_stats())


@api_bp.route("/stories/<int:story_id>")
def get_story(story_id):
    story = repository.get_story(story_id)
    if story is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(_story_to_dict(story))


def _store_audio_upload(story_dir: Path, upload) -> tuple[str, str]:
    """Speichert eine hochgeladene Audiodatei und gibt (Dateiname, Titel-Vorschlag) zurück.

    Mehrere CDs einer Geschichte haben oft gleich benannte Dateien ("01 Kapitel.mp3"
    auf CD 1 und CD 2). Der Browser schickt im Ordner-Modus den relativen Pfad mit
    (z. B. "Hörspiel/CD2/01 Kapitel.mp3"); der Unterordner kommt deshalb als Präfix
    in den Dateinamen, und bereits vorhandene Namen bekommen eine Nummer angehängt –
    so überschreibt eine CD nie die andere.
    """
    raw = (upload.filename or "").replace("\\", "/")
    parts = [p for p in raw.split("/") if p not in ("", ".", "..")]
    base = parts[-1] if parts else "audio"
    # nur der direkte Elternordner (z. B. "CD2"), nicht der ganze Pfad
    prefix = secure_filename(parts[-2]) if len(parts) >= 2 else ""
    name = secure_filename(base) or "audio"
    suffix_orig = Path(base).suffix.lower()
    if suffix_orig and not name.lower().endswith(suffix_orig):
        # z. B. "日本語.mp3" -> secure_filename liefert nur "mp3": Endung retten
        name = f"{Path(name).stem or 'audio'}{suffix_orig}"
    if prefix:
        name = f"{prefix}_{name}"
    stem, suffix = Path(name).stem, Path(name).suffix
    candidate, n = name, 2
    while (story_dir / candidate).exists():
        candidate = f"{stem}_{n}{suffix}"
        n += 1
    upload.save(story_dir / candidate)
    return candidate, Path(base).stem


@api_bp.route("/stories", methods=["POST"])
@admin_required
def create_story():
    title = request.form.get("title", "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 400

    stream_url = request.form.get("stream_url", "").strip()
    audio_files = [f for f in request.files.getlist("audio_files") if f and f.filename]

    if stream_url:
        if not stream_url.startswith(("http://", "https://")):
            return jsonify({"error": "stream_url must start with http:// or https://"}), 400
    elif not audio_files:
        return jsonify({"error": "at least one audio file or a stream_url is required"}), 400
    else:
        for f in audio_files:
            if not is_allowed_audio(f.filename):
                return jsonify({"error": f"unsupported audio file: {f.filename}"}), 400

    cover = request.files.get("cover")
    if cover and cover.filename and not is_allowed_image(cover.filename):
        return jsonify({"error": f"unsupported cover image: {cover.filename}"}), 400

    story = repository.create_story(title=title, stream_url=stream_url or None)
    story_dir = _config().media_dir / str(story.id)
    story_dir.mkdir(parents=True, exist_ok=True)

    if cover and cover.filename:
        cover_filename = "cover" + Path(secure_filename(cover.filename)).suffix.lower()
        cover.save(story_dir / cover_filename)
        repository.set_cover_path(story.id, cover_filename)

    if not stream_url:
        for position, f in enumerate(audio_files):
            filename, fallback_title = _store_audio_upload(story_dir, f)
            duration, tag_title = probe_audio(story_dir / filename)
            track_title = tag_title or fallback_title
            repository.add_track(story.id, position, filename, track_title, duration)

    uid = request.form.get("uid", "").strip()
    if uid:
        repository.assign_uid(story.id, uid)

    return jsonify(_story_to_dict(repository.get_story(story.id))), 201


@api_bp.route("/tracks")
@admin_required
def list_all_tracks():
    """Every track in the library (grouped by its story on the frontend) -
    source list for building a playlist out of already-uploaded tracks."""
    return jsonify(repository.list_all_tracks())


@api_bp.route("/stories/from-tracks", methods=["POST"])
@admin_required
def create_story_from_tracks():
    """Creates a new story ('playlist') out of tracks that already live
    under other stories, instead of uploading new files. Each source file
    is hard-linked (falling back to a copy across filesystems) into the
    new story's own media directory - same on-disk layout create_story()
    produces, so playback, shuffle/repeat, resume position, chip
    assignment etc. all work identically without any further changes."""
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 400

    track_ids = data.get("track_ids")
    if not isinstance(track_ids, list) or not track_ids:
        return jsonify({"error": "at least one track_id is required"}), 400

    source_tracks = []
    for track_id in track_ids:
        try:
            track = repository.get_track(int(track_id))
        except (TypeError, ValueError):
            track = None
        if track is None:
            return jsonify({"error": f"track {track_id} not found"}), 400
        source_tracks.append(track)

    media_dir = _config().media_dir
    story = repository.create_story(title=title)
    story_dir = media_dir / str(story.id)
    story_dir.mkdir(parents=True, exist_ok=True)

    for position, track in enumerate(source_tracks):
        src_path = media_dir / str(track.story_id) / track.filename
        # Prefix with the position so same-named files from different
        # source stories can't collide inside the new playlist's folder.
        dest_filename = f"{position:03d}_{track.filename}"
        dest_path = story_dir / dest_filename
        try:
            os.link(src_path, dest_path)
        except OSError:
            # Cross-device (e.g. media_dir spans two mounts) or the
            # filesystem just doesn't support hardlinks - fall back to a
            # real copy so the playlist still works either way.
            shutil.copy2(src_path, dest_path)
        repository.add_track(
            story.id, position, dest_filename, track.title, track.duration, source_track_id=track.id
        )

    cover_story_id = data.get("cover_story_id")
    if cover_story_id:
        source_story = repository.get_story(int(cover_story_id))
        if source_story and source_story.cover_path:
            src_cover = media_dir / str(source_story.id) / source_story.cover_path
            cover_filename = "cover" + Path(source_story.cover_path).suffix.lower()
            try:
                os.link(src_cover, story_dir / cover_filename)
            except OSError:
                shutil.copy2(src_cover, story_dir / cover_filename)
            repository.set_cover_path(story.id, cover_filename)

    uid = (data.get("uid") or "").strip()
    if uid:
        repository.assign_uid(story.id, uid)

    return jsonify(_story_to_dict(repository.get_story(story.id))), 201


@api_bp.route("/stories/<int:story_id>", methods=["DELETE"])
@admin_required
def delete_story(story_id):
    story = repository.get_story(story_id)
    if story is None:
        return jsonify({"error": "not found"}), 404
    # Any track hard-linked into a playlist from one of this story's tracks
    # gets its DB row cascade-deleted automatically (tracks.source_track_id
    # ON DELETE CASCADE) - collected here first since that only happens
    # once delete_story() actually runs, and cleaning up the now-orphaned
    # hard-linked file on disk needs to know where each one lived.
    seed_ids = [t.id for t in repository.get_tracks(story_id)]
    cascaded = repository.get_cascade_track_ids(seed_ids)
    repository.delete_story(story_id)
    media_dir = _config().media_dir
    shutil.rmtree(media_dir / str(story_id), ignore_errors=True)
    for track in cascaded:
        if track.story_id == story_id:
            continue  # already gone via rmtree above
        (media_dir / str(track.story_id) / track.filename).unlink(missing_ok=True)
    return jsonify({"ok": True})


@api_bp.route("/stories/<int:story_id>/play", methods=["POST"])
@admin_required
def play_story(story_id):
    if not _engine().play_story(story_id):
        return jsonify({"error": "not found"}), 404
    return jsonify({"ok": True})


# -- Warteschlange: mehrere Geschichten nacheinander -------------------------


@api_bp.route("/queue", methods=["POST"])
@admin_required
def queue_add():
    data = request.get_json(silent=True) or {}
    try:
        story_id = int(data["story_id"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "expected integer 'story_id'"}), 400
    result = _engine().queue_add(story_id)
    if result is None:
        return jsonify({"error": "not found"}), 404
    return jsonify({"ok": True, "result": result})


@api_bp.route("/queue", methods=["DELETE"])
@admin_required
def queue_clear():
    _engine().queue_clear()
    return jsonify({"ok": True})


@api_bp.route("/queue/<int:index>", methods=["DELETE"])
@admin_required
def queue_remove(index):
    story_id = request.args.get("story_id", type=int)
    if not _engine().queue_remove(index, story_id):
        return jsonify({"error": "not found"}), 404
    return jsonify({"ok": True})


@api_bp.route("/queue/<int:index>/move", methods=["POST"])
@admin_required
def queue_move(index):
    data = request.get_json(silent=True) or {}
    direction = data.get("direction")
    if type(direction) is not int or direction not in (-1, 1):
        return jsonify({"error": "expected 'direction' -1 or 1"}), 400
    story_id = data.get("story_id")
    if story_id is not None and type(story_id) is not int:
        return jsonify({"error": "expected integer 'story_id'"}), 400
    if not _engine().queue_move(index, direction, story_id):
        return jsonify({"error": "not found"}), 404
    return jsonify({"ok": True})


@api_bp.route("/stories/<int:story_id>/assign", methods=["POST"])
@admin_required
def assign_story(story_id):
    data = request.get_json(silent=True) or {}
    uid = (data.get("uid") or "").strip()
    if not uid:
        return jsonify({"error": "uid is required"}), 400
    if repository.get_story(story_id) is None:
        return jsonify({"error": "not found"}), 404
    repository.assign_uid(story_id, uid)
    return jsonify({"ok": True})


@api_bp.route("/stories/<int:story_id>/unassign", methods=["POST"])
@admin_required
def unassign_story(story_id):
    if repository.get_story(story_id) is None:
        return jsonify({"error": "not found"}), 404
    repository.remove_story_uid(story_id)
    return jsonify({"ok": True})


@api_bp.route("/stories/<int:story_id>/cover", methods=["POST"])
@admin_required
def set_cover(story_id):
    # Was previously only settable once, at creation time (create_story()/
    # stories_from_tracks() below) - most noticeable for Livestream-URL and
    # Ganzer-Ordner imports, where a cover is picked (or skipped) before
    # there's necessarily a good one to hand, with no way back afterward.
    # This is that way back, for every story regardless of how it was
    # originally created.
    story = repository.get_story(story_id)
    if story is None:
        return jsonify({"error": "not found"}), 404
    cover = request.files.get("cover")
    if not cover or not cover.filename:
        return jsonify({"error": "cover file is required"}), 400
    if not is_allowed_image(cover.filename):
        return jsonify({"error": f"unsupported cover image: {cover.filename}"}), 400

    story_dir = _config().media_dir / str(story_id)
    story_dir.mkdir(parents=True, exist_ok=True)
    # Old cover file might have had a different extension (e.g. replacing a
    # .png with a .jpg) - remove it first so it doesn't linger orphaned
    # alongside the new one, unreferenced but still taking up space.
    if story.cover_path:
        (story_dir / story.cover_path).unlink(missing_ok=True)
    cover_filename = "cover" + Path(secure_filename(cover.filename)).suffix.lower()
    cover.save(story_dir / cover_filename)
    repository.set_cover_path(story_id, cover_filename)
    return jsonify(_story_to_dict(repository.get_story(story_id)))


@api_bp.route("/stories/<int:story_id>/cover", methods=["DELETE"])
@admin_required
def remove_cover(story_id):
    story = repository.get_story(story_id)
    if story is None:
        return jsonify({"error": "not found"}), 404
    if story.cover_path:
        (_config().media_dir / str(story_id) / story.cover_path).unlink(missing_ok=True)
        repository.set_cover_path(story_id, None)
    return jsonify(_story_to_dict(repository.get_story(story_id)))


@api_bp.route("/stories/<int:story_id>/flags", methods=["POST"])
@admin_required
def set_flags(story_id):
    data = request.get_json(silent=True) or {}
    if repository.get_story(story_id) is None:
        return jsonify({"error": "not found"}), 404
    shuffle = data.get("shuffle")
    if shuffle is not None:
        # Routed through the Engine (not repository directly) so a change
        # to the currently-playing story's shuffle flag takes effect
        # immediately instead of only on the next chip scan.
        _engine().set_story_shuffle(story_id, bool(shuffle))
    repeat = data.get("repeat")
    if repeat is not None:
        # Same reasoning as shuffle above.
        if not _engine().set_story_repeat(story_id, repeat):
            return jsonify({"error": "invalid repeat mode"}), 400
    return jsonify({"ok": True})


@api_bp.route("/stories/<int:story_id>/tracks", methods=["POST"])
@admin_required
def add_tracks(story_id):
    story = repository.get_story(story_id)
    if story is None:
        return jsonify({"error": "not found"}), 404
    if story.stream_url:
        return jsonify({"error": "cannot add tracks to a livestream story"}), 400
    audio_files = [f for f in request.files.getlist("audio_files") if f and f.filename]
    if not audio_files:
        return jsonify({"error": "at least one audio file is required"}), 400
    for f in audio_files:
        if not is_allowed_audio(f.filename):
            return jsonify({"error": f"unsupported audio file: {f.filename}"}), 400
    story_dir = _config().media_dir / str(story_id)
    story_dir.mkdir(parents=True, exist_ok=True)
    next_pos = repository.next_track_position(story_id)
    for offset, f in enumerate(audio_files):
        filename, fallback_title = _store_audio_upload(story_dir, f)
        duration, tag_title = probe_audio(story_dir / filename)
        repository.add_track(story_id, next_pos + offset, filename, tag_title or fallback_title, duration)
    return jsonify(_story_to_dict(repository.get_story(story_id)))


@api_bp.route("/stories/<int:story_id>/tracks/<int:track_id>", methods=["DELETE"])
@admin_required
def delete_track(story_id, track_id):
    # Includes track_id itself (the recursive query's base case) plus any
    # playlist's hard-linked copy of it - same reasoning as delete_story above.
    cascaded = repository.get_cascade_track_ids([track_id])
    repository.delete_track(track_id)
    media_dir = _config().media_dir
    for track in cascaded:
        (media_dir / str(track.story_id) / track.filename).unlink(missing_ok=True)
    return jsonify({"ok": True})


@api_bp.route("/stories/<int:story_id>/tracks/reorder", methods=["POST"])
@admin_required
def reorder_tracks(story_id):
    data = request.get_json(silent=True) or {}
    track_ids = data.get("track_ids")
    if not isinstance(track_ids, list):
        return jsonify({"error": "expected list 'track_ids'"}), 400
    repository.reorder_tracks(story_id, [int(i) for i in track_ids])
    return jsonify({"ok": True})


# -- RFID scans -----------------------------------------------------------


@api_bp.route("/scans/last")
def last_scan():
    return jsonify(repository.get_last_scan())


# -- system ---------------------------------------------------------------


@api_bp.route("/system/shutdown", methods=["POST"])
@admin_required
def system_shutdown():
    _engine().request_shutdown()
    return jsonify({"ok": True})


@api_bp.route("/system/restart", methods=["POST"])
@admin_required
def system_restart():
    _engine().request_restart()
    return jsonify({"ok": True})


@api_bp.route("/system/hostname", methods=["GET"])
@admin_required
def system_get_hostname():
    # Read on every call rather than cached anywhere - the system hostname
    # is the single source of truth here (see system_info.py), never
    # duplicated into a DB setting that could drift from it.
    return jsonify({"hostname": system_info.get_hostname()})


@api_bp.route("/system/hostname", methods=["POST"])
@admin_required
def system_set_hostname():
    data = request.get_json(silent=True) or {}
    ok, result = system_info.set_hostname(str(data.get("hostname", "")))
    if ok:
        return jsonify({"ok": True, "hostname": result})
    return jsonify({"ok": False, "error": result}), 400


@api_bp.route("/system/backup", methods=["GET"])
@admin_required
def system_backup():
    """Downloads a ZIP with a consistent DB snapshot plus the whole media
    folder - the only way to recover the library if the SD card dies."""
    config = _config()
    tmp_dir = tempfile.mkdtemp(prefix="owlbox-backup-")
    db_snapshot = os.path.join(tmp_dir, "owlbox.db")
    zip_path = os.path.join(tmp_dir, "backup.zip")
    try:
        backup_to(db_snapshot)
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(db_snapshot, arcname="owlbox.db")
            media_dir = config.media_dir
            if media_dir.exists():
                for path in media_dir.rglob("*"):
                    if path.is_file():
                        zf.write(path, arcname=str(Path("media") / path.relative_to(media_dir)))
    except Exception:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise

    @after_this_request
    def cleanup(response):
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return response

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return send_file(
        zip_path,
        as_attachment=True,
        download_name=f"owlbox-backup-{timestamp}.zip",
        mimetype="application/zip",
    )


@api_bp.route("/system/update/check", methods=["GET"])
@admin_required
def system_update_check():
    from ..update import check_update

    result = check_update()
    return jsonify(result), (200 if result["ok"] else 500)


@api_bp.route("/system/update", methods=["POST"])
@admin_required
def system_update():
    from ..update import run_update

    result = run_update()
    return jsonify(result), (200 if result["ok"] else 500)


# -- dev tools (only meaningful with the simulated RFID reader) --------------


@api_bp.route("/dev/simulate-scan", methods=["POST"])
@admin_required
def simulate_scan():
    if not _config().simulate:
        return jsonify({"error": "only available with simulate: true"}), 404
    data = request.get_json(silent=True) or {}
    uid = (data.get("uid") or "").strip()
    if not uid:
        return jsonify({"error": "uid is required"}), 400
    _engine().simulate_scan(uid, hold_seconds=data.get("hold_seconds"))
    return jsonify({"ok": True})


@api_bp.route("/dev/simulate-remove", methods=["POST"])
@admin_required
def simulate_remove():
    if not _config().simulate:
        return jsonify({"error": "only available with simulate: true"}), 404
    _engine().simulate_remove()
    return jsonify({"ok": True})


# -- function tags (control cards) -----------------------------------------


@api_bp.route("/function-tags")
@admin_required
def list_function_tags():
    return jsonify(repository.list_function_tags())


@api_bp.route("/function-tags", methods=["POST"])
@admin_required
def create_function_tag():
    data = request.get_json(silent=True) or {}
    uid = (data.get("uid") or "").strip()
    action = (data.get("action") or "").strip()
    if not uid:
        return jsonify({"error": "uid is required"}), 400
    if action not in FUNCTION_ACTION_VALUES:
        return jsonify({"error": f"unknown action: {action}"}), 400
    repository.set_function_tag(uid, action)
    return jsonify({"ok": True})


@api_bp.route("/function-tags/<uid>", methods=["DELETE"])
@admin_required
def delete_function_tag(uid):
    repository.delete_function_tag(uid)
    return jsonify({"ok": True})


# -- parent tags (Eltern-Chips: RFID login + QR code on the kiosk display) ---


@api_bp.route("/parent-tags")
@admin_required
def list_parent_tags():
    return jsonify(repository.list_parent_tags())


@api_bp.route("/parent-tags", methods=["POST"])
@admin_required
def create_parent_tag():
    data = request.get_json(silent=True) or {}
    uid = (data.get("uid") or "").strip()
    label = (data.get("label") or "").strip()
    if not uid:
        return jsonify({"error": "uid is required"}), 400
    if not label:
        return jsonify({"error": "label is required"}), 400
    repository.add_parent_tag(uid, label)
    return jsonify({"ok": True})


@api_bp.route("/parent-tags/<uid>", methods=["DELETE"])
@admin_required
def delete_parent_tag(uid):
    repository.delete_parent_tag(uid)
    return jsonify({"ok": True})


@api_bp.route("/auth/rfid-login", methods=["POST"])
def rfid_login():
    data = request.get_json(silent=True) or {}
    uid = (data.get("uid") or "").strip()
    if not uid:
        return jsonify({"error": "uid is required"}), 400
    if not repository.is_parent_tag(uid):
        return jsonify({"error": "Chip nicht als Eltern-Chip hinterlegt."}), 401
    session["authed"] = True
    return jsonify({"ok": True})


# -- volume settings + sleep timer -------------------------------------------


@api_bp.route("/settings/volume", methods=["POST"])
@admin_required
def update_volume_settings():
    data = request.get_json(silent=True) or {}
    if "max_volume" in data:
        try:
            _engine().set_max_volume(int(data["max_volume"]))
        except (TypeError, ValueError):
            return jsonify({"error": "max_volume must be an integer"}), 400
    if "volume_step" in data:
        try:
            _engine().set_volume_step(int(data["volume_step"]))
        except (TypeError, ValueError):
            return jsonify({"error": "volume_step must be an integer"}), 400
    if "current_volume" in data:
        try:
            _engine().manual_set_volume(int(data["current_volume"]))
        except (TypeError, ValueError):
            return jsonify({"error": "current_volume must be an integer"}), 400
    return jsonify(_engine().get_state()["settings"])


@api_bp.route("/settings/brightness", methods=["POST"])
@admin_required
def update_brightness():
    data = request.get_json(silent=True) or {}
    if "min_brightness" in data:
        try:
            _engine().set_min_brightness(int(data["min_brightness"]))
        except (TypeError, ValueError):
            return jsonify({"error": "min_brightness must be an integer"}), 400
    if "max_brightness" in data:
        try:
            _engine().set_max_brightness(int(data["max_brightness"]))
        except (TypeError, ValueError):
            return jsonify({"error": "max_brightness must be an integer"}), 400
    if "brightness_step" in data:
        try:
            _engine().set_brightness_step(int(data["brightness_step"]))
        except (TypeError, ValueError):
            return jsonify({"error": "brightness_step must be an integer"}), 400
    if "brightness" in data:
        try:
            _engine().manual_set_brightness(int(data["brightness"]))
        except (TypeError, ValueError):
            return jsonify({"error": "brightness must be an integer"}), 400
    if "night_brightness" in data:
        try:
            _engine().set_night_brightness(int(data["night_brightness"]))
        except (TypeError, ValueError):
            return jsonify({"error": "night_brightness must be an integer"}), 400
    if "night_mode_active" in data:
        _engine().set_night_mode_active(bool(data["night_mode_active"]))
    return jsonify(_engine().get_state()["settings"])


@api_bp.route("/settings/auto-sleep", methods=["POST"])
@admin_required
def update_auto_sleep():
    data = request.get_json(silent=True) or {}
    if "auto_sleep_minutes" in data:
        try:
            _engine().set_auto_sleep_minutes(int(data["auto_sleep_minutes"]))
        except (TypeError, ValueError):
            return jsonify({"error": "auto_sleep_minutes must be an integer"}), 400
    return jsonify(_engine().get_state()["settings"])


@api_bp.route("/settings/alarm", methods=["POST"])
@admin_required
def update_alarm():
    data = request.get_json(silent=True) or {}
    enabled = bool(data.get("alarm_enabled"))
    time_str = str(data.get("alarm_time") or "07:00")
    try:
        raw_story_id = data.get("alarm_story_id")
        story_id = int(raw_story_id) if raw_story_id else None
        fade_seconds = int(data.get("alarm_fade_seconds", 60))
        raw_volume_percent = data.get("alarm_volume_percent")
        volume_percent = int(raw_volume_percent) if raw_volume_percent is not None else None
    except (TypeError, ValueError):
        return jsonify({"error": "alarm_story_id/alarm_fade_seconds/alarm_volume_percent must be integers"}), 400
    try:
        _engine().set_alarm(enabled, time_str, story_id, fade_seconds, volume_percent)
    except ValueError as err:
        return jsonify({"error": str(err)}), 400
    return jsonify(_engine().get_state()["alarm"])


@api_bp.route("/settings/chime", methods=["POST"])
@admin_required
def update_chime():
    from .. import feedback

    data = request.get_json(silent=True) or {}
    engine = _engine()
    if "chime_volume_percent" in data:
        try:
            engine.set_chime_volume_percent(int(data["chime_volume_percent"]))
        except (TypeError, ValueError):
            return jsonify({"error": "chime_volume_percent must be an integer"}), 400
    chime_enabled = data.get("chime_enabled")
    if isinstance(chime_enabled, dict):
        for name, enabled in chime_enabled.items():
            if name in feedback.CHIMES:
                engine.set_chime_type_enabled(name, bool(enabled))
    return jsonify(engine.get_state()["settings"])


@api_bp.route("/settings/chime/test", methods=["POST"])
@admin_required
def test_chime():
    from .. import feedback

    data = request.get_json(silent=True) or {}
    name = data.get("name", "known")
    if name not in feedback.CHIMES:
        return jsonify({"error": "unknown chime name"}), 400
    volume_percent = data.get("chime_volume_percent")
    if volume_percent is not None:
        try:
            volume_percent = int(volume_percent)
        except (TypeError, ValueError):
            return jsonify({"error": "chime_volume_percent must be an integer"}), 400
    _engine().test_chime(name, volume_percent)
    return jsonify({"ok": True})


@api_bp.route("/settings/theme", methods=["POST"])
@admin_required
def update_theme():
    data = request.get_json(silent=True) or {}
    name = data.get("theme")
    if not name or not _engine().set_theme(name):
        return jsonify({"error": "unknown theme"}), 400
    return jsonify(_engine().get_state()["settings"])


@api_bp.route("/settings/theme/auto", methods=["POST"])
@admin_required
def update_theme_auto():
    data = request.get_json(silent=True) or {}
    theme_id = data.get("theme")
    if "enabled" not in data:
        return jsonify({"error": "enabled is required"}), 400
    if not theme_id or not _engine().set_auto_theme_enabled(theme_id, bool(data["enabled"])):
        return jsonify({"error": "unknown auto-themeable theme"}), 400
    return jsonify(_engine().get_state()["settings"])


@api_bp.route("/settings/theme/custom", methods=["POST"])
@admin_required
def update_theme_custom():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "at least one color/bar_radius field is required"}), 400
    if not _engine().set_custom_theme_colors(data):
        return jsonify({"error": "invalid custom theme colors"}), 400
    return jsonify(_engine().get_state()["settings"])


@api_bp.route("/sleep-timer", methods=["POST"])
@admin_required
def start_sleep_timer():
    data = request.get_json(silent=True) or {}
    try:
        minutes = float(data.get("minutes"))
    except (TypeError, ValueError):
        return jsonify({"error": "minutes is required"}), 400
    if minutes <= 0:
        return jsonify({"error": "minutes must be positive"}), 400
    _engine().start_sleep_timer(minutes)
    return jsonify({"ok": True})


@api_bp.route("/sleep-timer/shutdown", methods=["POST"])
@admin_required
def set_sleep_timer_shutdown():
    data = request.get_json(silent=True) or {}
    enabled = data.get("enabled")
    if not isinstance(enabled, bool):
        return jsonify({"error": "expected boolean 'enabled'"}), 400
    _engine().set_sleep_timer_shutdown(enabled)
    return jsonify({"ok": True})


@api_bp.route("/sleep-timer", methods=["DELETE"])
@admin_required
def cancel_sleep_timer():
    _engine().cancel_sleep_timer()
    return jsonify({"ok": True})


# -- wifi ---------------------------------------------------------------


@api_bp.route("/network/status")
@admin_required
def network_status():
    return jsonify(network.get_status())


@api_bp.route("/network/scan")
@admin_required
def network_scan():
    return jsonify(network.scan_networks())


@api_bp.route("/network/connect", methods=["POST"])
@admin_required
def network_connect():
    data = request.get_json(silent=True) or {}
    ssid = (data.get("ssid") or "").strip()
    password = data.get("password") or ""
    if not ssid:
        return jsonify({"error": "ssid is required"}), 400
    ok, message = network.connect(ssid, password)
    return jsonify({"ok": ok, "message": message}), (200 if ok else 400)


@api_bp.route("/network/known")
@admin_required
def network_known():
    return jsonify(network.list_known_networks())


@api_bp.route("/network/known/<name>/connect", methods=["POST"])
@admin_required
def network_known_connect(name):
    ok, message = network.connect_known(name)
    return jsonify({"ok": ok, "message": message}), (200 if ok else 400)


@api_bp.route("/network/known/<name>", methods=["DELETE"])
@admin_required
def network_known_delete(name):
    network.forget_network(name)
    return jsonify({"ok": True})


@api_bp.route("/network/wifi-power", methods=["POST"])
@admin_required
def network_wifi_power():
    data = request.get_json(silent=True) or {}
    network.set_wifi_enabled(bool(data.get("enabled")))
    return jsonify({"ok": True})


# -- system info -----------------------------------------------------------


@api_bp.route("/system/info")
@admin_required
def system_info_route():
    from ..update import get_version_info

    config = _config()
    version_info = get_version_info()
    return jsonify(
        {
            "hardware_model": system_info.get_hardware_model(),
            "os": system_info.get_os_pretty_name(),
            "uptime_seconds": system_info.get_uptime_seconds(),
            "cpu_temp_celsius": system_info.get_cpu_temperature_celsius(),
            "memory": system_info.get_memory_info(),
            "disk": system_info.get_disk_usage(config.media_dir),
            "library": repository.get_library_stats(),
            "app": {
                "version": version_info["version"],
                "version_date": version_info["date"],
                "simulate": config.simulate,
            },
        }
    )


# -- Höraktivität (daily-breakdown chart + trend behind the Info page) ------

# Only these three - a period selector isn't a free-text field, and every
# value the Info page's buttons can send is one of them (see admin_info.js).
_STATS_PERIOD_DAYS = (7, 14, 30)


@api_bp.route("/stats/period")
@admin_required
def stats_period():
    days = request.args.get("days", 7, type=int)
    if days not in _STATS_PERIOD_DAYS:
        days = 7
    review = repository.get_weekly_review(days)
    review["trend"] = repository.get_listening_trend(days)
    review["daily"] = repository.get_daily_listening_breakdown(days)
    return jsonify(review)


# -- Memory-game image pool ---------------------------------------------------


def _game_image_to_dict(image: repository.GameImage) -> dict:
    return {"id": image.id, "url": f"/media/game/{image.filename}"}


@api_bp.route("/game/images")
def list_game_images():
    # No @admin_required - the kiosk page (not logged in) needs this to
    # actually render the game once game mode is on, same reasoning as
    # /api/state and /media/... being public.
    return jsonify([_game_image_to_dict(img) for img in repository.list_game_images()])


@api_bp.route("/game/images", methods=["POST"])
@admin_required
def upload_game_images():
    files = [f for f in request.files.getlist("images") if f and f.filename]
    if not files:
        return jsonify({"error": "at least one image is required"}), 400
    for f in files:
        if not is_allowed_image(f.filename):
            return jsonify({"error": f"unsupported image: {f.filename}"}), 400

    game_dir = _config().media_dir / "game"
    game_dir.mkdir(parents=True, exist_ok=True)
    for f in files:
        # Flat shared folder (unlike per-story cover images) - a random
        # filename sidesteps collisions between two different uploads that
        # happen to share a name, without needing the DB row's id up front.
        filename = f"{uuid.uuid4().hex}{Path(secure_filename(f.filename)).suffix.lower()}"
        f.save(game_dir / filename)
        repository.add_game_image(filename)

    return jsonify([_game_image_to_dict(img) for img in repository.list_game_images()]), 201


@api_bp.route("/game/images/<int:image_id>", methods=["DELETE"])
@admin_required
def delete_game_image(image_id):
    filename = repository.delete_game_image(image_id)
    if filename is None:
        return jsonify({"error": "not found"}), 404
    (_config().media_dir / "game" / filename).unlink(missing_ok=True)
    return jsonify({"ok": True})


# -- Sound-Memory clip pool ----------------------------------------------------


def _sound_clip_to_dict(clip: repository.SoundClip) -> dict:
    return {"id": clip.id, "url": f"/media/sounds/{clip.filename}"}


@api_bp.route("/sound/clips")
def list_sound_clips():
    # Public, same reasoning as /api/game/images above - the kiosk page
    # needs this without being logged in.
    return jsonify([_sound_clip_to_dict(clip) for clip in repository.list_sound_clips()])


@api_bp.route("/sound/clips", methods=["POST"])
@admin_required
def upload_sound_clips():
    files = [f for f in request.files.getlist("sounds") if f and f.filename]
    if not files:
        return jsonify({"error": "at least one sound file is required"}), 400
    for f in files:
        if not is_allowed_browser_audio(f.filename):
            return jsonify({"error": f"unsupported audio file: {f.filename}"}), 400

    sounds_dir = _config().media_dir / "sounds"
    sounds_dir.mkdir(parents=True, exist_ok=True)
    for f in files:
        filename = f"{uuid.uuid4().hex}{Path(secure_filename(f.filename)).suffix.lower()}"
        f.save(sounds_dir / filename)
        repository.add_sound_clip(filename)

    return jsonify([_sound_clip_to_dict(clip) for clip in repository.list_sound_clips()]), 201


@api_bp.route("/sound/clips/<int:clip_id>", methods=["DELETE"])
@admin_required
def delete_sound_clip(clip_id):
    filename = repository.delete_sound_clip(clip_id)
    if filename is None:
        return jsonify({"error": "not found"}), 404
    (_config().media_dir / "sounds" / filename).unlink(missing_ok=True)
    return jsonify({"ok": True})


# -- Tier-Sound-Quiz item pool --------------------------------------------------


def _quiz_item_to_dict(item: repository.QuizItem) -> dict:
    return {
        "id": item.id,
        "image_url": f"/media/quiz/{item.image_filename}",
        "sound_url": f"/media/quiz/{item.sound_filename}",
        "label": item.label,
    }


@api_bp.route("/quiz/items")
def list_quiz_items():
    # Public, same reasoning as /api/game/images above.
    return jsonify([_quiz_item_to_dict(item) for item in repository.list_quiz_items()])


@api_bp.route("/quiz/items", methods=["POST"])
@admin_required
def upload_quiz_item():
    image = request.files.get("image")
    sound = request.files.get("sound")
    label = (request.form.get("label") or "").strip() or None
    if not image or not image.filename or not sound or not sound.filename:
        return jsonify({"error": "image and sound are both required"}), 400
    if not is_allowed_image(image.filename):
        return jsonify({"error": f"unsupported image: {image.filename}"}), 400
    if not is_allowed_browser_audio(sound.filename):
        return jsonify({"error": f"unsupported audio file: {sound.filename}"}), 400

    # Flat shared folder for both images and sounds - the uuid filenames
    # can't collide with each other, and the file extension is enough for
    # send_from_directory to pick the right content type on the way out.
    quiz_dir = _config().media_dir / "quiz"
    quiz_dir.mkdir(parents=True, exist_ok=True)
    image_filename = f"{uuid.uuid4().hex}{Path(secure_filename(image.filename)).suffix.lower()}"
    sound_filename = f"{uuid.uuid4().hex}{Path(secure_filename(sound.filename)).suffix.lower()}"
    image.save(quiz_dir / image_filename)
    sound.save(quiz_dir / sound_filename)
    repository.add_quiz_item(image_filename, sound_filename, label)

    return jsonify([_quiz_item_to_dict(item) for item in repository.list_quiz_items()]), 201


@api_bp.route("/quiz/items/<int:item_id>", methods=["DELETE"])
@admin_required
def delete_quiz_item(item_id):
    filenames = repository.delete_quiz_item(item_id)
    if filenames is None:
        return jsonify({"error": "not found"}), 404
    image_filename, sound_filename = filenames
    quiz_dir = _config().media_dir / "quiz"
    (quiz_dir / image_filename).unlink(missing_ok=True)
    (quiz_dir / sound_filename).unlink(missing_ok=True)
    return jsonify({"ok": True})


# -- AirPlay (shairport-sync, optional OS-level add-on) -----------------------
# shairport-sync isn't started/managed by this Python process at all (see
# docs/hardware.md) - it's a separate systemd service. These two routes exist
# purely so its own session hook scripts (run_this_before_play_begins/
# run_this_after_play_ends in shairport-sync.conf) can tell OwlBox "AirPlay
# audio just started/stopped flowing", so a story already playing gets ducked
# for the duration instead of the two audio sources talking over each other.
# No @admin_required - a headless system hook script has no way to complete
# a login flow - restricted to loopback callers instead (see
# _is_loopback_request above), which is exactly what shairport-sync's hook
# will always be: a `curl` from the same Pi.


@api_bp.route("/airplay/session-start", methods=["POST"])
def airplay_session_start():
    if not _is_loopback_request():
        return jsonify({"error": "forbidden"}), 403
    _engine().airplay_session_started()
    return jsonify({"ok": True})


@api_bp.route("/airplay/session-end", methods=["POST"])
def airplay_session_end():
    if not _is_loopback_request():
        return jsonify({"error": "forbidden"}), 403
    _engine().airplay_session_ended()
    return jsonify({"ok": True})


# -- Mehrraum-Wiedergabe (Snapcast, optional OS-level add-on) ---------------
# See owlbox/multiroom.py's module docstring for the full architecture.


def _live_peer_dict(name: str, host: str, *, peer_id, discovered: bool) -> dict:
    # One /api/state round trip per peer, serving both the "online" dot and
    # (for the auto-follow check itself, over in Engine._check_multiroom)
    # "does this one currently claim to be Hauptbox" - see
    # multiroom.query_peer's own comment. Only ever called from GET
    # /api/peers below (an explicit page-load fetch), never from the
    # once-a-second /api/state poll - see get_state()'s comment on why a
    # network call has no business in there.
    status = multiroom.query_peer(host)
    return {
        "id": peer_id,
        "name": name,
        "host": host,
        "discovered": discovered,
        "reachable": status is not None,
        "master_enabled": bool(status["master_enabled"]) if status else False,
    }


@api_bp.route("/peers", methods=["GET"])
@admin_required
def list_peers():
    # Live mDNS-discovered boxes (the common case once the `multiroom`
    # install stage is set up - no manual entry needed at all, see
    # docs/hardware.md) plus the manual fallback list, deduplicated by host
    # with discovery winning - it reflects who's actually online right now,
    # a stale manual entry for the same box shouldn't shadow that.
    discovered = multiroom.discover_peers()
    discovered_hosts = {d["host"] for d in discovered}
    manual = [p for p in repository.list_peers() if p.host not in discovered_hosts]
    result = [_live_peer_dict(d["name"], d["host"], peer_id=None, discovered=True) for d in discovered]
    result += [_live_peer_dict(p.name, p.host, peer_id=p.id, discovered=False) for p in manual]
    result.sort(key=lambda p: p["name"].lower())
    return jsonify(result)


@api_bp.route("/peers", methods=["POST"])
@admin_required
def create_peer():
    # The manual fallback path only - for when mDNS discovery doesn't reach
    # a box (e.g. an isolated guest WLAN). A box already found automatically
    # doesn't need this at all.
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    host = str(data.get("host", "")).strip()
    if not name or not host:
        return jsonify({"error": "Name und Host/IP werden benötigt"}), 400
    peer = repository.create_peer(name, host)
    return jsonify(_live_peer_dict(peer.name, peer.host, peer_id=peer.id, discovered=False))


@api_bp.route("/peers/<int:peer_id>", methods=["DELETE"])
@admin_required
def delete_peer(peer_id):
    if not repository.delete_peer(peer_id):
        return jsonify({"error": "not found"}), 404
    return jsonify({"ok": True})


@api_bp.route("/multiroom", methods=["POST"])
@admin_required
def set_multiroom():
    data = request.get_json(silent=True) or {}
    feature_enabled = bool(data.get("feature_enabled"))
    master_enabled = bool(data.get("master_enabled"))
    ok, message = _engine().set_multiroom_config(feature_enabled, master_enabled)
    if not ok:
        return jsonify({"ok": False, "error": message}), 400
    return jsonify({"ok": True, "multiroom": _engine().get_state()["multiroom"]})
