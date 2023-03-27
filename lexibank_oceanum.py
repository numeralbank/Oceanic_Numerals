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
        errors = set()
        concepts = {}
        languages = args.writer.add_languages(lookup_factory="NameInSource")
        args.writer.add_sources()
        datasets = {
            "barlowpacific": self.raw_dir / "barlowpacific/",
            "abvd": self.raw_dir / "abvd",
            "vanuatuvoices": self.raw_dir / "vanuatuvoices",
            "channumerals": self.raw_dir / "channumerals"
        }

        for concept in self.concepts:
            idx = concept["NUMBER"] + "_" + slug(concept["GLOSS"])
            concepts[concept["GLOSS"]] = idx
            args.writer.add_concept(
                ID=idx,
                Name=concept["GLOSS"],
                Concepticon_ID=concept["CONCEPTICON_ID"],
                Concepticon_Gloss=concept["CONCEPTICON_GLOSS"],
            )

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

        for dataset, path in datasets.items():
            ds = pycldf.Dataset.from_metadata(self.raw_dir / dataset / "cldf-metadata.json")

            for l in ds.objects("LanguageTable"):
                args.writer.add_language(
                    ID=f"{dataset}-{l.data['ID']}",
                    Glottocode=l.data["Glottocode"],
                )

            for f in ds.objects("FormTable"):
                try:
                    args.writer.add_forms_from_value(
                        Value=f.data["Value"],
                        Language_ID=f"{dataset}-{f.data['Language_ID']}",
                        Parameter_ID=concepts[f.data["Parameter_ID"]],
                        Source=""
                    )
                except KeyError:
                    pass
                    #args.log.warning(f"{f.data['Parameter_ID']} is missing in concepts.")

        for k, v in errors:
            print(k, v)
