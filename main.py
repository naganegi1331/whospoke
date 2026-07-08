"""WhoSpoke 起動エントリポイント."""

import sys


def main() -> int:
    from PySide6.QtWidgets import QApplication

    from whospoke.gui import MainWindow

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
