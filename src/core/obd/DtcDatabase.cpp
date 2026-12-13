// SPDX-License-Identifier: GPL-3.0-or-later

#include "obd/DtcDatabase.h"

#include "obd/Dtc.h"
#include "vehicles/ModuleCatalog.h"

#include <QDir>
#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>

namespace obdaryn {

DtcDatabase &DtcDatabase::instance()
{
    static DtcDatabase db;
    return db;
}

DtcDatabase::DtcDatabase()
{
    // Parsed once, on first use (≈ 10 k entries, a few hundred ms at most).
    loadFile(QStringLiteral(":/obdaryn/data/dtc_generic.json"));
    // Translation layers: dtc_generic_<language>.json, one per language.
    const QDir data(QStringLiteral(":/obdaryn/data"));
    const QString layerPrefix = QStringLiteral("dtc_generic_");
    for (const QString &name : data.entryList({layerPrefix + QStringLiteral("*.json")}, QDir::Files))
        loadLayerFile(name.mid(layerPrefix.size()).chopped(5), data.filePath(name)); // drop ".json"
    // Brand packs: <brand>.json (facts and English text), and one translation
    // per language next to it, <brand>_<language>.json. Brand ids never contain
    // "_", so the first one separates the language ("pt_BR" keeps its own).
    const QDir brands(QStringLiteral(":/obdaryn/data/dtc/brands"));
    for (const QString &name : brands.entryList({QStringLiteral("*.json")}, QDir::Files)) {
        const QString stem = name.chopped(5); // drop ".json"
        const qsizetype sep = stem.indexOf(QLatin1Char('_'));
        if (sep < 0)
            loadBrandFile(brands.filePath(name));
        else
            loadBrandTranslation(stem.left(sep), stem.mid(sep + 1), brands.filePath(name));
    }
}

QString DtcDatabase::brandKey(const QString &key)
{
    // "c1604@steering" -> "C1604@steering": upper-case the code, keep the module as written.
    const qsizetype at = key.indexOf(QLatin1Char('@'));
    return at < 0 ? key.toUpper() : key.left(at).toUpper() + key.mid(at);
}

bool DtcDatabase::loadFile(const QString &path)
{
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly))
        return false;
    const QJsonObject root = QJsonDocument::fromJson(file.readAll()).object();
    const QJsonObject codes = root.value(QStringLiteral("codes")).toObject();
    for (auto it = codes.begin(); it != codes.end(); ++it)
        m_codes.insert(it.key(), it.value());

    const QJsonObject source = root.value(QStringLiteral("source")).toObject();
    if (!source.isEmpty()) {
        m_attribution = QStringLiteral("%1 (%2), %3")
                            .arg(source.value(QStringLiteral("name")).toString(),
                                 source.value(QStringLiteral("url")).toString(),
                                 source.value(QStringLiteral("license")).toString());
    }
    return !codes.isEmpty();
}

bool DtcDatabase::loadLayerFile(const QString &language, const QString &path)
{
    QFile file(path);
    if (language.isEmpty() || !file.open(QIODevice::ReadOnly))
        return false;
    const QJsonObject codes = QJsonDocument::fromJson(file.readAll()).object().value(QStringLiteral("codes")).toObject();
    if (codes.isEmpty())
        return false;
    m_layers.insert(language, codes);
    return true;
}

QStringList DtcDatabase::brandLanguages(const QString &brand) const
{
    if (!m_brands.contains(brand))
        return {};
    QStringList others = m_brandTexts.value(brand).keys();
    others.sort();
    return QStringList{QStringLiteral("en")} + others;
}

bool DtcDatabase::loadBrandFile(const QString &path)
{
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly))
        return false;
    const QJsonObject root = QJsonDocument::fromJson(file.readAll()).object();
    const QString brand = root.value(QStringLiteral("brand")).toString();
    if (brand.isEmpty())
        return false;
    BrandPack &pack = m_brands[brand];
    pack.label = root.value(QStringLiteral("label")).toString();
    pack.brandName = root.value(QStringLiteral("brandName")).toString();
    // Each entry holds the facts (module, sources, flags) and the English text (t, d, c, s).
    const QJsonObject codes = root.value(QStringLiteral("codes")).toObject();
    for (auto it = codes.begin(); it != codes.end(); ++it)
        pack.codes.insert(brandKey(it.key()), it.value());
    return !codes.isEmpty();
}

bool DtcDatabase::loadBrandTranslation(const QString &brand, const QString &language, const QString &path)
{
    QFile file(path);
    if (brand.isEmpty() || language.isEmpty() || !file.open(QIODevice::ReadOnly))
        return false;
    const QJsonObject root = QJsonDocument::fromJson(file.readAll()).object();
    BrandText &text = m_brandTexts[brand][language];
    text.label = root.value(QStringLiteral("label")).toString();
    const QJsonObject codes = root.value(QStringLiteral("codes")).toObject();
    for (auto it = codes.begin(); it != codes.end(); ++it)
        text.codes.insert(brandKey(it.key()), it.value());
    return !codes.isEmpty();
}

bool DtcDatabase::isCompleteTranslation(const QJsonObject &translated, const QJsonObject &english)
{
    // Title and description, and one translation for every English cause and
    // symptom (tools/check_brand_pack.py reports entries that miss any).
    auto count = [](const QJsonObject &o, const char *key) { return o.value(QLatin1String(key)).toArray().size(); };
    return !translated.value(QStringLiteral("t")).toString().isEmpty()
        && !translated.value(QStringLiteral("d")).toString().isEmpty()
        && count(translated, "c") == count(english, "c")
        && count(translated, "s") == count(english, "s");
}

void DtcDatabase::fillFrom(DtcInfo &info, const QJsonObject &e) const
{
    info.known = true;
    info.title = e.value(QStringLiteral("t")).toString();
    info.description = e.value(QStringLiteral("d")).toString();
    info.causes.clear();
    for (const QJsonValue &c : e.value(QStringLiteral("c")).toArray()) {
        const QJsonArray pair = c.toArray();
        if (pair.size() == 2)
            info.causes.append({pair[0].toString(), pair[1].toString()});
    }
    info.symptoms.clear();
    for (const QJsonValue &s : e.value(QStringLiteral("s")).toArray())
        info.symptoms << s.toString();
}

DtcInfo DtcDatabase::lookup(const QString &rawCode, const QString &brand, const QString &language,
                            const QString &module) const
{
    DtcInfo info;
    info.code = rawCode.trimmed().toUpper();
    info.system = DtcCodec::systemName(info.code);
    info.manufacturerSpecific = DtcCodec::isManufacturerSpecific(info.code);

    const QJsonObject generic = m_codes.value(info.code).toObject();
    QJsonObject brandEntry;
    QString brandEntryKey; // the key the entry was found under, to find its translation
    if (!brand.isEmpty()) {
        const QJsonObject &codes = m_brands.value(brand).codes;
        if (!module.isEmpty()) {
            brandEntryKey = info.code + QLatin1Char('@') + module;
            brandEntry = codes.value(brandEntryKey).toObject();
        }
        if (brandEntry.isEmpty()) {
            brandEntryKey = info.code;
            brandEntry = codes.value(info.code).toObject();
            // Wrong module: better no brand text than a confidently wrong meaning.
            if (!module.isEmpty() && brandEntry.value(QStringLiteral("module")).toString() != module)
                brandEntry = QJsonObject();
        }
    }

    const bool useBrand = !brandEntry.isEmpty()
        && (info.manufacturerSpecific || generic.isEmpty()
            || brandEntry.value(QStringLiteral("override")).toBool());

    if (useBrand) {
        // Text in the requested language when its translation file has the
        // whole entry, else English (no half-English mix).
        fillFrom(info, brandEntry);
        info.language = QStringLiteral("en");
        const BrandText text = m_brandTexts.value(brand).value(language);
        const QJsonObject translated = text.codes.value(brandEntryKey).toObject();
        if (isCompleteTranslation(translated, brandEntry)) {
            fillFrom(info, translated);
            info.language = language;
        }
        info.source = brand;
        const BrandPack pack = m_brands.value(brand);
        info.sourceLabel = text.label.isEmpty() ? pack.label : text.label;
        info.confidence = brandEntry.value(QStringLiteral("confidence")).toString();
        info.module = brandEntry.value(QStringLiteral("module")).toString();
        // The brand knows which module the code belongs to: name it ("Airbag (SRS)").
        if (!info.module.isEmpty())
            info.system = ModuleCatalog::categoryName(info.module);
        info.brandName = pack.brandName;
        for (const QJsonValue &v : brandEntry.value(QStringLiteral("src")).toArray()) {
            // {"u": url, "o": true} (official) or a plain URL string.
            const QJsonObject ref = v.toObject();
            info.references << (ref.isEmpty() ? v.toString() : ref.value(QStringLiteral("u")).toString());
            info.referenceOfficial << ref.value(QStringLiteral("o")).toBool();
        }
        const QJsonArray flags = brandEntry.value(QStringLiteral("f")).toArray();
        info.turnsOnMil = flags.contains(QStringLiteral("mil"));
        info.emissionsRelevant = flags.contains(QStringLiteral("emissions"));
        info.limpModePossible = flags.contains(QStringLiteral("limp_mode"));
        info.warningLamp = flags.contains(QStringLiteral("warning_lamp"));
        return info;
    }

    if (generic.isEmpty())
        return info;

    fillFrom(info, generic);
    info.language = QStringLiteral("en");
    if (const auto layer = m_layers.constFind(language); layer != m_layers.cend()) {
        // The translated title where the layer has one; the full text only
        // where the whole explanation has been translated (no half-English mix).
        const QJsonObject layered = layer->value(info.code).toObject();
        if (layered.contains(QStringLiteral("d"))) {
            fillFrom(info, layered);
            info.language = language;
        } else if (layered.contains(QStringLiteral("t"))) {
            info.title = layered.value(QStringLiteral("t")).toString();
        }
    }
    info.source = QStringLiteral("generic");
    info.sourceLabel = QStringLiteral("obdex");

    const QJsonArray flags = generic.value(QStringLiteral("f")).toArray();
    info.turnsOnMil = flags.contains(QStringLiteral("mil"));
    info.emissionsRelevant = flags.contains(QStringLiteral("emissions"));
    info.needsDriveCycle = flags.contains(QStringLiteral("drive_cycle"));
    info.limpModePossible = flags.contains(QStringLiteral("limp_mode"));

    const QJsonObject r = generic.value(QStringLiteral("r")).toObject();
    info.repairDifficulty = r.value(QStringLiteral("difficulty")).toString();
    info.diyPossible = r.value(QStringLiteral("diy")).toBool();
    const QJsonArray eur = r.value(QStringLiteral("eur")).toArray();
    if (eur.size() == 2) {
        info.costMinEur = eur[0].toInt();
        info.costMaxEur = eur[1].toInt();
    }
    for (const QJsonValue &rel : generic.value(QStringLiteral("rel")).toArray())
        info.related << rel.toString();
    return info;
}

} // namespace obdaryn
