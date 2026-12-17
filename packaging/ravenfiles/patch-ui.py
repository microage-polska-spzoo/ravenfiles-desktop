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

# 4) Adres ravenfiles://sync?server=...&path=/Folder (przycisk "Sync z RavenFiles" na stronie plików):
#    program dodaje synchronizację wskazanego folderu bez udziału użytkownika (albo otwiera logowanie, gdy brak konta).
sub("src/gui/application.h", "    void handleEditLocallyFromOptions();\n",
    "    void handleEditLocallyFromOptions();\n    void handleSyncFromOptions();\n")
sub("src/gui/application.h", "    QUrl _editFileLocallyUrl;\n", "    QUrl _editFileLocallyUrl;\n    QUrl _syncUrl;\n")
sub("src/gui/application.cpp", "#include <QStyleFactory>\n", "#include <QStyleFactory>\n#include <QUrlQuery>\n#include <QDir>\n#include <QFileInfo>\n")
sub("src/gui/application.cpp",
    '        } else if (option.startsWith(QStringLiteral(APPLICATION_URI_HANDLER_SCHEME "://open"))) {',
    '        } else if (option.startsWith(QStringLiteral("ravenfiles://sync"))) {\n'
    '            _syncUrl = QUrl(option);\n'
    '        } else if (option.startsWith(QStringLiteral(APPLICATION_URI_HANDLER_SCHEME "://open"))) {')
sub("src/gui/application.cpp", "void Application::handleEditLocallyFromOptions()\n{\n",
    "void Application::handleEditLocallyFromOptions()\n{\n"
    "    if (_syncUrl.isValid()) {\n"
    "        QTimer::singleShot(1500, this, [this]() { handleSyncFromOptions(); });\n"
    "    }\n")
HANDLER = r"""void Application::handleSyncFromOptions()
{
    if (!_syncUrl.isValid()) {
        return;
    }
    const QUrl url = _syncUrl;
    _syncUrl.clear();
    const QUrlQuery query(url);
    QString remote = query.queryItemValue(QStringLiteral("path"), QUrl::FullyDecoded);
    if (remote.isEmpty()) {
        remote = QStringLiteral("/");
    }
    if (!remote.startsWith(QLatin1Char('/'))) {
        remote.prepend(QLatin1Char('/'));
    }
    while (remote.size() > 1 && remote.endsWith(QLatin1Char('/'))) {
        remote.chop(1);
    }
    // Model jak OneDrive: jeden folder glowny RavenFiles synchronizuje cale konto; wskazany podfolder tylko pokazujemy w Eksploratorze.
    const QString subPath = remote;
    remote = QStringLiteral("/");
    const bool autoMode = query.hasQueryItem(QStringLiteral("auto"));
    const auto openLocal = [subPath, autoMode](const QString &rootLocal) {
        if (autoMode) {
            return;
        }
        QString target = rootLocal;
        if (subPath != QLatin1String("/") && QDir(rootLocal + subPath).exists()) {
            target = rootLocal + subPath;
        }
        QDesktopServices::openUrl(QUrl::fromLocalFile(target));
    };

    const auto accounts = AccountManager::instance()->accounts();
    if (accounts.isEmpty()) {
        // Brak konta: pokaż logowanie (adres serwera jest wpisany); po zalogowaniu kliknij przycisk na stronie jeszcze raz.
        if (_gui) {
            _gui->slotNewAccountWizard();
        }
        return;
    }
    AccountStatePtr accountState = accounts.first();
    const QString server = query.queryItemValue(QStringLiteral("server"), QUrl::FullyDecoded);
    if (!server.isEmpty()) {
        const QString host = QUrl(server).host();
        for (const auto &candidate : accounts) {
            if (candidate->account()->url().host() == host) {
                accountState = candidate;
                break;
            }
        }
    }

    const auto folderMan = FolderMan::instance();
    for (auto *existing : folderMan->map()) {
        if (existing->accountState() == accountState.data() && FolderDefinition::prepareTargetPath(existing->remotePath()) == FolderDefinition::prepareTargetPath(remote)) {
            // Folder glowny jest juz synchronizowany: otworz go (lub podfolder) w Eksploratorze.
            openLocal(existing->path());
            return;
        }
    }

    QString name = remote == QLatin1String("/") ? Theme::instance()->appNameGUI() : remote.mid(remote.lastIndexOf(QLatin1Char('/')) + 1);
    name.replace(QRegularExpression(QStringLiteral("[\\\\/:*?\"<>|]")), QStringLiteral("_"));
    const QString base = QDir::homePath() + QLatin1Char('/') + Theme::instance()->appNameGUI();
    QString local = remote == QLatin1String("/") ? base : base + QLatin1Char('/') + name;
    for (int i = 2; QDir(local).exists() && !QDir(local).isEmpty() && i < 100; ++i) {
        local = (remote == QLatin1String("/") ? base : base + QLatin1Char('/') + name) + QStringLiteral(" (%1)").arg(i);
    }
    if (!QDir().mkpath(local)) {
        qCWarning(lcApplication) << "ravenfiles://sync: nie mozna utworzyc folderu" << local;
        return;
    }
    const auto validity = folderMan->checkPathValidityForNewFolder(local, accountState->account()->url());
    if (validity.first != FolderMan::PathValidityResult::Valid) {
        qCWarning(lcApplication) << "ravenfiles://sync: folder lokalny odrzucony:" << validity.second;
        if (_gui) {
            _gui->slotShowSettings();
        }
        return;
    }

    FolderDefinition definition;
    definition.localPath = FolderDefinition::prepareLocalPath(local);
    definition.targetPath = FolderDefinition::prepareTargetPath(remote);
    definition.ignoreHiddenFiles = folderMan->ignoreHiddenFiles();
    definition.virtualFilesMode = bestAvailableVfsMode();
    if (folderMan->navigationPaneHelper().showInExplorerNavigationPane()) {
        definition.navigationPaneClsid = QUuid::createUuid();
    }
    if (auto *folder = folderMan->addFolder(accountState.data(), definition)) {
        if (definition.virtualFilesMode != Vfs::Off) {
            folder->setRootPinState(PinState::OnlineOnly);
        }
        folder->journalDb()->setSelectiveSyncList(SyncJournalDb::SelectiveSyncWhiteList, QStringList() << QLatin1String("/"));
        folderMan->setSyncEnabled(true);
        folderMan->scheduleAllFolders();
        qCInfo(lcApplication) << "ravenfiles://sync: dodano synchronizacje" << remote << "->" << local;
    }
    if (_gui && !autoMode) {
        _gui->slotShowSettings();
    }
    openLocal(local);
}

"""
sub("src/gui/application.cpp", "QString substLang(const QString &lang)\n", HANDLER + "QString substLang(const QString &lang)\n")
sub("src/gui/application.cpp", "#include <QUrlQuery>\n", "#include <QUrlQuery>\n#include <QRegularExpression>\n#include <QDesktopServices>\n")

# 5) Panel nawigacji Eksploratora: bez osobnych wpisów dla każdego folderu; jeden wpis "RavenFiles" (ikona DeskRaven)
#    wskazujący na folder RavenFiles w profilu użytkownika, pod którym lądują foldery dodawane przyciskiem "Sync z RavenFiles".
sub("src/libsync/configfile.cpp",
    "    return settings.value(QLatin1String(showInExplorerNavigationPaneC), defaultValue).toBool();",
    "    Q_UNUSED(defaultValue)\n    Q_UNUSED(settings)\n    return false; // RavenFiles: jeden wspolny wpis w panelu nawigacji (rejestrowany przy starcie)")
NAV = r"""    _gui->createTray();
#ifdef Q_OS_WIN
    {
        // Jeden wpis "RavenFiles" w panelu nawigacji Eksploratora (HKCU, bez uprawnien administratora).
        const QString root = QDir::homePath() + QStringLiteral("/RavenFiles");
        QDir().mkpath(root);
        const QString icon = QDir::toNativeSeparators(QCoreApplication::applicationDirPath() + QStringLiteral("/../ravenfiles.ico"));
        const QString clsid = QStringLiteral("{7C1F2B3A-5D4E-4F6A-9B8C-1A2B3C4D5E6F}");
        const auto put = [](const QString &key, const QString &name, const QVariant &value) {
            QSettings reg(QStringLiteral("HKEY_CURRENT_USER\\") + key, QSettings::NativeFormat);
            reg.setValue(name, value);
            reg.sync();
        };
        const QString base = QStringLiteral("Software\\Classes\\CLSID\\") + clsid;
        for (const QString &nm : {QStringLiteral("Default"), QStringLiteral(".")}) {
            put(base, nm, QStringLiteral("RavenFiles"));
        }
        put(base, QStringLiteral("System.IsPinnedToNameSpaceTree"), 1);
        put(base, QStringLiteral("SortOrderIndex"), 0x42);
        for (const QString &nm : {QStringLiteral("Default"), QStringLiteral(".")}) {
            put(base + QStringLiteral("\\DefaultIcon"), nm, icon);
            put(base + QStringLiteral("\\InProcServer32"), nm, QStringLiteral("%systemroot%\\system32\\shell32.dll"));
        }
        put(base + QStringLiteral("\\Instance"), QStringLiteral("CLSID"), QStringLiteral("{0E5AAE11-A475-4c5b-AB00-C66DE400274E}"));
        put(base + QStringLiteral("\\Instance\\InitPropertyBag"), QStringLiteral("Attributes"), 0x11);
        put(base + QStringLiteral("\\Instance\\InitPropertyBag"), QStringLiteral("TargetFolderPath"), QDir::toNativeSeparators(root));
        put(base + QStringLiteral("\\ShellFolder"), QStringLiteral("FolderValueFlags"), 0x28);
        put(base + QStringLiteral("\\ShellFolder"), QStringLiteral("Attributes"), 0xF080004D);
        for (const QString &nm : {QStringLiteral("Default"), QStringLiteral(".")}) {
            put(QStringLiteral("Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Desktop\\NameSpace\\") + clsid, nm, QStringLiteral("RavenFiles"));
        }
        put(QStringLiteral("Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\HideDesktopIcons\\NewStartPanel"), clsid, 1);
    }
#endif
"""
AUTO = r"""
    QTimer::singleShot(5000, this, [this]() {
        // RavenFiles: jesli jest konto, a brak synchronizacji calego konta, utworz folder glowny (pliki na zadanie, bez pobierania).
        if (bestAvailableVfsMode() == Vfs::Off || AccountManager::instance()->accounts().isEmpty() || _syncUrl.isValid()) {
            return;
        }
        for (auto *f : FolderMan::instance()->map()) {
            if (FolderDefinition::prepareTargetPath(f->remotePath()) == QLatin1String("/")) {
                return;
            }
        }
        _syncUrl = QUrl(QStringLiteral("ravenfiles://sync?path=/&auto=1"));
        handleSyncFromOptions();
    });
"""
sub("src/gui/application.cpp", "    _gui->createTray();\n", NAV + AUTO)
sub("src/gui/application.cpp", "#include <QUrlQuery>\n", "#include <QUrlQuery>\n#include <QSettings>\n#include <QVariant>\n")

# 6) Wpis synchronizacji w panelu nawigacji (Windows tworzy go osobno dla kazdego folderu): nazwa "RavenFiles - <folder>" i ikona DeskRaven.
sub("src/libsync/vfs/cfapi/cfapiwrapper.cpp",
    '{ providerSyncRootIdRegistryKey, QStringLiteral("DisplayNameResource"), REG_EXPAND_SZ, displayName },',
    '{ providerSyncRootIdRegistryKey, QStringLiteral("DisplayNameResource"), REG_EXPAND_SZ, QString(QStringLiteral("RavenFiles - ") + displayName) },')
sub("src/libsync/vfs/cfapi/cfapiwrapper.cpp",
    'QString(QDir::toNativeSeparators(qApp->applicationFilePath()) + QStringLiteral(",0"))',
    'QString(QDir::toNativeSeparators(QDir(qApp->applicationDirPath()).absoluteFilePath(QStringLiteral("../ravenfiles.ico"))))')

# 7) Menu kontekstowe folderu "Dodaj do RavenFiles": adres ravenfiles://addfolder?path=<folder> przenosi folder pod ~\\RavenFiles
#    (tam jest synchronizowany razem z kontem). Foldery systemowe i inne dyski sa odrzucane z komunikatem.
ADDFOLDER = r"""void Application::handleAddFolderFromOptions()
{
    const QString src = QDir::cleanPath(_addFolderPath);
    _addFolderPath.clear();
    const auto warn = [](const QString &text) {
        QMessageBox::warning(nullptr, QStringLiteral("RavenFiles"), text);
    };
    const QFileInfo info(src);
    if (src.isEmpty() || !info.isDir()) {
        return;
    }
    const QString rootDir = QDir::cleanPath(QDir::homePath() + QStringLiteral("/RavenFiles"));
    const auto same = [](const QString &a, const QString &b) { return a.compare(b, Qt::CaseInsensitive) == 0; };
    if (same(src, rootDir) || src.startsWith(rootDir + QLatin1Char('/'), Qt::CaseInsensitive)) {
        warn(QStringLiteral("Ten folder jest ju\u017c w RavenFiles."));
        return;
    }
    if (AccountManager::instance()->accounts().isEmpty()) {
        warn(QStringLiteral("Najpierw zaloguj si\u0119 w programie RavenFiles."));
        return;
    }
    for (auto *f : FolderMan::instance()->map()) {
        const QString fp = QDir::cleanPath(f->path());
        if (FolderDefinition::prepareTargetPath(f->remotePath()) == QLatin1String("/")) {
            continue;
        }
        if (same(src, fp) || src.startsWith(fp + QLatin1Char('/'), Qt::CaseInsensitive) || fp.startsWith(src + QLatin1Char('/'), Qt::CaseInsensitive)) {
            warn(QStringLiteral("Ten folder (lub folder wewn\u0105trz niego) jest ju\u017c synchronizowany osobno. Usu\u0144 najpierw t\u0119 synchronizacj\u0119 w ustawieniach RavenFiles."));
            return;
        }
    }
    QStringList blocked;
    blocked << QDir::homePath();
    for (const auto location : {QStandardPaths::DesktopLocation, QStandardPaths::DocumentsLocation, QStandardPaths::DownloadLocation,
                                QStandardPaths::PicturesLocation, QStandardPaths::MusicLocation, QStandardPaths::MoviesLocation}) {
        blocked << QStandardPaths::writableLocation(location);
    }
    for (const QString &b : qAsConst(blocked)) {
        if (same(src, QDir::cleanPath(b))) {
            warn(QStringLiteral("Folder\u00f3w systemowych (np. Pulpit, Dokumenty) nie mo\u017cna przenie\u015b\u0107 w ca\u0142o\u015bci. Utw\u00f3rz w nich podfolder i dodaj go do RavenFiles."));
            return;
        }
    }
    if (info.isRoot() || !QDir(rootDir).exists()) {
        warn(QStringLiteral("Folder g\u0142\u00f3wny RavenFiles nie jest jeszcze gotowy. Poczekaj chwil\u0119 i spr\u00f3buj ponownie."));
        return;
    }
    if (QStorageInfo(src).rootPath() != QStorageInfo(rootDir).rootPath()) {
        warn(QStringLiteral("Folder jest na innym dysku ni\u017c folder RavenFiles. Przenie\u015b go r\u0119cznie na ten sam dysk."));
        return;
    }
    const QString dest = rootDir + QLatin1Char('/') + info.fileName();
    if (QFileInfo::exists(dest)) {
        warn(QStringLiteral("W RavenFiles jest ju\u017c folder o tej nazwie."));
        return;
    }
    const auto answer = QMessageBox::question(nullptr, QStringLiteral("RavenFiles"),
        QStringLiteral("Folder zostanie PRZENIESIONY do RavenFiles i zsynchronizowany z serwerem:\n\n%1\n\u2192 %2\n\nKontynuowa\u0107?").arg(QDir::toNativeSeparators(src), QDir::toNativeSeparators(dest)));
    if (answer != QMessageBox::Yes) {
        return;
    }
    if (!QDir().rename(src, dest)) {
        warn(QStringLiteral("Nie uda\u0142o si\u0119 przenie\u015b\u0107 folderu. Zamknij pliki z tego folderu i spr\u00f3buj ponownie."));
        return;
    }
    QDesktopServices::openUrl(QUrl::fromLocalFile(dest));
}

"""
sub("src/gui/application.h", "    void handleSyncFromOptions();\n", "    void handleSyncFromOptions();\n    void handleAddFolderFromOptions();\n")
sub("src/gui/application.h", "    QUrl _syncUrl;\n", "    QUrl _syncUrl;\n    QString _addFolderPath;\n")
sub("src/gui/application.cpp",
    '        } else if (option.startsWith(QStringLiteral("ravenfiles://sync"))) {',
    '        } else if (option.startsWith(QStringLiteral("ravenfiles://addfolder"))) {\n'
    '            const int at = option.indexOf(QStringLiteral("path="));\n'
    '            _addFolderPath = at >= 0 ? option.mid(at + 5).remove(QLatin1Char(\'"\')) : QString();\n'
    '        } else if (option.startsWith(QStringLiteral("ravenfiles://sync"))) {')
sub("src/gui/application.cpp", "    if (_syncUrl.isValid()) {\n        QTimer::singleShot(1500, this, [this]() { handleSyncFromOptions(); });\n    }\n",
    "    if (_syncUrl.isValid()) {\n        QTimer::singleShot(1500, this, [this]() { handleSyncFromOptions(); });\n    }\n"
    "    if (!_addFolderPath.isEmpty()) {\n        QTimer::singleShot(1000, this, [this]() { handleAddFolderFromOptions(); });\n    }\n")
sub("src/gui/application.cpp", "QString substLang(const QString &lang)\n", ADDFOLDER + "QString substLang(const QString &lang)\n")
sub("src/gui/application.cpp", "#include <QUrlQuery>\n", "#include <QUrlQuery>\n#include <QStorageInfo>\n#include <QStandardPaths>\n#include <QMessageBox>\n")

print("patch-ui: gotowe")
