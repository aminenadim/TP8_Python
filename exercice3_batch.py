import csv
from contextlib import ExitStack
from datetime import datetime


class BatchError(Exception):
    """Erreur de lecture ou d'écriture du traitement."""


OPERATIONS = {
    "majuscules": str.upper,
    "minuscules": str.lower,
    "inverser": lambda texte: texte[::-1],
    "carre": lambda texte: float(texte) ** 2,
}


class BatchProcessor:
    def __init__(self, chemin_csv, chemin_journal="journal.log"):
        self.chemin_csv = chemin_csv
        self.chemin_journal = chemin_journal
        self.reussites = 0
        self.echecs = 0

    def __enter__(self):
        with ExitStack() as pile:
            try:
                self._journal = pile.enter_context(
                    open(self.chemin_journal, "a", encoding="utf-8")
                )
                self._source = pile.enter_context(
                    open(self.chemin_csv, encoding="utf-8-sig", newline="")
                )
            except OSError as e:
                if hasattr(self, "_journal") and not self._journal.closed:
                    self.journaliser(f"ECHEC d'ouverture : {e}")
                raise BatchError(f"Ouverture impossible : {e}") from e
            self.journaliser(f"DEBUT du traitement de {self.chemin_csv}")
            # Les fichiers restent ouverts : __exit__ les fermera
            self._pile = pile.pop_all()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            if exc_type:
                self.journaliser(
                    f"INTERRUPTION : {exc_type.__name__} : {exc_value}"
                )
            self.journaliser(
                f"FIN : {self.reussites} réussite(s), {self.echecs} échec(s)"
            )
        finally:
            self._pile.close()  # ferme les deux fichiers
        return False

    def journaliser(self, message):
        try:
            self._journal.write(f"[{datetime.now()}] {message}\n")
            self._journal.flush()
        except OSError as e:
            raise BatchError(f"Écriture du journal impossible : {e}") from e

    def _lignes(self):
        try:
            lecteur = csv.reader(self._source, delimiter=";")
            for ligne in lecteur:
                if ligne:  # les lignes vides sont ignorées
                    yield lecteur.line_num, ligne
        except (OSError, UnicodeDecodeError, csv.Error) as e:
            raise BatchError(f"Lecture impossible : {e}") from e

    def traiter(self):
        for numero, ligne in self._lignes():
            self.journaliser(f"Ligne {numero} : début")
            try:
                operation, valeur = ligne
                resultat = OPERATIONS[operation.strip()](valeur.strip())
            except (ValueError, KeyError, OverflowError) as e:
                self.echecs += 1
                self.journaliser(
                    f"Ligne {numero} : erreur {type(e).__name__} : {e}"
                )
                print(f"Ligne {numero} ignorée : {ligne}")
            else:
                self.reussites += 1
                print(f"Ligne {numero} : {resultat}")
                self.journaliser(f"Ligne {numero} : fin")


if __name__ == "__main__":
    try:
        with BatchProcessor("operations.csv") as lot:
            lot.traiter()
    except BatchError as e:
        print("Erreur:", e)
