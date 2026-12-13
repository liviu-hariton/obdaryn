// SPDX-License-Identifier: GPL-3.0-or-later
//
// The UI languages are found at runtime from the embedded translations, so
// adding one needs no code change. These tests pin how they are found, named
// and matched to the system's preferences.

#include "i18n/Languages.h"
#include "obd/DtcDatabase.h"

#include <QFile>
#include <QTemporaryDir>
#include <QTest>

using namespace obdaryn;

class TestLanguages : public QObject
{
    Q_OBJECT
private slots:
    void foundFromTranslationFiles();
    void nativeNames();
    void resolve();
    void systemPreferences();
    void codeExplanationLayers();
};

void TestLanguages::foundFromTranslationFiles()
{
    QTemporaryDir dir;
    QVERIFY(dir.isValid());
    // obdaryn_en.qm only carries English plural forms: English is listed once.
    for (const char *name : {"obdaryn_ro.qm", "obdaryn_de.qm", "obdaryn_en.qm", "qtbase_fr.qm", "obdaryn_es.ts"}) {
        QFile f(dir.filePath(QString::fromLatin1(name)));
        QVERIFY(f.open(QIODevice::WriteOnly));
    }
    // English first, then by the languages' own names: Deutsch, Română.
    QCOMPARE(Languages::availableIn(dir.path()),
             QStringList({QStringLiteral("en"), QStringLiteral("de"), QStringLiteral("ro")}));
    // No translations at all (e.g. the CLI): English still exists.
    QCOMPARE(Languages::availableIn(dir.filePath(QStringLiteral("missing"))), QStringList{QStringLiteral("en")});
}

void TestLanguages::nativeNames()
{
    QCOMPARE(Languages::nativeName(QStringLiteral("en")), QStringLiteral("English"));
    QCOMPARE(Languages::nativeName(QStringLiteral("ro")), QStringLiteral("Română"));
    QCOMPARE(Languages::nativeName(QStringLiteral("de")), QStringLiteral("Deutsch"));
    QCOMPARE(Languages::nativeName(QStringLiteral("fr")), QStringLiteral("Français")); // CLDR writes "français"
}

void TestLanguages::resolve()
{
    const QStringList have{QStringLiteral("en"), QStringLiteral("ro"), QStringLiteral("pt_BR")};
    QCOMPARE(Languages::resolve(QStringLiteral("ro"), have), QStringLiteral("ro"));
    QCOMPARE(Languages::resolve(QStringLiteral("ro-RO"), have), QStringLiteral("ro"));
    QCOMPARE(Languages::resolve(QStringLiteral("pt-BR"), have), QStringLiteral("pt_BR"));
    // A language that was removed, or a typo in OBDARYN_LANG: English.
    QCOMPARE(Languages::resolve(QStringLiteral("hu"), have), QStringLiteral("en"));
    QCOMPARE(Languages::resolve(QString(), have), QStringLiteral("en"));
}

void TestLanguages::systemPreferences()
{
    const QStringList have{QStringLiteral("en"), QStringLiteral("ro"), QStringLiteral("de")};
    // The first preferred language Obdaryn has wins, in the user's order.
    QCOMPARE(Languages::firstMatch({QStringLiteral("hu-HU"), QStringLiteral("de-AT"), QStringLiteral("ro-RO")}, have),
             QStringLiteral("de"));
    QCOMPARE(Languages::firstMatch({QStringLiteral("ro-MD")}, have), QStringLiteral("ro"));
    QCOMPARE(Languages::firstMatch({QStringLiteral("ja-JP")}, have), QStringLiteral("en"));
}

void TestLanguages::codeExplanationLayers()
{
    DtcDatabase &db = DtcDatabase::instance();
    // The Romanian layer ships; any dtc_generic_<code>.json is found the same way.
    QVERIFY(db.genericLanguages().contains(QStringLiteral("ro")));
    QCOMPARE(db.brandLanguages(QStringLiteral("hyundai-kia")),
             QStringList({QStringLiteral("en"), QStringLiteral("ro")}));
    QVERIFY(db.brandLanguages(QStringLiteral("no-such-brand")).isEmpty());

    // A new layer: its titles are used for that language only.
    QTemporaryDir dir;
    QVERIFY(dir.isValid());
    QFile f(dir.filePath(QStringLiteral("dtc_generic_xx.json")));
    QVERIFY(f.open(QIODevice::WriteOnly));
    f.write(R"({"codes":{"P0420":{"t":"xx title"}}})");
    f.close();
    QVERIFY(db.loadLayerFile(QStringLiteral("xx"), f.fileName()));
    const DtcInfo xx = db.lookup(QStringLiteral("P0420"), {}, QStringLiteral("xx"));
    QCOMPARE(xx.title, QStringLiteral("xx title"));
    QCOMPARE(xx.language, QStringLiteral("en")); // only the title: the explanation stays English
    QVERIFY(db.lookup(QStringLiteral("P0420"), {}, QStringLiteral("en")).title != QStringLiteral("xx title"));
}

QTEST_GUILESS_MAIN(TestLanguages)
#include "tst_languages.moc"
