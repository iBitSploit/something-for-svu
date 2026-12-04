import asyncio

import flet as ft


def use_hover_expand(delay: float = 0.3):
    expanded, set_expanded = ft.use_state(False)
    collapse_task = ft.use_ref(None)

    def on_hover(event):
        if collapse_task.current is not None:
            collapse_task.current.cancel()
            collapse_task.current = None
        if event.data:
            set_expanded(True)
        else:
            async def collapse():
                await asyncio.sleep(delay)
                set_expanded(False)

            collapse_task.current = asyncio.create_task(collapse())

    def setup():
        def cleanup():
            if collapse_task.current is not None:
                collapse_task.current.cancel()

        return cleanup

    ft.use_effect(setup, [])
    return expanded, on_hover