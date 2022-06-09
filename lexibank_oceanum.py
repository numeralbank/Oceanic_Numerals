import pathlib

from pylexibank import Dataset as BaseDataset

from git import Repo, GitCommandError
from clldutils.misc import slug
from pathlib import Path


from pylexibank import Concept, Language, Lexeme, progressbar
import attr


#@attr.s
#class CustomConcept(Concept):
#    Number = attr.ib(default=None)
#
#
#@attr.s
#class CustomLexeme(Lexeme):
#    ConceptInSource = attr.ib(default=None)


class Dataset(BaseDataset):
    dir = pathlib.Path(__file__).parent
    id = "oceanum"
    #concept_class = CustomConcept
    #lexeme_class = CustomLexeme
    #language_class = CustomLanguage

    def cmd_download(self, args):
        for dataset in self.etc_dir.read_csv(
                "datasets.tsv", 
                delimiter="\t",
                dicts=True):
            if self.raw_dir.joinpath(
                    dataset["ID"], "cldf", "cldf-metadata.json").exists():
                args.log.info("skipping {0}".format(dataset["ID"]))
            else:
                args.log.info("cloning {0} to raw/{0}".format(dataset["ID"]))
                repo = Repo.clone_from(
                        "https://github.com/"+
                        dataset["Organisation"]+"/"+
                        dataset["Repository"]+'.git',
                        self.raw_dir / dataset["ID"])
        

    def cmd_makecldf(self, args):

        args.log.info("not implemented")







