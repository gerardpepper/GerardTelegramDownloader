import asyncio
import ctypes
import faulthandler
import logging
import sys

import qasync
from PyQt6.QtWidgets import QApplication

from gtd import APP_NAME, APP_TITLE
from gtd.config import data_dir, setup_logging
from gtd.ui.main_window import MainWindow


def _set_app_id() -> None:
    """Identità propria per Windows: avviata da python.exe, la barra delle applicazioni
    mostrerebbe l'icona di Python invece di quella della finestra."""
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(f"Gerard.{APP_NAME}")
    except (AttributeError, OSError):
        pass


def _log_unhandled(exc_type, exc, tb) -> None:
    """Errore Python non gestito in una funzione chiamata da Qt: con l'excepthook predefinito PyQt6 chiude
    di colpo tutta l'app (qFatal, nessuna traccia nel registro). Così invece finisce nel registro e l'app continua."""
    logging.getLogger("gtd").error("Errore non gestito", exc_info=(exc_type, exc, tb))


def main() -> None:
    setup_logging()
    sys.excepthook = _log_unhandled
    # errori gravi a livello nativo (Qt, librerie C): la traccia Python finisce in crash.log
    faulthandler.enable(open(data_dir() / "crash.log", "a", encoding="utf-8"))  # noqa: SIM115 (resta aperto)
    _set_app_id()  # prima di creare qualsiasi finestra
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationDisplayName(APP_TITLE)
    app.setStyle("Fusion")

    loop = qasync.QEventLoop(app)
    asyncio.set_event_loop(loop)

    window = MainWindow()
    window.show()
    with loop:
        loop.run_forever()  # termina quando Qt chiude l'applicazione


if __name__ == "__main__":
    main()
