"""Lecture Studio design tokens translated from the supplied CSS reference."""

import flet as ft

# Theme tokens translated from the supplied CSS palette; the native light/dark
# schemes keep the same brand hierarchy without embedding CSS in the UI.
SEED = "#005A82"
ACCENT = "#37BEFF"


class Space:
    XS = 4
    S = 8
    M = 12
    L = 16
    XL = 24
    XXL = 32


class Radius:
    S = 6
    M = 9
    L = 14
    PILL = 999


class Text:
    DISPLAY = ft.TextThemeStyle.DISPLAY_SMALL
    HEADLINE = ft.TextThemeStyle.HEADLINE_SMALL
    TITLE = ft.TextThemeStyle.TITLE_MEDIUM
    BODY = ft.TextThemeStyle.BODY_MEDIUM
    LABEL = ft.TextThemeStyle.LABEL_MEDIUM
    MONO = ft.TextStyle(size=12, font_family="monospace")
    APPBAR = ft.TextStyle(size=14, weight=ft.FontWeight.W_700)
    SMALL = 12
    EYEBROW = ft.TextStyle(size=10, weight=ft.FontWeight.W_700, letter_spacing=1.2)
    MICRO = ft.TextStyle(size=9, weight=ft.FontWeight.W_700)
    NAV_LABEL = ft.TextStyle(size=10, weight=ft.FontWeight.W_600)
    NAV_LABEL_COMPACT = ft.TextStyle(size=9, weight=ft.FontWeight.W_600)
    PAGE_TITLE = ft.TextStyle(size=28, weight=ft.FontWeight.W_800)
    SECTION_TITLE = ft.TextStyle(size=15, weight=ft.FontWeight.W_700)
    CAPTION = ft.TextStyle(size=12)
    SMALL_BOLD = ft.TextStyle(size=11, weight=ft.FontWeight.W_700)


class IconSize:
    XS = 16
    S = 20
    M = 30
    L = 36
    XL = 56


class Surface:
    """Theme-aware surface roles used for the canvas, panels, and separators."""

    CANVAS = ft.Colors.SURFACE_CONTAINER_LOW
    PANEL = ft.Colors.SURFACE
    SUBTLE = ft.Colors.SURFACE_CONTAINER_LOWEST
    SUNKEN = ft.Colors.SURFACE_CONTAINER
    TEXT = ft.Colors.ON_SURFACE
    MUTED = ft.Colors.ON_SURFACE_VARIANT
    BORDER = ft.Colors.OUTLINE_VARIANT


class Rail:
    BACKGROUND = "#00425E"
    ACTIVE = "#245A72"
    TEXT = "#AFC5D1"
    TEXT_ACTIVE = ft.Colors.WHITE
    DIVIDER = "#275267"
    WIDTH = 86
    MOBILE_WIDTH = 64
    ICON_SIZE = 28
    BRAND_ICON_SIZE = 36


class Media:
    VIDEO_BACKGROUND = "#06131B"


class Library:
    SIDEBAR_WIDTH = 278
    LIST_HEIGHT = 174
    COLLAPSED_WIDTH = 64


class Settings:
    THEME_SELECTOR_WIDTH = 160


class Player:
    CHAT_COLLAPSED_WIDTH = 64
    CHAT_WIDTH = 348
    VOLUME_WIDTH = 118
    COMPACT_VOLUME_WIDTH = 58
    VOLUME_LABEL_WIDTH = 42
    MOBILE_SCREEN_HEIGHT = 220
    DESKTOP_SCREEN_HEIGHT = 340
    MOBILE_CHAT_HEIGHT = 280
    CONTROLS_HIDE_DELAY = 1.4
    CONTROLS_FADE_MS = 450
    CONTROLS_INSET = 12
    CONTROLS_HEIGHT = 48
    CONTROL_ICON_SIZE = 22
    PLAY_BUTTON_SIZE = 44


MAX_CONTENT_WIDTH = 1800
COMPACT_BREAKPOINT = 1180


def _color_scheme(dark: bool) -> ft.ColorScheme:
    if dark:
        return ft.ColorScheme(
            primary="#37A9DB",
            on_primary="#06212E",
            primary_container="#12303F",
            on_primary_container="#D8F1FC",
            secondary="#C9B978",
            on_secondary="#20200F",
            secondary_container="#3B3520",
            on_secondary_container="#E8DCAA",
            tertiary="#37BEFF",
            on_tertiary="#06212E",
            error="#FF7A80",
            on_error="#390006",
            surface="#111F27",
            on_surface="#E6EEF2",
            on_surface_variant="#A6B7C0",
            outline="#334954",
            outline_variant="#22343E",
            surface_container="#16272F",
            surface_container_high="#1C3039",
            surface_container_highest="#243942",
            surface_container_low="#0B151B",
            surface_container_lowest="#0E1B22",
            surface_dim="#081219",
            surface_bright="#293C45",
        )
    return ft.ColorScheme(
        primary=SEED,
        on_primary="#FFFFFF",
        primary_container="#E7F1F7",
        on_primary_container="#00354C",
        secondary="#B2A260",
        on_secondary="#FFFFFF",
        secondary_container="#F0E8C9",
        on_secondary_container="#463B12",
        tertiary="#0088CC",
        on_tertiary="#FFFFFF",
        error="#C43D45",
        on_error="#FFFFFF",
        surface="#FFFFFF",
        on_surface="#22323B",
        on_surface_variant="#4F5F68",
        outline="#C5D0D7",
        outline_variant="#DFE5E9",
        surface_container="#F7F9FB",
        surface_container_high="#EDF1F4",
        surface_container_highest="#E6EDF1",
        surface_container_low="#F2F5F7",
        surface_container_lowest="#FFFFFF",
        surface_dim="#D9E1E6",
        surface_bright="#FFFFFF",
    )


def build_theme() -> ft.Theme:
    return ft.Theme(color_scheme=_color_scheme(False))


def build_dark_theme() -> ft.Theme:
    return ft.Theme(color_scheme=_color_scheme(True))
