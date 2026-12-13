// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

// The UI languages Obdaryn ships, found at runtime instead of listed in code.
//
// A language exists when its compiled translation (`:/i18n/obdaryn_<code>.qm`,
// built from `i18n/obdaryn_<code>.ts`) is embedded in the app. English is the
// source language and always exists. Adding a language therefore needs no C++
// or QML change: see docs/TRANSLATING.md.
//
// Codes are Qt locale names without the territory when it is not needed:
// "en", "ro", "de", or "pt_BR" when a regional variant differs.

#include <QString>
#include <QStringList>

namespace obdaryn {

class Languages
{
public:
    /// The source language: every text exists in it.
    static QString source() { return QStringLiteral("en"); }

    /// Every language whose translation is embedded, English first, then the
    /// others in alphabetical order of their own names.
    static QStringList available();
    /// Same, looking in `dir` (a resource or file system folder) for
    /// obdaryn_<code>.qm files. Exposed for tests.
    static QStringList availableIn(const QString &dir);

    /// The language's name in that language ("English", "Română", "Deutsch"),
    /// so people find their own language whatever the UI shows now.
    static QString nativeName(const QString &code);

    /// The best match for `code` among `available`: the exact code, else the
    /// same language without the territory ("pt_BR" → "pt", "ro-RO" → "ro"),
    /// else the source language.
    static QString resolve(const QString &code, const QStringList &available);

    /// The first of the system's preferred languages that Obdaryn has (in the
    /// order set in System Settings), else the source language.
    static QString systemDefault(const QStringList &available);
    /// Same, from an explicit preference list (QLocale::uiLanguages() style:
    /// "ro-RO", "en-US"). Exposed for tests.
    static QString firstMatch(const QStringList &preferred, const QStringList &available);
};

} // namespace obdaryn
