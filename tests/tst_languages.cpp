// SPDX-License-Identifier: GPL-3.0-or-later
//
// The UI languages are found at runtime from the embedded translations, so
// adding one needs no code change. These tests pin how they are found, named
// and matched to the system's preferences.

#include "i18n/Languages.h"
#include "obd/DtcDatabase.h"
#include "vehicles/ModuleCatalog.h"

#include <QDir>
#include <QFile>
#include <QJsonDocument>
#include <QJsonObject>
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
    void brandTranslationFiles();
    void everyShippedTranslationIsUsed();
    void vehicleNotesFiles();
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

void TestLanguages::brandTranslationFiles()
{
    DtcDatabase &db = DtcDatabase::instance();
    // A pack and its translation are separate files: <brand>.json and <brand>_<code>.json.
    QTemporaryDir dir;
    QVERIFY(dir.isValid());
    auto write = [&dir](const char *name, const char *json) {
        QFile f(dir.filePath(QString::fromLatin1(name)));
        if (!f.open(QIODevice::WriteOnly))
            return QString();
        f.write(json);
        return f.fileName();
    };
    const QString pack = write("testbrand.json", R"({"brand":"testbrand","label":"Test pack","brandName":"Test","codes":{
        "P1000":{"module":"engine","confidence":"official","src":[{"u":"https://example.org","o":true}],"f":[],
                 "t":"English title","d":"English text","c":[["high","Cause"]],"s":["Symptom"]},
        "C1604@steering":{"module":"steering","confidence":"official","src":[{"u":"https://example.org","o":true}],"f":[],
                 "t":"Steering title","d":"Steering text","c":[["high","Cause"],["low","Other"]]}}})");
    const QString xx = write("testbrand_xx.json", R"({"label":"xx pack","codes":{
        "P1000":{"t":"xx title","d":"xx text","c":[["high","xx cause"]],"s":["xx symptom"],"from":"00000000"},
        "c1604@steering":{"t":"xx steering","d":"xx text","c":[["high","only one of two causes"]]}}})");
    QVERIFY(db.loadBrandFile(pack));
    QVERIFY(db.loadBrandTranslation(QStringLiteral("testbrand"), QStringLiteral("xx"), xx));
    QCOMPARE(db.brandLanguages(QStringLiteral("testbrand")), QStringList({QStringLiteral("en"), QStringLiteral("xx")}));

    const DtcInfo en = db.lookup(QStringLiteral("P1000"), QStringLiteral("testbrand"), QStringLiteral("en"));
    QCOMPARE(en.title, QStringLiteral("English title"));
    QCOMPARE(en.language, QStringLiteral("en"));
    QCOMPARE(en.sourceLabel, QStringLiteral("Test pack"));

    const DtcInfo t = db.lookup(QStringLiteral("P1000"), QStringLiteral("testbrand"), QStringLiteral("xx"));
    QCOMPARE(t.title, QStringLiteral("xx title"));
    QCOMPARE(t.symptoms, QStringList{QStringLiteral("xx symptom")});
    QCOMPARE(t.language, QStringLiteral("xx"));
    QCOMPARE(t.sourceLabel, QStringLiteral("xx pack"));
    QCOMPARE(t.module, QStringLiteral("engine")); // facts still come from the pack

    // A translation that misses a cause is not used: the whole entry stays English.
    const DtcInfo half = db.lookup(QStringLiteral("C1604"), QStringLiteral("testbrand"), QStringLiteral("xx"),
                                   QStringLiteral("steering"));
    QCOMPARE(half.title, QStringLiteral("Steering title"));
    QCOMPARE(half.language, QStringLiteral("en"));
    QCOMPARE(half.causes.size(), 2);

    // A language with no file for this brand falls back to English.
    QCOMPARE(db.lookup(QStringLiteral("P1000"), QStringLiteral("testbrand"), QStringLiteral("yy")).language,
             QStringLiteral("en"));

    // The shipped Romanian files are found next to their packs.
    const DtcInfo ro = db.lookup(QStringLiteral("P1510"), QStringLiteral("suzuki"), QStringLiteral("ro"));
    QCOMPARE(ro.language, QStringLiteral("ro"));
    QCOMPARE(ro.sourceLabel, QStringLiteral("pachetul Obdaryn pentru Suzuki"));
}

void TestLanguages::everyShippedTranslationIsUsed()
{
    // Every entry of every shipped <brand>_<code>.json reaches the user in that
    // language: a key that matches no English entry, or an entry the app
    // considers incomplete, fails here.
    DtcDatabase &db = DtcDatabase::instance();
    const QDir brands(QStringLiteral(":/obdaryn/data/dtc/brands"));
    int checked = 0;
    for (const QString &name : brands.entryList({QStringLiteral("*_*.json")}, QDir::Files)) {
        const QString stem = name.chopped(5);
        const QString brand = stem.section(QLatin1Char('_'), 0, 0);
        const QString language = stem.section(QLatin1Char('_'), 1);
        QFile f(brands.filePath(name));
        QVERIFY(f.open(QIODevice::ReadOnly));
        const QJsonObject codes = QJsonDocument::fromJson(f.readAll()).object().value(QStringLiteral("codes")).toObject();
        QVERIFY2(!codes.isEmpty(), qPrintable(name));
        for (auto it = codes.begin(); it != codes.end(); ++it) {
            const QString code = it.key().section(QLatin1Char('@'), 0, 0);
            QString module = it.key().section(QLatin1Char('@'), 1);
            if (module.isEmpty()) // keyed by code only: ask for the module the English entry names
                module = db.lookup(code, brand, QStringLiteral("en")).module;
            const DtcInfo info = db.lookup(code, brand, language, module);
            const QString where = name + QLatin1Char(' ') + it.key();
            QVERIFY2(info.language == language, qPrintable(where));
            QVERIFY2(info.title == it.value().toObject().value(QStringLiteral("t")).toString(), qPrintable(where));
            ++checked;
        }
    }
    QVERIFY(checked >= 484); // the Romanian files alone
}

void TestLanguages::vehicleNotesFiles()
{
    // <id>_<code>.json next to a profile holds its notes in that language, and is not a profile itself.
    for (const VehicleProfile &p : ModuleCatalog::profiles()) {
        QVERIFY2(!p.id.contains(QLatin1Char('_')), qPrintable(p.id));
        QVERIFY2(!p.notes.isEmpty(), qPrintable(p.id));
        QVERIFY2(!p.notesFor(QStringLiteral("ro")).isEmpty() && p.notesFor(QStringLiteral("ro")) != p.notes,
                 qPrintable(p.id));
        QCOMPARE(p.notesFor(QStringLiteral("yy")), p.notes);
    }
}

QTEST_GUILESS_MAIN(TestLanguages)
#include "tst_languages.moc"
