"""Timestamped messages synchronized with the recording timeline."""

import theme

import flet as ft
from lrec.library import fmt_clock


@ft.component
def ChatMessageRow(state, message, index: int):
    is_current = index == state.current_chat
    sender = message.sender.rsplit("_", 1)[0] if "_" in message.sender else message.sender

    async def jump():
        await state.seek_to_chat(message.ts)

    return ft.Container(
        padding=theme.Space.S,
        border_radius=theme.Radius.M,
        bgcolor=ft.Colors.PRIMARY_CONTAINER if is_current else None,
        ink=True,
        on_click=jump,
        content=ft.Column(
            tight=True,
            spacing=theme.Space.XS,
            controls=[
                ft.Row(
                    spacing=theme.Space.S,
                    controls=[
                        ft.Text(
                            fmt_clock(message.ts),
                            style=theme.Text.MONO,
                            color=ft.Colors.PRIMARY,
                        ),
                        ft.Text(
                            sender,
                            weight=ft.FontWeight.W_600,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                    ],
                ),
                ft.Text(message.text, selectable=False),
            ],
        ),
    )


@ft.component
def ChatPane(state, compact: bool = False):
    messages = [
        ChatMessageRow(state, message, i, key=f"{message.ts}-{i}")
        for i, message in enumerate(state.chats)
    ]
    list_view = ft.ListView(
        expand=not compact,
        height=theme.Player.MOBILE_CHAT_HEIGHT if compact else None,
        spacing=theme.Space.XS,
        padding=theme.Space.S,
        controls=messages
        or [
            ft.Container(
                padding=theme.Space.S,
                content=ft.Text(
                    "Chat messages appear here when available.",
                    color=theme.Surface.MUTED,
                ),
            )
        ],
    )
    return ft.Container(
        width=theme.Player.CHAT_WIDTH if not compact else None,
        padding=ft.Padding.symmetric(horizontal=theme.Space.M, vertical=0),
        bgcolor=theme.Surface.PANEL,
        border=ft.Border.all(1, theme.Surface.BORDER),
        content=ft.Column(
            expand=not compact,
            spacing=theme.Space.S,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[ft.Text("Lecture chat", theme_style=theme.Text.TITLE)],
                ),
                ft.Divider(color=theme.Surface.BORDER, thickness=0),
                list_view,
            ],
        ),
    )
