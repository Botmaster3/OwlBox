"""API-level tests - most behavior is covered end-to-end via the engine tests
plus this session's manual curl/browser verification passes, but a couple of
things (like the AirPlay endpoints' loopback restriction) only actually live
in Flask's request handling and are worth pinning down with a real WSGI
request instead of just trusting the code by inspection."""
import io

from owlbox import repository
from owlbox.engine import Engine
from owlbox.web import create_app


def _make_client(config):
    engine = Engine(config)
    app = create_app(engine, config)
    app.config["TESTING"] = True
    return app.test_client(), engine


def test_airplay_session_endpoints_reject_non_loopback_callers(config):
    # shairport-sync's hook scripts always call these from the same Pi (see
    # docs/hardware.md) - environ_base lets the test drive Flask's actual
    # request.remote_addr check directly, rather than trusting
    # _is_loopback_request()'s logic by inspection alone.
    client, engine = _make_client(config)

    resp = client.post("/api/airplay/session-start", environ_base={"REMOTE_ADDR": "203.0.113.5"})
    assert resp.status_code == 403
    assert engine.get_state()["airplay"]["active"] is False

    resp = client.post("/api/airplay/session-start", environ_base={"REMOTE_ADDR": "127.0.0.1"})
    assert resp.status_code == 200
    assert engine.get_state()["airplay"]["active"] is True

    # Rejected end-session call must not affect state either.
    resp = client.post("/api/airplay/session-end", environ_base={"REMOTE_ADDR": "203.0.113.5"})
    assert resp.status_code == 403
    assert engine.get_state()["airplay"]["active"] is True

    resp = client.post("/api/airplay/session-end", environ_base={"REMOTE_ADDR": "127.0.0.1"})
    assert resp.status_code == 200
    assert engine.get_state()["airplay"]["active"] is False


def test_airplay_session_endpoints_accept_ipv6_loopback(config):
    client, engine = _make_client(config)
    resp = client.post("/api/airplay/session-start", environ_base={"REMOTE_ADDR": "::1"})
    assert resp.status_code == 200
    assert engine.get_state()["airplay"]["active"] is True


def _login(client):
    with client.session_transaction() as sess:
        sess["authed"] = True


def test_peers_endpoints_require_admin_login(config):
    client, engine = _make_client(config)
    assert client.get("/api/peers").status_code == 401
    assert client.post("/api/peers", json={"name": "x", "host": "y"}).status_code == 401
    assert client.delete("/api/peers/1").status_code == 401


def test_peers_crud_over_http(config):
    # GET /api/peers also always runs a live mDNS discovery pass
    # (multiroom.discover_peers) - unmocked here on purpose, to also cover
    # its real fallback behavior: no avahi-browse in this test environment,
    # which must degrade to "found nothing" (see discover_peers' own
    # OSError handling) rather than erroring the whole listing out.
    client, engine = _make_client(config)
    _login(client)

    assert client.get("/api/peers").get_json() == []

    resp = client.post("/api/peers", json={"name": "Kinderzimmer", "host": "owlbox-kinderzimmer.local"})
    assert resp.status_code == 200
    peer_id = resp.get_json()["id"]

    # Unreachable in this test environment (no such host actually answers) -
    # checks that the reachability check degrades to False rather than
    # erroring the whole listing out.
    listed = client.get("/api/peers").get_json()
    assert len(listed) == 1
    assert listed[0]["name"] == "Kinderzimmer"
    assert listed[0]["reachable"] is False
    assert listed[0]["master_enabled"] is False
    assert listed[0]["discovered"] is False

    resp = client.post("/api/peers", json={"name": "", "host": ""})
    assert resp.status_code == 400

    assert client.delete(f"/api/peers/{peer_id}").status_code == 200
    assert client.delete(f"/api/peers/{peer_id}").status_code == 404
    assert client.get("/api/peers").get_json() == []


def test_peers_endpoint_merges_discovered_boxes(config, monkeypatch):
    from owlbox import multiroom

    monkeypatch.setattr(
        multiroom, "discover_peers", lambda **k: [{"name": "owlbox-kueche", "host": "192.168.1.43"}]
    )
    client, engine = _make_client(config)
    _login(client)

    listed = client.get("/api/peers").get_json()
    assert len(listed) == 1
    assert listed[0]["name"] == "owlbox-kueche"
    assert listed[0]["discovered"] is True
    assert listed[0]["id"] is None  # nothing to delete - it's not a DB row


def test_multiroom_endpoint_requires_admin_login(config):
    client, engine = _make_client(config)
    assert client.post("/api/multiroom", json={"feature_enabled": True, "master_enabled": True}).status_code == 401


def test_multiroom_endpoint_success_reflects_in_state(config, monkeypatch):
    from owlbox import multiroom

    monkeypatch.setattr(multiroom, "set_role", lambda role, host: (True, "ok"))
    client, engine = _make_client(config)
    _login(client)

    resp = client.post("/api/multiroom", json={"feature_enabled": True, "master_enabled": True})
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["ok"] is True
    assert body["multiroom"]["feature_enabled"] is True
    assert body["multiroom"]["master_enabled"] is True
    assert body["multiroom"]["effective_role"] == "master"
    assert engine.get_state()["multiroom"]["master_enabled"] is True


def test_multiroom_endpoint_surfaces_os_level_failure(config, monkeypatch):
    from owlbox import multiroom

    monkeypatch.setattr(multiroom, "set_role", lambda role, host: (False, "systemctl fehlgeschlagen"))
    client, engine = _make_client(config)
    _login(client)

    resp = client.post("/api/multiroom", json={"feature_enabled": True, "master_enabled": True})
    assert resp.status_code == 400
    assert "systemctl fehlgeschlagen" in resp.get_json()["error"]


def test_multiroom_endpoint_feature_disabled_forces_master_off(config, monkeypatch):
    from owlbox import multiroom

    monkeypatch.setattr(multiroom, "set_role", lambda role, host: (True, "ok"))
    client, engine = _make_client(config)
    _login(client)

    resp = client.post("/api/multiroom", json={"feature_enabled": False, "master_enabled": True})
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["multiroom"]["feature_enabled"] is False
    assert body["multiroom"]["master_enabled"] is False
    assert body["multiroom"]["effective_role"] == "off"


def _png_bytes():
    # Smallest possible valid PNG (1x1, transparent) - is_allowed_image()
    # only looks at the filename extension, not the actual bytes, but real
    # image content makes this fixture reusable if that ever changes.
    return bytes.fromhex(
        "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4"
        "890000000a49444154789c6360000002000155a2415d0000000049454e44ae42"
        "6082"
    )


def test_story_cover_requires_admin_login(config):
    story = repository.create_story(title="Ohne Cover")
    client, engine = _make_client(config)

    resp = client.post(
        f"/api/stories/{story.id}/cover",
        data={"cover": (io.BytesIO(_png_bytes()), "cover.png")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 401
    assert client.delete(f"/api/stories/{story.id}/cover").status_code == 401


def test_story_cover_set_replace_and_remove(config):
    # Exercises exactly the flow the "Cover ändern"/"Cover entfernen"
    # buttons in admin_library.js drive - upload once (no cover existed
    # yet, the common case right after a Livestream-URL/Ganzer-Ordner
    # import), replace with a different image format (old file on disk
    # must not linger with the wrong extension), then remove entirely.
    story = repository.create_story(title="Der Karpatenhund")
    client, engine = _make_client(config)
    _login(client)

    assert repository.get_story(story.id).cover_path is None

    resp = client.post(
        f"/api/stories/{story.id}/cover",
        data={"cover": (io.BytesIO(_png_bytes()), "cover.png")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 200
    assert resp.get_json()["cover_url"] == f"/media/{story.id}/cover.png"
    story_dir = config.media_dir / str(story.id)
    assert (story_dir / "cover.png").exists()

    # Replace with a different extension - the old cover.png must be gone,
    # not just shadowed by the new cover.jpg sitting alongside it.
    resp = client.post(
        f"/api/stories/{story.id}/cover",
        data={"cover": (io.BytesIO(_png_bytes()), "cover.jpg")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 200
    assert resp.get_json()["cover_url"] == f"/media/{story.id}/cover.jpg"
    assert (story_dir / "cover.jpg").exists()
    assert not (story_dir / "cover.png").exists()

    resp = client.delete(f"/api/stories/{story.id}/cover")
    assert resp.status_code == 200
    assert resp.get_json()["cover_url"] is None
    assert not (story_dir / "cover.jpg").exists()
    assert repository.get_story(story.id).cover_path is None

    # Removing again (no cover left) is a harmless no-op, not an error.
    resp = client.delete(f"/api/stories/{story.id}/cover")
    assert resp.status_code == 200
    assert resp.get_json()["cover_url"] is None


def test_story_cover_rejects_unsupported_file_and_missing_story(config):
    story = repository.create_story(title="Bibi Blocksberg")
    client, engine = _make_client(config)
    _login(client)

    resp = client.post(
        f"/api/stories/{story.id}/cover",
        data={"cover": (io.BytesIO(b"not an image"), "cover.txt")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 400
    assert repository.get_story(story.id).cover_path is None

    resp = client.post(f"/api/stories/{story.id}/cover", data={}, content_type="multipart/form-data")
    assert resp.status_code == 400

    resp = client.post(
        "/api/stories/999999/cover",
        data={"cover": (io.BytesIO(_png_bytes()), "cover.png")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 404
    assert client.delete("/api/stories/999999/cover").status_code == 404


def test_game_mode_toggle_requires_admin_login(config):
    client, engine = _make_client(config)
    assert client.post("/api/game-mode/toggle").status_code == 401
    assert engine.get_state()["game_mode"]["active"] is False


def test_game_mode_toggle_flips_state(config):
    # The web-UI equivalent of scanning a "Spiele-Menü an/aus" function tag
    # (engine.py's toggle_game_mode(), reached here without any RFID chip
    # involved at all) - see admin_dashboard.js's "🎮 Spiele-Menü
    # öffnen/schließen" button.
    client, engine = _make_client(config)
    _login(client)

    assert engine.get_state()["game_mode"]["active"] is False

    resp = client.post("/api/game-mode/toggle")
    assert resp.status_code == 200
    assert resp.get_json() == {"active": True}
    assert engine.get_state()["game_mode"]["active"] is True

    resp = client.post("/api/game-mode/toggle")
    assert resp.status_code == 200
    assert resp.get_json() == {"active": False}
    assert engine.get_state()["game_mode"]["active"] is False


def test_multi_cd_upload_keeps_same_named_tracks_of_each_cd(config):
    # Hörspiel mit zwei CDs: beide haben "01 Kapitel.mp3"/"02 Kapitel.mp3".
    # Früher überschrieb CD 2 die Dateien von CD 1 (nur der Dateiname zählte).
    client, engine = _make_client(config)
    _login(client)
    files = [
        (io.BytesIO(b"cd1-t1"), "Hoerspiel/CD1/01 Kapitel.mp3"),
        (io.BytesIO(b"cd1-t2"), "Hoerspiel/CD1/02 Kapitel.mp3"),
        (io.BytesIO(b"cd2-t1"), "Hoerspiel/CD2/01 Kapitel.mp3"),
        (io.BytesIO(b"cd2-t2"), "Hoerspiel/CD2/02 Kapitel.mp3"),
    ]
    resp = client.post("/api/stories", data={"title": "Hörspiel", "audio_files": files},
                       content_type="multipart/form-data")
    assert resp.status_code == 201
    story_id = resp.get_json()["id"]
    tracks = repository.get_tracks(story_id)
    assert [t.filename for t in tracks] == ["CD1_01_Kapitel.mp3", "CD1_02_Kapitel.mp3",
                                            "CD2_01_Kapitel.mp3", "CD2_02_Kapitel.mp3"]
    assert [t.position for t in tracks] == [0, 1, 2, 3]
    story_dir = config.media_dir / str(story_id)
    assert (story_dir / "CD1_01_Kapitel.mp3").read_bytes() == b"cd1-t1"
    assert (story_dir / "CD2_01_Kapitel.mp3").read_bytes() == b"cd2-t1"
    assert tracks[2].title == "01 Kapitel"


def test_adding_another_cd_later_appends_without_overwriting(config):
    client, engine = _make_client(config)
    _login(client)
    resp = client.post("/api/stories", data={"title": "Hörspiel",
                       "audio_files": [(io.BytesIO(b"a"), "01.mp3")]}, content_type="multipart/form-data")
    story_id = resp.get_json()["id"]
    # zweite CD über "Titel hinzufügen", gleicher Dateiname ohne Ordner
    resp = client.post(f"/api/stories/{story_id}/tracks",
                       data={"audio_files": [(io.BytesIO(b"b"), "01.mp3")]}, content_type="multipart/form-data")
    assert resp.status_code == 200
    tracks = repository.get_tracks(story_id)
    assert [t.filename for t in tracks] == ["01.mp3", "01_2.mp3"]
    story_dir = config.media_dir / str(story_id)
    assert (story_dir / "01.mp3").read_bytes() == b"a"
    assert (story_dir / "01_2.mp3").read_bytes() == b"b"


def test_upload_path_traversal_is_neutralised(config):
    client, engine = _make_client(config)
    _login(client)
    resp = client.post("/api/stories", data={"title": "X",
                       "audio_files": [(io.BytesIO(b"x"), "../../etc/evil.mp3")]}, content_type="multipart/form-data")
    assert resp.status_code == 201
    story_id = resp.get_json()["id"]
    [t] = repository.get_tracks(story_id)
    assert "/" not in t.filename and ".." not in t.filename
    assert (config.media_dir / str(story_id) / t.filename).exists()


def test_non_ascii_filename_keeps_audio_extension(config):
    client, engine = _make_client(config)
    _login(client)
    resp = client.post("/api/stories", data={"title": "J",
                       "audio_files": [(io.BytesIO(b"x"), "日本語.mp3")]}, content_type="multipart/form-data")
    assert resp.status_code == 201
    [t] = repository.get_tracks(resp.get_json()["id"])
    assert t.filename.endswith(".mp3")


def test_wma_upload_is_accepted(config):
    client, engine = _make_client(config)
    _login(client)
    resp = client.post("/api/stories", data={"title": "W",
                       "audio_files": [(io.BytesIO(b"x"), "01 Kapitel.wma")]}, content_type="multipart/form-data")
    assert resp.status_code == 201
    [t] = repository.get_tracks(resp.get_json()["id"])
    assert t.filename == "01_Kapitel.wma"


def test_queue_endpoints_add_move_remove_and_clear(config):
    client, engine = _make_client(config)
    _login(client)
    stories = []
    for i, title in enumerate(["Erste", "A", "B"]):
        story = repository.create_story(title=title)
        story_dir = config.media_dir / str(story.id)
        story_dir.mkdir(parents=True, exist_ok=True)
        (story_dir / "t.mp3").write_bytes(b"x")
        repository.add_track(story.id, 0, "t.mp3", None, None)
        stories.append(story)

    res = client.post("/api/queue", json={"story_id": stories[0].id})
    assert res.status_code == 200 and res.get_json()["result"] == "started"
    assert client.post("/api/queue", json={"story_id": stories[1].id}).get_json()["result"] == "queued"
    assert client.post("/api/queue", json={"story_id": stories[2].id}).get_json()["result"] == "queued"
    assert client.post("/api/queue", json={"story_id": 999999}).status_code == 404
    assert client.post("/api/queue", json={"story_id": "x"}).status_code == 400

    assert client.post("/api/queue/1/move", json={"direction": -1}).status_code == 200
    titles = [e["title"] for e in client.get("/api/state").get_json()["queue"]]
    assert titles == ["B", "A"]
    assert client.post("/api/queue/0/move", json={"direction": 5}).status_code == 400

    assert client.delete("/api/queue/0").status_code == 200
    assert client.delete("/api/queue/7").status_code == 404
    assert [e["title"] for e in engine.get_state()["queue"]] == ["A"]
    assert client.delete("/api/queue").status_code == 200
    assert engine.get_state()["queue"] == []


def test_queue_endpoints_require_admin_login(config):
    client, _ = _make_client(config)
    res = client.post("/api/queue", json={"story_id": 1})
    assert res.status_code in (302, 401)


def test_sleep_timer_shutdown_endpoint(config):
    client, engine = _make_client(config)
    _login(client)
    assert client.post("/api/sleep-timer/shutdown", json={"enabled": False}).status_code == 200
    assert engine.get_state()["sleep_timer"]["shutdown"] is False
    assert client.post("/api/sleep-timer/shutdown", json={"enabled": "ja"}).status_code == 400


def test_cover_sheet_page_requires_admin_login(config):
    client, _ = _make_client(config)
    resp = client.get("/admin/druckbogen")
    assert resp.status_code in (302, 401)


def test_cover_sheet_page_lists_stories_sorted_with_covers(config):
    client, _ = _make_client(config)
    _login(client)
    zebra = repository.create_story("Zebra <Abenteuer>")
    repository.set_cover_path(zebra.id, "cover.jpg")
    repository.assign_uid(zebra.id, "AABBCCDD")
    repository.create_story("ameise")
    resp = client.get("/admin/druckbogen")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    # Titel werden escaped, Reihenfolge ohne Groß-/Kleinschreibung
    assert "Zebra &lt;Abenteuer&gt;" in html
    assert html.index("ameise") < html.index("Zebra &lt;")
    assert f"/media/{zebra.id}/cover.jpg" in html
    assert 'data-chip="true"' in html and 'data-chip="false"' in html
    # Die JSON-Daten für das Skript dürfen das Script-Tag nicht aufbrechen
    data_block = html.split('id="sheet-data" type="application/json">', 1)[1].split("</script>", 1)[0]
    assert "<" not in data_block


def test_library_page_links_to_cover_sheet(config):
    client, _ = _make_client(config)
    _login(client)
    html = client.get("/admin/library").get_data(as_text=True)
    assert "/admin/druckbogen" in html


def test_cover_sheet_page_empty_library(config):
    client, _ = _make_client(config)
    _login(client)
    resp = client.get("/admin/druckbogen")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    data_block = html.split('id="sheet-data" type="application/json">', 1)[1].split("</script>", 1)[0]
    assert data_block.strip() == "[]"


def test_cover_sheet_page_default_size_46mm(config):
    client, _ = _make_client(config)
    _login(client)
    html = client.get("/admin/druckbogen").get_data(as_text=True)
    assert 'id="sheet-width"' in html and 'value="46.0"' in html
    assert 'data-default-width="46.0"' in html and 'data-default-height="46.0"' in html
    assert "46.0 × 46.0 mm" in html
