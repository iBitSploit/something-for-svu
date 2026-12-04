import flet as ft

import theme
from components.hover import use_hover_expand


@ft.component
def RecordingRow(state, recording: dict, expanded: bool = True):
    selected = recording["path"] == state.current_path
    completed = bool(state.completed.get(recording["path"]))

    async def open_recording():
        await state.load_recording(recording["path"])

    icon = ft.Icon(
        ft.Icons.TASK_ALT if completed else ft.Icons.PLAY_CIRCLE_OUTLINE,
        color=ft.Colors.PRIMARY if completed or selected else theme.Surface.MUTED,
    )

    if not expanded:
        return ft.Container(
            height=40,
            alignment=ft.Alignment.CENTER,
            border_radius=theme.Radius.M,
            bgcolor=ft.Colors.PRIMARY_CONTAINER if selected else None,
            tooltip=recording["title"],
            ink=True,
            on_click=open_recording,
            content=icon,
        )

    return ft.Container(
        border_radius=theme.Radius.M,
        bgcolor=ft.Colors.PRIMARY_CONTAINER if selected else None,
        content=ft.ListTile(
            leading=icon,
            title=ft.Text(
                recording["title"], max_lines=1, overflow=ft.TextOverflow.ELLIPSIS
            ),
            subtitle=ft.Text(recording["subtitle"], color=theme.Surface.MUTED),
            on_click=open_recording,
            dense=True,
            content_padding=ft.Padding.symmetric(horizontal=theme.Space.S),
        ),
    )


@ft.component
def LibraryPane(state, compact: bool = False):
    page = ft.context.page
    hovered, on_hover = use_hover_expand()
    expanded = compact or hovered

    async def choose_folder():
        if page.web:
            state.status = "Folder browsing works in the installed desktop or Android app."
            return
        await state.choose_folder()

    library = ft.ListView(
        expand=not compact,
        height=theme.Library.LIST_HEIGHT if compact else None,
        spacing=theme.Space.XS,
        controls=[
            RecordingRow(state, r, expanded, key=r["path"]) for r in state.recordings
        ]
        or [
            ft.Container(
                padding=theme.Space.M,
                visible=expanded,
                content=ft.Text(
                    "Your .lrec recordings will appear here.",
                    color=theme.Surface.MUTED,
                ),
            )
        ],
    )

    folder_button = ft.IconButton(
        ft.Icons.FOLDER_OPEN, tooltip="Open folder", on_click=choose_folder
    )
    header = (
        ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text("Your library", theme_style=theme.Text.TITLE),
                folder_button,
            ],
        )
        if expanded
        else ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[folder_button])
    )

    if compact:
        width = None
    else:
        width = theme.Library.SIDEBAR_WIDTH if expanded else theme.Library.COLLAPSED_WIDTH

    return ft.Container(
        width=width,
        animate=None if compact else ft.Animation(
            theme.Player.CONTROLS_FADE_MS, ft.AnimationCurve.EASE_OUT
        ),
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        on_hover=None if compact else on_hover,
        padding=ft.Padding.symmetric(
            horizontal=theme.Space.M if expanded else theme.Space.XS, vertical=0
        ),
        bgcolor=theme.Surface.PANEL,
        border=ft.Border.all(1, theme.Surface.BORDER),
        content=ft.Column(
            expand=not compact,
            spacing=theme.Space.S,
            controls=[
                header,
                ft.Divider(color=theme.Surface.BORDER, thickness=0),
                library,
            ],
        ),
    )