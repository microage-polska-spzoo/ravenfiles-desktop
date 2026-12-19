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
        if (subPath != QLatin1String("/")) {
            // Najblizszy istniejacy element (plik -> jego folder), bo struktura serwera pojawia sie w folderze lokalnym po chwili.
            QString cand = QDir::cleanPath(rootLocal + subPath);
            while (cand.size() > rootLocal.size() && !QFileInfo::exists(cand)) {
                cand = QFileInfo(cand).path();
            }
            if (QFileInfo(cand).isFile()) {
                cand = QFileInfo(cand).path();
            }
            if (cand.size() >= rootLocal.size()) {
                target = cand;
            }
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

    if (!folderMan->map().isEmpty()) {
        QMessageBox::warning(nullptr, QStringLiteral("RavenFiles"),
            QStringLiteral("Masz ju\u017c osobne synchronizacje folder\u00f3w. Usu\u0144 je w ustawieniach RavenFiles (nie kasuj plik\u00f3w), a potem u\u017cyj tego przycisku. Dzi\u0119ki temu foldery nie zdubluj\u0105 si\u0119 na serwerze."));
        return;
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
    QTimer::singleShot(9000, this, []() {
        // Jeden wpis "RavenFiles" w panelu nawigacji Eksploratora (HKCU, bez uprawnien administratora).
        const QString root = QDir::homePath() + QStringLiteral("/RavenFiles");
        const QString clsid = QStringLiteral("{7C1F2B3A-5D4E-4F6A-9B8C-1A2B3C4D5E6F}");
        bool haveRoot = false;
        for (auto *f : FolderMan::instance()->map()) {
            if (FolderDefinition::prepareTargetPath(f->remotePath()) == QLatin1String("/")
                && QDir::cleanPath(f->path()).compare(QDir::cleanPath(root), Qt::CaseInsensitive) == 0 && QDir(root).exists()) {
                haveRoot = true;
            }
        }
        if (!haveRoot) {
            // Brak dzialajacej synchronizacji folderu glownego: usun wpis z panelu nawigacji (zamiast "Lokalizacja jest niedostepna").
            QSettings(QStringLiteral("HKEY_CURRENT_USER\\Software\\Classes\\CLSID"), QSettings::NativeFormat).remove(clsid);
            QSettings(QStringLiteral("HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Desktop\\NameSpace"), QSettings::NativeFormat).remove(clsid);
            QSettings(QStringLiteral("HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\HideDesktopIcons\\NewStartPanel"), QSettings::NativeFormat).remove(clsid);
            return;
        }
        const QString icon = QDir::toNativeSeparators(QCoreApplication::applicationDirPath() + QStringLiteral("/../ravenfiles.ico"));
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
    });
#endif
"""
AUTO = r"""
    QTimer::singleShot(5000, this, [this]() {
        // RavenFiles: jesli jest konto, a brak synchronizacji calego konta, utworz folder glowny (pliki na zadanie, bez pobierania).
        if (bestAvailableVfsMode() == Vfs::Off || AccountManager::instance()->accounts().isEmpty() || _syncUrl.isValid()) {
            return;
        }
        // Gdy sa juz jakiekolwiek synchronizacje (np. stare osobne foldery), nie tworzymy automatycznie folderu glownego:
        // nakladajace sie sciezki na serwerze moglyby dawac zagniezdzone kopie. Uzytkownik robi to swiadomie.
        if (!FolderMan::instance()->map().isEmpty()) {
            return;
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
    '{ providerSyncRootIdRegistryKey, QStringLiteral("DisplayNameResource"), REG_EXPAND_SZ, (displayName.compare(QStringLiteral("RavenFiles"), Qt::CaseInsensitive) == 0 ? displayName : QString(QStringLiteral("RavenFiles - ") + displayName)) },')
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
    if (src.contains(QStringLiteral("/OneDrive"), Qt::CaseInsensitive)) {
        warn(QStringLiteral("Ten folder jest zarz\u0105dzany przez OneDrive (\u015bcie\u017cka zawiera OneDrive). Najpierw wy\u0142\u0105cz w OneDrive kopi\u0119 tego folderu (Ustawienia OneDrive \u2192 Synchronizacja i kopia zapasowa \u2192 Zarz\u0105dzaj kopi\u0105 zapasow\u0105), aby wr\u00f3ci\u0142 do profilu u\u017cytkownika, a potem dodaj go do RavenFiles."));
        return;
    }
#ifdef Q_OS_WIN
    {
        // Przekierowanie folderu systemowego (Pulpit, Dokumenty, ...) pod RavenFiles, jak w OneDrive:
        // zawartosc jest przenoszona (ta sama partycja = zmiana nazwy), potem Windows dostaje nowa lokalizacje folderu.
        struct KnownFolder {
            QStandardPaths::StandardLocation location;
            GUID id;
        };
        const KnownFolder known[] = {
            {QStandardPaths::DesktopLocation, {0xB4BFCC3A, 0xDB2C, 0x424C, {0xB0, 0x29, 0x7F, 0xE9, 0x9A, 0x87, 0xC6, 0x41}}},
            {QStandardPaths::DocumentsLocation, {0xFDD39AD0, 0x238F, 0x46AF, {0xAD, 0xB4, 0x6C, 0x85, 0x48, 0x03, 0x69, 0xC7}}},
            {QStandardPaths::DownloadLocation, {0x374DE290, 0x123F, 0x4565, {0x91, 0x64, 0x39, 0xC4, 0x92, 0x5E, 0x46, 0x7B}}},
            {QStandardPaths::PicturesLocation, {0x33E28130, 0x4E1E, 0x4676, {0x83, 0x5A, 0x98, 0x39, 0x5C, 0x3B, 0xC3, 0xBB}}},
            {QStandardPaths::MusicLocation, {0x4BD8D571, 0x6D19, 0x48D3, {0xBE, 0x97, 0x42, 0x22, 0x20, 0x08, 0x0E, 0x43}}},
            {QStandardPaths::MoviesLocation, {0x18989B1D, 0x99B5, 0x455B, {0x84, 0x1C, 0xAB, 0x7C, 0x74, 0xE4, 0xDD, 0xFC}}},
        };
        for (const auto &kf : known) {
            if (!same(src, QDir::cleanPath(QStandardPaths::writableLocation(kf.location)))) {
                continue;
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
            const auto ask = QMessageBox::question(nullptr, QStringLiteral("RavenFiles"),
                QStringLiteral("Folder systemowy zostanie PRZEKIEROWANY do RavenFiles, jak w OneDrive. Jego zawarto\u015b\u0107 zostanie przeniesiona i zsynchronizowana z serwerem:\n\n%1\n\u2192 %2\n\nKontynuowa\u0107?").arg(QDir::toNativeSeparators(src), QDir::toNativeSeparators(dest)));
            if (ask != QMessageBox::Yes) {
                return;
            }
            QDir().mkpath(dest);
            struct Done {
                QString from;
                QString to;
                bool copied;
            };
            QList<Done> done;
            QString failure;
            bool ok = QDir(dest).exists();
            if (!ok) {
                failure = QStringLiteral("nie mo\u017cna utworzy\u0107 folderu docelowego");
            }
            // Pulpit bywa zablokowany przez Eksploratora: gdy zmiana nazwy nie przejdzie, kopiujemy (zrodlo kasujemy dopiero po sukcesie).
            std::function<bool(const QString &, const QString &)> copyTree = [&copyTree](const QString &from, const QString &to) -> bool {
                const QFileInfo fi(from);
                if (fi.isDir() && !fi.isSymLink()) {
                    if (!QDir().mkpath(to)) {
                        return false;
                    }
                    const auto kids = QDir(from).entryInfoList(QDir::AllEntries | QDir::NoDotAndDotDot | QDir::Hidden | QDir::System);
                    for (const QFileInfo &k : kids) {
                        if (!copyTree(k.absoluteFilePath(), to + QLatin1Char('/') + k.fileName())) {
                            return false;
                        }
                    }
                    return true;
                }
                return QFile::copy(from, to);
            };
            const auto removeAny = [](const QString &path) {
                const QFileInfo fi(path);
                if (fi.isDir() && !fi.isSymLink()) {
                    QDir(path).removeRecursively();
                } else {
                    QFile::remove(path);
                }
            };
            const auto entries = QDir(src).entryInfoList(QDir::AllEntries | QDir::NoDotAndDotDot | QDir::Hidden | QDir::System);
            for (const QFileInfo &entry : entries) {
                if (!ok) {
                    break;
                }
                if (entry.fileName().compare(QStringLiteral("desktop.ini"), Qt::CaseInsensitive) == 0) {
                    continue;
                }
                QString target = dest + QLatin1Char('/') + entry.fileName();
                for (int i = 1; QFileInfo::exists(target) && i < 1000; ++i) {
                    target = dest + QLatin1Char('/') + entry.fileName() + QStringLiteral(" (lokalny %1)").arg(i);
                }
                if (QDir().rename(entry.absoluteFilePath(), target)) {
                    done.append({entry.absoluteFilePath(), target, false});
                } else if (copyTree(entry.absoluteFilePath(), target)) {
                    done.append({entry.absoluteFilePath(), target, true});
                } else {
                    removeAny(target);
                    ok = false;
                    failure = QStringLiteral("nie mo\u017cna przenie\u015b\u0107: ") + entry.fileName();
                }
            }
            if (ok) {
                const QString nativeDest = QDir::toNativeSeparators(dest);
                const HRESULT hr = SHSetKnownFolderPath(kf.id, 0, nullptr, reinterpret_cast<PCWSTR>(nativeDest.utf16()));
                ok = SUCCEEDED(hr);
                if (!ok) {
                    failure = QStringLiteral("Windows odrzuci\u0142 now\u0105 lokalizacj\u0119 (kod 0x%1)").arg(static_cast<quint32>(hr), 0, 16);
                }
            }
            if (!ok) {
                for (int i = done.size() - 1; i >= 0; --i) {
                    if (done.at(i).copied) {
                        removeAny(done.at(i).to);
                    } else {
                        QDir().rename(done.at(i).to, done.at(i).from);
                    }
                }
                warn(QStringLiteral("Nie uda\u0142o si\u0119 przekierowa\u0107 folderu. Zmiany zosta\u0142y cofni\u0119te.\\n\\nSzczeg\u00f3\u0142y: %1").arg(failure));
                return;
            }
            for (const Done &d : qAsConst(done)) {
                if (d.copied) {
                    removeAny(d.from);
                }
            }
            SHChangeNotify(SHCNE_ASSOCCHANGED, SHCNF_IDLIST, nullptr, nullptr);
            QDesktopServices::openUrl(QUrl::fromLocalFile(dest));
            return;
        }
    }
#endif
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
sub("src/gui/application.cpp", "#include <QUrlQuery>\n", "#include <QUrlQuery>\n#include <functional>\n#include <QFile>\n#ifdef Q_OS_WIN\n#include <shlobj.h>\n#endif\n#include <QStorageInfo>\n#include <QStandardPaths>\n#include <QMessageBox>\n")

# 8) Okno zasobnika: nowoczesny, jasny naglowek, zaokraglone wiersze, a "kropki" i przycisk serwera otwieraja
#    strone poczty/plikow zalogowana biletem (bez wpisywania hasla) - serwer: ocs/v2.php/apps/ravenfiles/api/v1/weblogin.
sub("src/gui/tray/usermodel.cpp", "namespace OCC {\n", r"""namespace OCC {

// RavenFiles: otwiera strone poczty (to=mail) albo plikow (to=files) w przeglada rce, zalogowana jednorazowym biletem.
static void ravenOpenWeb(const AccountPtr &account, const QString &to, const QUrl &fallback)
{
    auto *job = new JsonApiJob(account, QStringLiteral("ocs/v2.php/apps/ravenfiles/api/v1/weblogin"));
    QUrlQuery query;
    query.addQueryItem(QStringLiteral("to"), to);
    job->addQueryParams(query);
    QObject::connect(job, &JsonApiJob::jsonReceived, [fallback](const QJsonDocument &json, int) {
        const QString url = json.object().value(QStringLiteral("ocs")).toObject().value(QStringLiteral("data")).toObject().value(QStringLiteral("url")).toString();
        Utility::openBrowser(url.isEmpty() ? fallback : QUrl(url));
    });
    job->start();
}
""")
sub("src/gui/tray/usermodel.cpp", "#include <QDesktopServices>\n", "#include <QDesktopServices>\n#include <QJsonObject>\n#include <QJsonDocument>\n#include <QUrlQuery>\n#include \"networkjobs.h\"\n")
sub("src/gui/tray/usermodel.cpp", "    QDesktopServices::openUrl(url);\n}\n\nvoid UserModel::openCurrentAccountFolderFromTrayInfo",
    "    ravenOpenWeb(_users[_currentUserId]->account(), QStringLiteral(\"mail\"), QUrl(url));\n}\n\nvoid UserModel::openCurrentAccountFolderFromTrayInfo")
sub("src/gui/tray/usermodel.cpp", "    Utility::openBrowser(folderUrlForBrowser);\n    return;",
    "    ravenOpenWeb(_account->account(), QStringLiteral(\"files\"), folderUrlForBrowser);\n    return;")
sub("src/gui/tray/usermodel.cpp", "void UserAppsModel::openAppUrl(const QUrl &url)\n{\n    Utility::openBrowser(url);\n}",
    "void UserAppsModel::openAppUrl(const QUrl &url)\n{\n"
    "    const QString to = QUrlQuery(url).queryItemValue(QStringLiteral(\"to\"));\n"
    "    if (!to.isEmpty() && UserModel::instance()->currentUser()) {\n"
    "        ravenOpenWeb(UserModel::instance()->currentUser()->account(), to, url);\n"
    "        return;\n    }\n    Utility::openBrowser(url);\n}")
sub("theme/Style/Style.qml",
    "readonly property color currentUserHeaderColor: UserModel.currentUser ? UserModel.currentUser.headerColor : ncBlue\n"
    "    readonly property color currentUserHeaderTextColor: UserModel.currentUser ? UserModel.currentUser.headerTextColor : ncHeaderTextColor",
    "readonly property color currentUserHeaderColor: darkMode ? \"#1f232b\" : \"#ffffff\"\n"
    "    readonly property color currentUserHeaderTextColor: darkMode ? \"#f3f4f6\" : \"#111827\"")
sub("theme/Style/Style.qml", "property int trayWindowRadius: 10", "property int trayWindowRadius: 14")
sub("src/gui/tray/ActivityItem.qml", "    padding: Style.standardSpacing\n",
    "    padding: Style.standardSpacing\n\n    highlighted: false\n"
    "    background: Rectangle {\n        radius: 10\n"
    "        color: root.hovered ? Qt.rgba(palette.windowText.r, palette.windowText.g, palette.windowText.b, 0.07) : \"transparent\"\n    }\n")

# 9) Okno zasobnika: przezroczyste tlo poza obrysem, ikony plikow wg typu (zamiast krzyzykow) z plakietka akcji.
sub("src/gui/tray/MainWindow.qml", "    title:      Systray.windowTitle\n", "    title:      Systray.windowTitle\n    color:      \"transparent\"\n")
sub("src/gui/tray/ActivityList.qml", "            color: palette.highlight\n", "            color: Qt.rgba(0.145, 0.49, 0.88, 0.10)\n")
sub("src/gui/tray/ActivityItemContent.qml", "        Image {\n            id: activityIcon\n", r"""        Item {
            id: rfIcon
            readonly property bool active: model.thumbnail === undefined && (root.activityData.type === "File" || root.activityData.type === "Sync")
            readonly property string fileName: String(model.displayPath || model.message || "").split("/").pop().split("\\").pop()
            readonly property string ext: fileName.indexOf(".") > 0 ? fileName.split(".").pop().toLowerCase() : ""
            readonly property string act: (String(model.message || "") + " " + String(model.subject || "")).toLowerCase()
            readonly property string kind: /b\u0142\u0105d|error|nie uda/.test(act) ? "error"
                : /usun|delet|remov/.test(act) ? "delete"
                : /nazw|renam|przenie|moved/.test(act) ? "rename"
                : /wys|upload|sent/.test(act) ? "up"
                : /pobra|download|received/.test(act) ? "down" : "ok"
            readonly property color tint: {
                if (["pdf"].indexOf(ext) >= 0) return "#e5484d"
                if (["doc", "docx", "odt", "rtf"].indexOf(ext) >= 0) return "#2b7bf0"
                if (["xls", "xlsx", "csv", "ods"].indexOf(ext) >= 0) return "#1f9d55"
                if (["ppt", "pptx", "odp"].indexOf(ext) >= 0) return "#e8590c"
                if (["zip", "rar", "7z", "gz", "tar"].indexOf(ext) >= 0) return "#8e6bd6"
                if (["jpg", "jpeg", "png", "gif", "bmp", "webp", "svg", "heic"].indexOf(ext) >= 0) return "#12a594"
                if (["mp4", "mov", "avi", "mkv"].indexOf(ext) >= 0) return "#d6409f"
                if (["mp3", "wav", "flac", "m4a"].indexOf(ext) >= 0) return "#f59f00"
                if (["txt", "md", "log"].indexOf(ext) >= 0) return "#6b7280"
                return ext === "" ? "#f2b01e" : "#64748b"
            }
            visible: active
            anchors.verticalCenter: parent.verticalCenter
            anchors.left: parent.left
            width: thumbnailItem.imageWidth
            height: width

            Rectangle {
                anchors.fill: parent
                radius: width * 0.26
                color: Qt.rgba(rfIcon.tint.r, rfIcon.tint.g, rfIcon.tint.b, 0.16)
                border.width: 1
                border.color: Qt.rgba(rfIcon.tint.r, rfIcon.tint.g, rfIcon.tint.b, 0.35)

                Text {
                    anchors.centerIn: parent
                    text: rfIcon.ext === "" ? "\ud83d\udcc1" : rfIcon.ext.substring(0, 4).toUpperCase()
                    color: rfIcon.tint
                    font.bold: true
                    font.pixelSize: rfIcon.ext === "" ? parent.width * 0.5 : (rfIcon.ext.length > 3 ? parent.width * 0.26 : parent.width * 0.3)
                }
            }

            Rectangle {
                width: parent.width * 0.46
                height: width
                radius: width / 2
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                anchors.rightMargin: -width * 0.18
                anchors.bottomMargin: -width * 0.18
                color: rfIcon.kind === "error" || rfIcon.kind === "delete" ? "#e5484d" : rfIcon.kind === "rename" ? "#8e6bd6" : rfIcon.kind === "up" ? "#2b7bf0" : "#1f9d55"
                border.width: 2
                border.color: palette.base

                Text {
                    anchors.centerIn: parent
                    color: "white"
                    font.bold: true
                    font.pixelSize: parent.width * 0.62
                    text: rfIcon.kind === "error" ? "!" : rfIcon.kind === "delete" ? "\u2212" : rfIcon.kind === "rename" ? "\u21c4" : rfIcon.kind === "up" ? "\u2191" : rfIcon.kind === "down" ? "\u2193" : "\u2713"
                }
            }
        }

        Image {
            id: activityIcon
            visible: !rfIcon.active
""")

# 10) Okno zasobnika wg makiety: karta statusu, awatar z inicjalami, przyciski-pigulki, stopka, puste okno.
import shutil
for f in ("RfButton.qml", "RfAvatar.qml"):
    shutil.copy(pathlib.Path(__file__).resolve().parent / "qml" / f, root / "src/gui/tray" / f)
sub("resources.qrc", "        <file>src/gui/tray/SyncStatus.qml</file>\n",
    "        <file>src/gui/tray/SyncStatus.qml</file>\n        <file>src/gui/tray/RfButton.qml</file>\n        <file>src/gui/tray/RfAvatar.qml</file>\n")
sub("theme/Style/Style.qml", "property int trayWindowHeight: variableSize(510)", "property int trayWindowHeight: variableSize(580)")
sub("theme/Style/Style.qml", "property int trayWindowHeaderHeight: variableSize(50)", "property int trayWindowHeaderHeight: variableSize(62)")
sub("theme/Style/Style.qml", "property int accountAvatarSize: (trayWindowHeaderHeight - 16)", "property int accountAvatarSize: (trayWindowHeaderHeight - 24)")

M = "src/gui/tray/MainWindow.qml"
sub(M, "        border.width: Style.trayWindowBorderWidth\n        border.color: palette.dark\n        color: palette.base",
    "        border.width: Style.trayWindowBorderWidth\n        border.color: Style.darkMode ? \"#323846\" : \"#dfe3ea\"\n        color: Style.darkMode ? \"#1b1f27\" : \"#ffffff\"")
sub(M, "            anchors.top: trayWindowUnifiedSearchInputContainer.bottom\n            anchors.left: trayWindowMainItem.left\n            anchors.right: trayWindowMainItem.right\n        }\n\n        Rectangle {\n            id: syncStatusSeparator",
    "            anchors.top: trayWindowUnifiedSearchInputContainer.bottom\n            anchors.left: trayWindowMainItem.left\n            anchors.right: trayWindowMainItem.right\n"
    "            anchors.topMargin: 12\n            anchors.leftMargin: 14\n            anchors.rightMargin: 14\n        }\n\n        Rectangle {\n            id: syncStatusSeparator")
sub(M, "        SyncStatus {\n            id: syncStatus\n",
    "        Rectangle {\n            id: syncCard\n            anchors.fill: syncStatus\n            radius: 14\n            visible: syncStatus.visible\n"
    "            color: Style.darkMode ? \"#232833\" : \"#f4f7ff\"\n            border.width: 1\n            border.color: Style.darkMode ? \"#2f3644\" : \"#dbe6fb\"\n        }\n\n"
    "        SyncStatus {\n            id: syncStatus\n")
sub(M, "            color: palette.dark\n            visible: !trayWindowMainItem.isUnifiedSearchActive\n        }\n\n        Loader {\n            id: newActivitiesButtonLoader",
    "            color: palette.dark\n            visible: false\n        }\n\n        Loader {\n            id: newActivitiesButtonLoader")
sub(M, "            anchors.top: syncStatus.bottom\n            anchors.left: trayWindowMainItem.left\n            anchors.right: trayWindowMainItem.right\n            anchors.bottom: trayWindowMainItem.bottom\n\n            activeFocusOnTab",
    "            anchors.top: syncStatus.bottom\n            anchors.left: trayWindowMainItem.left\n            anchors.right: trayWindowMainItem.right\n            anchors.bottom: rfFooter.top\n"
    "            anchors.topMargin: 8\n            anchors.leftMargin: 6\n            anchors.rightMargin: 6\n\n            activeFocusOnTab")
sub(M, "        ActivityList {\n            id: activityList\n",
    """        Item {
            id: rfFooter
            anchors.left: trayWindowMainItem.left
            anchors.right: trayWindowMainItem.right
            anchors.bottom: trayWindowMainItem.bottom
            height: 60
            visible: !trayWindowMainItem.isUnifiedSearchActive

            Rectangle {
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.right: parent.right
                height: 1
                color: Style.darkMode ? "#2f3644" : "#eef0f4"
            }

            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 14
                anchors.rightMargin: 14
                anchors.topMargin: 2
                spacing: 10

                RfButton {
                    Layout.fillWidth: true
                    dark: Style.darkMode
                    text: "Otw\\u00f3rz folder"
                    visible: UserModel.currentUser.hasLocalFolder
                    onClicked: UserModel.openCurrentAccountLocalFolder()
                }

                RfButton {
                    Layout.fillWidth: true
                    primary: true
                    dark: Style.darkMode
                    text: "Otw\\u00f3rz w przegl\\u0105darce"
                    onClicked: UserModel.openCurrentAccountServer()
                }
            }
        }

        ActivityList {
            id: activityList
""")

sub("src/gui/tray/SyncStatus.qml", "    Button {\n        id: syncNowButton\n\n        Layout.rightMargin: Style.trayHorizontalMargin\n\n        text: qsTr(\"Sync now\")\n\n        padding: Style.smallSpacing\n",
    "    RfButton {\n        id: syncNowButton\n\n        Layout.rightMargin: Style.trayHorizontalMargin\n\n        primary: true\n        dark: Style.darkMode\n        text: \"Synchronizuj\"\n")
sub("src/gui/tray/SyncStatus.qml", "    Button {\n        Layout.rightMargin: Style.trayHorizontalMargin\n\n        text: qsTr(\"Resolve conflicts\")\n",
    "    RfButton {\n        Layout.rightMargin: Style.trayHorizontalMargin\n\n        primary: true\n        dark: Style.darkMode\n        text: qsTr(\"Resolve conflicts\")\n")

sub("src/gui/tray/UnifiedSearchInputContainer.qml", "    selectByMouse: true\n",
    "    selectByMouse: true\n\n    background: Rectangle {\n        radius: height / 2\n        color: Style.darkMode ? \"#232833\" : \"#f3f4f6\"\n"
    "        border.width: root.activeFocus ? 1 : 0\n        border.color: \"#2563eb\"\n    }\n")

C = "src/gui/tray/CurrentAccountHeaderButton.qml"
sub(C, "            source: (UserModel.currentUser && UserModel.currentUser.avatar !== \"\") ? UserModel.currentUser.avatar : \"image://avatars/fallbackWhite\"\n",
    "            source: \"\"\n")
sub(C, "            Accessible.name: qsTr(\"Current account avatar\")\n",
    "            Accessible.name: qsTr(\"Current account avatar\")\n\n            RfAvatar {\n                anchors.fill: parent\n                name: UserModel.currentUser ? UserModel.currentUser.name : \"\"\n            }\n")
sub(C, "                visible: UserModel.numUsers() > 1\n", "                visible: true\n                opacity: 0.6\n                font.pixelSize: Style.subLinePixelSize\n")

sub("src/gui/tray/TrayWindowHeader.qml", "    RowLayout {\n        id: trayWindowHeaderLayout\n",
    "    Rectangle {\n        anchors.bottom: parent.bottom\n        anchors.left: parent.left\n        anchors.right: parent.right\n        height: 1\n        color: Style.darkMode ? \"#2f3644\" : \"#eef0f4\"\n    }\n\n    RowLayout {\n        id: trayWindowHeaderLayout\n")

L = "src/gui/tray/ActivityList.qml"
sub(L, """            Image {
                width: parent.width
                verticalAlignment: Image.AlignVCenter
                horizontalAlignment: Image.AlignHCenter
                fillMode: Image.PreserveAspectFit
                source: "image://svgimage-custom-color/activity.svg/" + palette.midlight
            }
""", """            Item {
                width: parent.width
                height: 84

                Rectangle {
                    anchors.centerIn: parent
                    width: 72
                    height: 72
                    radius: 36
                    color: Style.darkMode ? "#1e2a44" : "#e8f0fe"

                    Text {
                        anchors.centerIn: parent
                        text: "\\u2713"
                        color: "#2563eb"
                        font.pixelSize: 34
                        font.bold: true
                    }
                }
            }
""")
sub(L, "               text: qsTr(\"No activities yet\")\n               font.bold: true\n",
    "               text: \"Wszystko aktualne\"\n               font.bold: true\n               font.pixelSize: 15\n")


# 11) Ikony naglowka: czyste ikony liniowe zamiast domyslnych (folder, aplikacje), delikatne tlo po najechaniu.
shutil.copy(pathlib.Path(__file__).resolve().parent / "qml" / "RfIcon.qml", root / "src/gui/tray" / "RfIcon.qml")
sub("resources.qrc", "        <file>src/gui/tray/RfAvatar.qml</file>\n",
    "        <file>src/gui/tray/RfAvatar.qml</file>\n        <file>src/gui/tray/RfIcon.qml</file>\n")
sub("src/gui/tray/HeaderButton.qml", "    Layout.alignment: Qt.AlignRight\n    Layout.preferredWidth:  Style.trayWindowHeaderHeight\n",
    "    background: Rectangle {\n        anchors.fill: parent\n        anchors.margins: 9\n        radius: 10\n"
    "        color: root.hovered ? Qt.rgba(palette.windowText.r, palette.windowText.g, palette.windowText.b, 0.08) : \"transparent\"\n    }\n\n"
    "    Layout.alignment: Qt.AlignRight\n    Layout.preferredWidth:  Style.trayWindowHeaderHeight\n")
F = "src/gui/tray/TrayFoldersMenuButton.qml"
sub(F, "                visible: root.currentUser.hasLocalFolder\n                source: root.currentUser.isConnected", "                visible: false\n                source: root.currentUser.isConnected")
sub(F, "                source: \"image://svgimage-custom-color/folder.svg/\" + palette.windowText\n",
    "                source: \"\"\n\n                RfIcon {\n                    anchors.centerIn: parent\n                    kind: \"folder\"\n                    color: palette.windowText\n                }\n")
sub("src/gui/tray/TrayWindowHeader.qml", "            icon.source: \"image://svgimage-custom-color/more-apps.svg/\" + palette.windowText\n",
    "            RfIcon {\n                anchors.centerIn: parent\n                kind: \"apps\"\n                color: palette.windowText\n            }\n")

# 12) Udostepnianie: Enter w polu wyszukiwania wybiera pierwszy wynik, a pole nie jest blokowane w trakcie szukania (znikalo po Enter).
sub("src/gui/filedetails/ShareeSearchField.qml",
    "                if(shareeListView.currentIndex > -1) {\n                    shareeListView.itemAtIndex(shareeListView.currentIndex).selectItem();\n                    event.accepted = true;\n                    break;\n                }\n",
    "                if(shareeListView.currentIndex > -1) {\n                    shareeListView.itemAtIndex(shareeListView.currentIndex).selectItem();\n                    event.accepted = true;\n                    break;\n                } else if (shareeListView.count > 0) {\n"
    "                    const first = shareeListView.itemAtIndex(0);\n                    if (first && first.enabled) {\n                        first.selectItem();\n                    }\n                    event.accepted = true;\n                    break;\n                }\n")
sub("src/gui/filedetails/ShareView.qml", " && !shareeSearchField.isShareeFetchOngoing", "")

print("patch-ui: gotowe")
