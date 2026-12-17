#!/usr/bin/env python3
"""Poprawki wyglądu i języka klienta: patch-ui.py KATALOG_KODU"""
import pathlib, sys
root = pathlib.Path(sys.argv[1])

def sub(path, old, new):
    p = root / path
    s = p.read_text(encoding="utf-8")
    if old not in s:
        sys.exit(f"patch-ui: nie znaleziono fragmentu w {path}: {old[:60]!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

# 1) Język interfejsu: polski zawsze (bez zależności od języka systemu Windows).
sub("src/libsync/theme.h",
    "[[nodiscard]] QString enforcedLocale() const { return QString(); }",
    '[[nodiscard]] QString enforcedLocale() const { return QStringLiteral("pl"); }')

# 2) Nowoczesny wygląd: styl Fusion, kolor akcentu DeskRaven, zaokrąglone przyciski i pola.
QSS = r'''
QPushButton { background: #ffffff; border: 1px solid #cfd8e6; border-radius: 8px; padding: 6px 16px; min-height: 20px; }
QPushButton:hover { background: #eef5fd; border-color: #257de0; }
QPushButton:pressed { background: #dfeafb; }
QPushButton:default { background: #257de0; color: #ffffff; border-color: #257de0; }
QPushButton:disabled { color: #9aa5b5; background: #f4f6f9; border-color: #e3e8f0; }
QGroupBox { border: 1px solid #dde4ef; border-radius: 10px; margin-top: 14px; padding: 12px 8px 8px 8px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; color: #1f2937; }
QLineEdit { border: 1px solid #cfd8e6; border-radius: 6px; padding: 4px 8px; selection-background-color: #257de0; selection-color: #ffffff; }
QLineEdit:focus { border-color: #257de0; }
QProgressBar { border: none; border-radius: 5px; background: #e6edf7; text-align: center; max-height: 10px; }
QProgressBar::chunk { background: #257de0; border-radius: 5px; }
QTabBar::tab { padding: 7px 16px; border: none; border-bottom: 2px solid transparent; background: transparent; }
QTabBar::tab:selected { color: #257de0; border-bottom: 2px solid #257de0; }
QTabBar::tab:hover:!selected { color: #1b5fb0; }
QTabWidget::pane { border: none; border-top: 1px solid #dde4ef; }
QScrollBar:vertical { width: 10px; background: transparent; margin: 0; }
QScrollBar::handle:vertical { background: #c3cddc; border-radius: 5px; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: #9fb0c8; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { height: 10px; background: transparent; margin: 0; }
QScrollBar::handle:horizontal { background: #c3cddc; border-radius: 5px; min-width: 28px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QToolTip { border: 1px solid #cfd8e6; background: #ffffff; color: #1f2937; padding: 4px; }
QMenu { background: #ffffff; border: 1px solid #dde4ef; border-radius: 8px; padding: 4px; }
QMenu::item { padding: 6px 24px 6px 12px; border-radius: 6px; }
QMenu::item:selected { background: #e6f0fd; color: #111827; }
QMenu::separator { height: 1px; background: #e5eaf2; margin: 4px 8px; }
'''
CODE = '''    setWindowIcon(_theme->applicationIcon());

    // RavenFiles: spójny, nowoczesny wygląd (styl Fusion, akcent DeskRaven #257de0).
    setStyle(QStyleFactory::create(QStringLiteral("Fusion")));
    {
        QPalette pal = palette();
        pal.setColor(QPalette::Highlight, QColor(0x25, 0x7d, 0xe0));
        pal.setColor(QPalette::HighlightedText, Qt::white);
        pal.setColor(QPalette::Link, QColor(0x25, 0x7d, 0xe0));
        setPalette(pal);
        if (pal.color(QPalette::Window).lightness() > 128) { // jasny motyw systemu
            setStyleSheet(QString::fromLatin1(R"RFQSS(''' + QSS + ''')RFQSS"));
        }
    }
'''
sub("src/gui/application.cpp", "    setWindowIcon(_theme->applicationIcon());\n", CODE)
sub("src/gui/application.cpp", "#include \"application.h\"\n", "#include \"application.h\"\n#include <QStyleFactory>\n#include <QPalette>\n")
# 3) Linki: Pomoc (menu zasobnika) prowadzi do panelu, dokumentacja i nota prawna do ravenweb.eu.
sub("src/gui/owncloudgui.cpp",
    "QDesktopServices::openUrl(QUrl(Theme::instance()->helpUrl()));",
    'QDesktopServices::openUrl(QUrl(QStringLiteral("https://manager.deskraven.com/")));')
print("patch-ui: gotowe")
