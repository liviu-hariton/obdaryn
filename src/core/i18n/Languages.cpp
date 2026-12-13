// SPDX-License-Identifier: GPL-3.0-or-later

#include "i18n/Languages.h"

#include <QDir>
#include <QLocale>
#include <algorithm>

namespace obdaryn {

namespace {

/// "ro-RO" and "ro_RO" are the same language: Qt's resource names use '_'.
QString normalized(const QString &code)
{
    QString c = code.trimmed();
    c.replace(QLatin1Char('-'), QLatin1Char('_'));
    return c;
}

/// "pt_BR" → "pt"; "ro" stays "ro".
QString withoutTerritory(const QString &code)
{
    return code.section(QLatin1Char('_'), 0, 0);
}

} // namespace

QStringList Languages::availableIn(const QString &dir)
{
    // The build also makes obdaryn_en.qm (only English plural forms): it is
    // the source language, listed once below.
    QStringList codes;
    const QString prefix = QStringLiteral("obdaryn_");
    for (const QString &file : QDir(dir).entryList({prefix + QStringLiteral("*.qm")}, QDir::Files)) {
        const QString code = file.mid(prefix.size()).chopped(3); // drop ".qm"
        if (!code.isEmpty() && code != source())
            codes << code;
    }
    // Alphabetical by the name people read, not by the code ("Deutsch" before "Español").
    std::sort(codes.begin(), codes.end(), [](const QString &a, const QString &b) {
        return QString::localeAwareCompare(nativeName(a), nativeName(b)) < 0;
    });
    codes.prepend(source());
    return codes;
}

QStringList Languages::available()
{
    // Computed once: the embedded translations never change while running.
    static const QStringList codes = availableIn(QStringLiteral(":/i18n"));
    return codes;
}

QString Languages::nativeName(const QString &code)
{
    // Qt names "en" after its default territory ("American English"); the
    // app's source text is plain English.
    if (code == source())
        return QStringLiteral("English");
    const QLocale locale(code);
    QString name = locale.nativeLanguageName();
    if (name.isEmpty() || locale.language() == QLocale::C)
        return code; // a code Qt does not know: still selectable, shown as is
    // CLDR writes many names in lower case ("română", "français"); a menu
    // entry starts with a capital, using the language's own casing rules.
    name.replace(0, 1, locale.toUpper(name.left(1)));
    return name;
}

QString Languages::resolve(const QString &code, const QStringList &available)
{
    const QString c = normalized(code);
    if (available.contains(c))
        return c;
    const QString base = withoutTerritory(c);
    if (available.contains(base))
        return base;
    return source();
}

QString Languages::firstMatch(const QStringList &preferred, const QStringList &available)
{
    // The user's order of preference wins: each entry is tried as written,
    // then without its territory, before the next entry is looked at.
    for (const QString &p : preferred) {
        const QString c = normalized(p);
        if (available.contains(c))
            return c;
        if (available.contains(withoutTerritory(c)))
            return withoutTerritory(c);
    }
    return source();
}

QString Languages::systemDefault(const QStringList &available)
{
    return firstMatch(QLocale::system().uiLanguages(), available);
}

} // namespace obdaryn
