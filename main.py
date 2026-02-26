import logging
import os
import signal
import sys

from app_setup import AppSetup
from keyboard_listener import KeyboardListener
from prompt_loader import PromptLoader
from tray_app import TrayApp
from typer_engine import TyperEngine

APP_NAME = "PromptTyper"


def _runtime_base_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def configure_logging(log_path: str) -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
        ],
    )


def main() -> None:
    base_dir = _runtime_base_dir()
    bundled_prompts_path = os.path.join(base_dir, "prompts.json")

    setup = AppSetup(APP_NAME, bundled_prompts_path)
    setup.ensure_user_data()
    configure_logging(setup.user_log_path)

    logger = logging.getLogger("main")
    logger.info("Starting text automation app")

    try:
        if getattr(sys, "frozen", False):
            setup.ensure_startup_shortcut(sys.executable)
        else:
            setup.ensure_startup_shortcut(
                target_executable=sys.executable.replace("python.exe", "pythonw.exe"),
                argument_script=os.path.abspath(__file__),
            )
    except Exception as exc:
        logger.warning("Startup shortcut setup failed: %s", exc)

    loader = PromptLoader(setup.user_prompts_path)
    typer = TyperEngine(min_delay=0.01, max_delay=0.03)
    listener = KeyboardListener(loader, typer)

    def on_reload() -> None:
        listener.register_all()

    loader.add_reload_callback(on_reload)
    loader.start()
    listener.start()

    tray = TrayApp(
        prompt_loader=loader,
        on_exit=lambda: shutdown(loader, listener, typer),
    )

    signal.signal(signal.SIGINT, lambda *_: tray.stop())
    signal.signal(signal.SIGTERM, lambda *_: tray.stop())

    tray.run()


def shutdown(loader: PromptLoader, listener: KeyboardListener, typer: TyperEngine) -> None:
    logging.getLogger("main").info("Shutting down")
    listener.stop()
    loader.stop()
    typer.stop()


if __name__ == "__main__":
    main()
