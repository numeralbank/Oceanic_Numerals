import pathlib

import attr
from clldutils.misc import slug
from pylexibank import Dataset as BaseDataset
from pylexibank import Language
import pycldf


@attr.s
class CustomLanguage(Language):
    NameInSource = attr.ib(default=None)


class Dataset(BaseDataset):
    dir = pathlib.Path(__file__).parent
    id = "oceanum"
    language_class = CustomLanguage

    def cmd_download(self, args):
        pycldf.Dataset.from_metadata(
            "https://raw.githubusercontent.com/numeralbank/barlowpacific/v1.3.1/cldf/cldf-metadata.json"
        ).copy(self.raw_dir / "barlowpacific")
        pycldf.Dataset.from_metadata(
            "https://raw.githubusercontent.com/lexibank/abvd/master/cldf/cldf-metadata.json"
        ).copy(self.raw_dir / "abvd")
        pycldf.Dataset.from_metadata(
            "https://raw.githubusercontent.com/lexibank/vanuatuvoices/master/cldf/cldf-metadata.json"
        ).copy(self.raw_dir / "vanuatuvoices")
        pycldf.Dataset.from_metadata(
            "https://raw.githubusercontent.com/numeralbank/numerals/master/cldf/cldf-metadata.json"
        ).copy(self.raw_dir / "channumerals")

    def cmd_makecldf(self, args):
        glottolog = args.glottolog.api.cached_languoids
        errors = set()
        languages = args.writer.add_languages(lookup_factory="NameInSource")
        args.writer.add_sources()
        datasets = {
            "barlowpacific": self.raw_dir / "barlowpacific/",
            "abvd": self.raw_dir / "abvd",
            "vanuatuvoices": self.raw_dir / "vanuatuvoices",
            "channumerals": self.raw_dir / "channumerals"
        }

        # For looking up concepts from external datasets:
        concepts_foreign = args.writer.add_concepts(
            id_factory=lambda c: c.id.split('-')[-1] + '_' + slug(c.gloss),
            lookup_factory="Concepticon_ID"
        )

        # For looking up concepts specifically in Enock's list:
        concepts = args.writer.add_concepts(
            id_factory=lambda c: c.id.split('-')[-1] + '_' + slug(c.gloss),
            lookup_factory="Name"
        )

        # Add Enock's data from raw/:
        for row in self.raw_dir.read_csv("numerals_OceanicTopUP.csv", dicts=True):
            if row["Concept"] and row["Value"]:
                if row["Language"] not in languages:
                    errors.add(("language", row["Language"]))
                elif row["Concept"] not in concepts:
                    errors.add(("concept", row["Concept"]))
                else:
                    args.writer.add_forms_from_value(
                        Language_ID=languages[row["Language"]],
                        Parameter_ID=concepts[row["Concept"]],
                        Value=row["Value"],
                        Source=row["Source"] if row["Source"] in args.writer.cldf.sources else "",
                    )

        # Aggregate all other datasets:
        for dataset, path in datasets.items():
            langs = []
            ds = pycldf.Dataset.from_metadata(self.raw_dir / dataset / "cldf-metadata.json")

            for language in ds.objects("LanguageTable"):
                if not language.data["Glottocode"]:
                    continue

                try:
                    if glottolog["ocea1241"] not in glottolog[language.data["Glottocode"]].ancestors:
                        continue
                except KeyError:
                    args.log.warning(f"{language.data}")

                args.writer.add_language(
                    ID=f"{dataset}-{language.data['ID']}",
                    Glottocode=language.data["Glottocode"],
                )

                langs.append(f"{dataset}-{language.data['ID']}")

            for form in ds.objects("FormTable"):
                if form.parameter.cldf.concepticonReference not in concepts_foreign:
                    continue

                if f"{dataset}-{form.data['Language_ID']}" not in langs:
                    continue

                try:
                    args.writer.add_forms_from_value(
                        Value=form.data["Value"],
                        Language_ID=f"{dataset}-{form.data['Language_ID']}",
                        Parameter_ID=concepts_foreign[form.parameter.cldf.concepticonReference],
                        Source=""
                    )
                except KeyError:
                    args.log.warning(f"{form.data['Parameter_ID']} is missing in concepts.")

        for k, v in errors:
            print(k, v)
