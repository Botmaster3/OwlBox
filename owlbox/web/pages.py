from __future__ import annotations

from flask import Blueprint, Response, current_app, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .. import network, qr, repository, themes
from ..engine import FUNCTION_ACTIONS
from .auth import admin_required

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def player_page():
    return render_template("player.html")


@pages_bp.route("/login-qr.svg")
def login_qr():
    config = current_app.config["OWLBOX_CONFIG"]
    url = f"http://{network.get_lan_ip()}:{config.web.port}/login"
    response = Response(qr.generate_svg(url), mimetype="image/svg+xml")
    # Always reflect the current IP - the kiosk page never reloads on its own,
    # so a cached image would keep showing a stale address after a network change.
    response.headers["Cache-Control"] = "no-store"
    return response


@pages_bp.route("/admin")
@admin_required
def admin_dashboard_page():
    return render_template("admin_dashboard.html", active="dashboard")


@pages_bp.route("/admin/library")
@admin_required
def admin_library_page():
    config = current_app.config["OWLBOX_CONFIG"]
    return render_template("admin_library.html", simulate=config.simulate, active="library")


# Papiermaß eines Covers für die 3D-gedruckte Mini-CD-Hülle (3D-Druck
# Projekt 11, auftraege/2026-12-11_mini_cd_huelle: Papier 48 x 48 mm, davon
# 44 x 44 mm sichtbar). Das Papier wird seitlich in die Hülle geschoben. Auf
# der Druckbogen-Seite lässt sich das Maß ändern; das hier ist der Startwert.
COVER_SHEET_DEFAULT_MM = {"width": 48.0, "height": 48.0}


@pages_bp.route("/admin/druckbogen")
@admin_required
def admin_cover_sheet_page():
    stories = [
        {
            "id": story.id,
            "title": story.title,
            "has_chip": bool(story.uid),
            "cover_url": f"/media/{story.id}/{story.cover_path}" if story.cover_path else None,
        }
        for story in sorted(repository.list_stories(), key=lambda s: s.title.casefold())
    ]
    return render_template(
        "admin_druckbogen.html",
        active="library",
        stories=stories,
        default_mm=COVER_SHEET_DEFAULT_MM,
    )


@pages_bp.route("/admin/add")
@admin_required
def admin_add_page():
    return render_template("admin_add.html", active="add")


@pages_bp.route("/admin/tags")
@admin_required
def admin_tags_page():
    return render_template(
        "admin_tags.html",
        active="tags",
        parent_tags=repository.list_parent_tags(),
        function_actions=FUNCTION_ACTIONS,
        function_action_labels=dict(FUNCTION_ACTIONS),
    )


@pages_bp.route("/admin/games")
@admin_required
def admin_games_page():
    return render_template("admin_games.html", active="games")


@pages_bp.route("/admin/info")
@admin_required
def admin_info_page():
    return render_template("admin_info.html", active="info")


@pages_bp.route("/admin/settings", methods=["GET", "POST"])
@admin_required
def admin_settings_page():
    error = None
    success = None
    user = repository.get_admin_user()

    if request.method == "POST":
        current_password = request.form.get("current_password", "")
        new_username = request.form.get("username", "").strip()
        new_password = request.form.get("new_password", "")
        new_password_confirm = request.form.get("new_password_confirm", "")

        if user is None or not check_password_hash(user.password_hash, current_password):
            error = "Aktuelles Passwort ist falsch."
        elif not new_username:
            error = "Benutzername darf nicht leer sein."
        elif new_password and new_password != new_password_confirm:
            error = "Neue Passwörter stimmen nicht überein."
        else:
            password_hash = generate_password_hash(new_password) if new_password else user.password_hash
            repository.update_admin_user(new_username, password_hash)
            user = repository.get_admin_user()
            success = "Gespeichert."

    theme_settings = current_app.config["ENGINE"].get_state()["settings"]
    custom_theme_colors = theme_settings["custom_theme_colors"]

    # The "custom" catalog entry's swatch/bar_radius are just a placeholder
    # in themes.THEMES (there's no static CSS block to read real colors
    # from) - overwritten here with whatever's actually saved so the picker
    # preview and the editor's own inputs never show two different designs.
    theme_catalog = dict(themes.THEMES)
    theme_catalog[themes.CUSTOM_THEME_ID] = {
        **themes.THEMES[themes.CUSTOM_THEME_ID],
        "swatch": {key: custom_theme_colors[key] for key in ("bg", "panel", "accent", "text")},
        "bar_radius": custom_theme_colors["bar_radius"],
    }

    theme_groups = [
        (themes.CATEGORY_LABELS[category], [(id_, t) for id_, t in theme_catalog.items() if t["category"] == category])
        for category in ("standard", "sonderedition", "custom")
    ]

    return render_template(
        "admin_settings.html",
        active="settings",
        username=user.username if user else "",
        error=error,
        success=success,
        theme_groups=theme_groups,
        theme_catalog=theme_catalog,
        manual_theme=theme_settings["manual_theme"],
        auto_theme_enabled=theme_settings["auto_theme_enabled"],
        seasonal_theme_active=theme_settings["seasonal_theme_active"],
        auto_themeable_ids=themes.auto_themeable_ids(),
        custom_theme_colors=custom_theme_colors,
        custom_theme_vars=themes.CUSTOM_THEME_VARS,
        bar_radius_presets=themes.BAR_RADIUS_PRESETS,
    )


@pages_bp.route("/setup", methods=["GET", "POST"])
def setup():
    if repository.get_admin_user() is not None:
        return redirect(url_for("pages.login"))

    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        password_confirm = request.form.get("password_confirm", "")
        if not username or not password:
            error = "Benutzername und Passwort dürfen nicht leer sein."
        elif password != password_confirm:
            error = "Passwörter stimmen nicht überein."
        else:
            repository.create_admin_user(username, generate_password_hash(password))
            session["authed"] = True
            return redirect(url_for("pages.admin_dashboard_page"))
    return render_template("setup.html", error=error)


@pages_bp.route("/login", methods=["GET", "POST"])
def login():
    if repository.get_admin_user() is None:
        return redirect(url_for("pages.setup"))

    error = None
    if request.method == "POST":
        user = repository.get_admin_user()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if user is not None and username == user.username and check_password_hash(user.password_hash, password):
            session["authed"] = True
            return redirect(request.args.get("next") or url_for("pages.admin_dashboard_page"))
        error = "Benutzername oder Passwort falsch."
    return render_template("login.html", error=error)


@pages_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("authed", None)
    return redirect(url_for("pages.login"))
