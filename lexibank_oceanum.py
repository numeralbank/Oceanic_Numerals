import pathlib

from pylexibank import Dataset as BaseDataset

from git import Repo, GitCommandError
from clldutils.misc import slug
from pathlib import Path


from pylexibank import Concept, Language, Lexeme, progressbar
import attr


#@attr.s
#class CustomLexeme(Lexeme):
#    ConceptInSource = attr.ib(default=None)


@attr.s
class CustomLanguage(Language):
    Family = attr.ib(default=None)
    NameInSource = attr.ib(default=None)
    Sources = attr.ib(default=None)

@attr.s
class CustomConcept(Concept):
    Number = attr.ib(default=None)


class Dataset(BaseDataset):
    dir = pathlib.Path(__file__).parent
    id = "oceanum"
    concept_class = CustomConcept
    #lexeme_class = CustomLexeme
    language_class = CustomLanguage

    def cmd_makecldf(self, args):
        #args.writer.add_sources()
        #args.log.info("added sources")
        
        concepts = {}
        for concept in self.concepts:
            idx = concept["NUMBER"]+"_"+slug(concept["GLOSS"])
            concepts[concept["GLOSS"]] = idx
            args.writer.add_concept(
                ID = idx,
                Name = concept["GLOSS"],
                Concepticon_ID = concept["CONCEPTICON_ID"],
                Concepticon_Gloss = concept["CONCEPTICON_GLOSS"],
            )
        args.log.info("added concepts")

        print(concepts)


        languages = args.writer.add_languages(lookup_factory="NameInSource")
        args.log.info("added languages")
        errors = set()

        #print(languages)
        
        for row in self.raw_dir.read_csv("data.tsv", delimiter="\t", dicts=True):
            if row["Concept"] and row["Value"]:
                if row["Language"] not in languages:
                    errors.add(("language", row["Language"]))
                elif row["Concept"] not in concepts:
                    errors.add(("concept", row["Concept"]))
                else: 
                    args.writer.add_forms_from_value(
                        Language_ID = languages[row["Language"]], 
                        Parameter_ID = concepts[row["Concept"]], 
                        Value = row["Value"],
                        Source = ""
                    )
        for k, v in errors:
            print(k, v)


