// SPDX-License-Identifier: GPL-3.0-or-later
//
// Plain-language explanations for trouble codes: generic and per brand.

#pragma once

#include <QHash>
#include <QJsonObject>
#include <QList>
#include <QPair>
#include <QString>
#include <QStringList>

namespace obdaryn {

/// Everything Obdaryn knows about one code.
struct DtcInfo {
    QString code;
    bool known = false;          ///< false: no entry, only the generic system name
    bool manufacturerSpecific = false;
    QString title;               ///< e.g. "Catalyst System Efficiency Below Threshold Bank 1"
    QString description;         ///< what the car checks and what the code means
    QString system;              ///< translated subsystem, always filled
    QList<QPair<QString, QString>> causes; ///< (likelihood "high"/"medium"/"low", text)
    QStringList symptoms;
    bool turnsOnMil = false;     ///< usually lights the check-engine lamp
    bool emissionsRelevant = false; ///< matters for the emissions test / ITP
    bool needsDriveCycle = false;   ///< a drive cycle is needed to confirm a repair
    bool limpModePossible = false;
    bool warningLamp = false;    ///< lights a module's own warning lamp (ABS, airbag, ...)
    QString repairDifficulty;    ///< "easy" / "medium" / "hard" (may be empty)
    bool diyPossible = false;
    int costMinEur = 0, costMaxEur = 0; ///< rough repair cost range, 0 = unknown
    QStringList related;

    // Where the text comes from.
    QString source;              ///< "generic" (obdex) or a brand pack id, e.g. "hyundai-kia"
    QString sourceLabel;         ///< "obdex" / "Obdaryn Hyundai/Kia pack"
    QString language;            ///< language of title/description ("en", "ro", ...)
    QString confidence;          ///< brand packs: "official" or "two-sources"
    QString module;              ///< brand packs: module category the code belongs to
    QStringList references;      ///< brand packs: public sources for the meaning
    QList<bool> referenceOfficial; ///< same order as references: true for a Hyundai/Kia (OEM) document
    QString brandName;           ///< brand packs: "Hyundai/Kia"
};

/**
 * @brief Looks up code descriptions.
 *
 * Two layers:
 *  - Generic codes from the obdex database (CC0-1.0, independently written,
 *    not SAE J2012 text), compiled in from data/dtc_generic.json, with one
 *    translation layer per language (data/dtc_generic_<code>.json, e.g.
 *    dtc_generic_ro.json). A layer may hold only titles for some codes and the
 *    full explanation for others; whatever it lacks stays in English.
 *  - Brand packs (data/dtc/brands/<brand>.json), keyed by the vehicle-profile
 *    id (e.g. "hyundai-kia"). They describe manufacturer-specific codes such as
 *    C1611 or B1650 in English, written for Obdaryn from public sources that
 *    each entry lists. Each translation is a separate file next to the pack,
 *    <brand>_<language>.json (e.g. vag_ro.json), with the same keys. Keys are "C1604" or, when the meaning
 *    differs per module, "C1604@steering". A brand entry is used when the code is
 *    manufacturer-specific, when the generic layer doesn't know it, or when
 *    the entry says "override": true.
 */
class DtcDatabase
{
public:
    static DtcDatabase &instance();

    /// @param brand    vehicle-profile id of the car ("hyundai-kia"), or empty
    /// @param language a UI language code ("en", "ro"...); text the data does
    ///                 not have in that language falls back to English
    /// @param module   category of the module that reported the code ("abs",
    ///                 "steering", ...), or empty when unknown. Manufacturer codes
    ///                 can mean different things in different modules (Hyundai
    ///                 C1604 is an ABS hardware fault but an MDPS over-discharge),
    ///                 so a brand entry for another module is never used.
    DtcInfo lookup(const QString &code, const QString &brand = {}, const QString &language = {},
                   const QString &module = {}) const;
    int size() const { return int(m_codes.size()); }
    /// Number of codes a brand pack describes (0 if there is none).
    int brandSize(const QString &brand) const { return int(m_brands.value(brand).codes.size()); }
    /// Languages a brand pack has text in ("en" first, then the others), for
    /// the supported-cars help.
    QStringList brandLanguages(const QString &brand) const;
    /// Languages with a translation layer over the generic codes ("ro"...).
    QStringList genericLanguages() const { return m_layers.keys(); }
    /// Credit line for the About screen.
    QString attribution() const { return m_attribution; }

    /// Loads an additional generic JSON file (same structure); later files win. Used by tests.
    bool loadFile(const QString &path);
    /// Loads a brand pack file (facts and English text). Used at start-up and by tests.
    bool loadBrandFile(const QString &path);
    /// Loads a brand pack's translation into `language` (<brand>_<language>.json).
    /// Used at start-up and by tests.
    bool loadBrandTranslation(const QString &brand, const QString &language, const QString &path);
    /// Loads a translation layer over the generic codes for `language`
    /// (same structure as dtc_generic_ro.json). Used at start-up and by tests.
    bool loadLayerFile(const QString &language, const QString &path);

private:
    DtcDatabase();
    void fillFrom(DtcInfo &info, const QJsonObject &e) const;
    /// Normalised key of a brand entry: "C1604" or "C1604@steering".
    static QString brandKey(const QString &key);
    /// True when a translated entry can replace the English one in full.
    static bool isCompleteTranslation(const QJsonObject &translated, const QJsonObject &english);

    struct BrandPack {
        QString label;
        QString brandName;
        QJsonObject codes; ///< key → facts and English text
    };
    /// One translation of a brand pack.
    struct BrandText {
        QString label;     ///< the pack's name in that language
        QJsonObject codes; ///< key → t, d, c, s in that language
    };
    QJsonObject m_codes;
    /// Translation layers over the generic codes, by language: "ro" → codes
    /// (a title for each, sometimes the full text).
    QHash<QString, QJsonObject> m_layers;
    QHash<QString, BrandPack> m_brands;
    /// Brand translations: brand → language → text.
    QHash<QString, QHash<QString, BrandText>> m_brandTexts;
    QString m_attribution;
};

} // namespace obdaryn
