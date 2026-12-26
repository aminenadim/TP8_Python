import logging
import sqlite3
from contextlib import ExitStack, contextmanager
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")


# Partie 1 : __enter__ et __exit__
class TempFileWriter:
    def __init__(self, chemin="temp.txt"):
        self.filepath = Path(chemin)

    def __enter__(self):
        self.f = self.filepath.open("w", encoding="utf-8")
        logging.info("Ouverture de %s", self.filepath)
        return self.f

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.f.close()
        self.filepath.unlink(missing_ok=True)
        logging.info("Fermeture et suppression de %s", self.filepath)
        return False  # ne masque pas les exceptions


# Partie 2 : contextlib.contextmanager
@contextmanager
def temp_file(chemin="temp.txt"):
    path = Path(chemin)
    f = path.open("w", encoding="utf-8")
    logging.info("Ouverture de %s", path)
    try:
        yield f
    finally:
        f.close()
        path.unlink(missing_ok=True)
        logging.info("Fermeture et suppression de %s", path)


# Partie 3 : ExitStack
def ecrire_plusieurs(chemins):
    with ExitStack() as stack:
        files = [stack.enter_context(open(p, "w", encoding="utf-8"))
                 for p in chemins]
        for f in files:
            f.write("test\n")
    return files


# Extension : connexion à une base de données
@contextmanager
def connexion_bd(chemin=":memory:"):
    connexion = sqlite3.connect(chemin)
    logging.info("Connexion ouverte")
    try:
        yield connexion
        connexion.commit()
    except Exception:
        connexion.rollback()
        logging.error("Erreur : transaction annulée")
        raise
    finally:
        connexion.close()
        logging.info("Connexion fermée")


# Extension : reprise après une exception
@contextmanager
def reprise(*exceptions):
    try:
        yield
    except exceptions as e:
        logging.warning("Erreur ignorée, le programme continue : %s", e)


if __name__ == "__main__":
    with TempFileWriter() as f:
        f.write("Contenu temporaire\n")

    with temp_file() as f:
        f.write("Autre test\n")

    files = ecrire_plusieurs(["a.txt", "b.txt", "c.txt"])
    print("Tous fermés :", all(f.closed for f in files))

    with connexion_bd() as bd:
        bd.execute("CREATE TABLE notes (texte TEXT)")
        bd.execute("INSERT INTO notes VALUES (?)", ("bonjour",))
        print(bd.execute("SELECT texte FROM notes").fetchall())

    with reprise(ValueError):
        with temp_file() as f:
            raise ValueError("problème simulé")

    print("temp.txt existe encore ?", Path("temp.txt").exists())
