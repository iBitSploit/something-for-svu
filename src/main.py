import logging

import theme
from app import App

import flet as ft

LOG_LEVEL = logging.INFO  # switch to logging.DEBUG while diagnosing
logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("app").setLevel(LOG_LEVEL)


def main(page: ft.Page):
    page.title = "Lecture Studio"
    page.theme = theme.build_theme()
    page.dark_theme = theme.build_dark_theme()

    def sync_native_titlebar(event=None):
        if page.platform not in (ft.PagePlatform.LINUX, ft.PagePlatform.WINDOWS):
            return
        brightness = page.platform_brightness
        if brightness is not None:
            page.window.brightness = brightness

    page.on_platform_brightness_change = sync_native_titlebar
    sync_native_titlebar()
    page.render_views(App)


ft.run(main)
