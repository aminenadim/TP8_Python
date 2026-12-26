import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from datetime import datetime
from threading import Lock


class LoggerMixin:
    """Ajoute automatiquement l'horodatage aux messages."""

    _verrou = Lock()  # évite que les threads mélangent leurs lignes

    def journaliser(self, message, fichier=None):
        ligne = f"[{datetime.now()}] {message}"
        with self._verrou:
            print(ligne)
            if fichier is not None:
                fichier.write(ligne + "\n")


class ConnectionManager(LoggerMixin):
    def __init__(self, service_name, log=None):
        self.service_name = service_name
        self.log = log
        self.connecte = False

    def __enter__(self):
        self.connecte = True
        self.journaliser(f"Connexion à {self.service_name} établie.", self.log)
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.connecte = False
        if exc_type:
            self.journaliser(
                f"Erreur détectée : {exc_type.__name__} — {exc_value}",
                self.log,
            )
        self.journaliser(f"Déconnexion de {self.service_name}.", self.log)
        return False  # l'exception continue de se propager


def tache_simple():
    with ExitStack() as stack:
        log = stack.enter_context(open("log.txt", "a", encoding="utf-8"))
        conn = stack.enter_context(ConnectionManager("Serveur X", log))
        conn.journaliser(f"Tâche effectuée sur {conn.service_name}", log)


def tache_avec_erreur():
    try:
        with ExitStack() as stack:
            log = stack.enter_context(open("log.txt", "a", encoding="utf-8"))
            conn = stack.enter_context(ConnectionManager("Base Y", log))
            raise RuntimeError("Erreur de traitement")
    except RuntimeError:
        print("Connexion active ?", conn.connecte)
        print("Journal fermé ?", log.closed)


def traiter(service, log):
    with ConnectionManager(service, log) as conn:
        time.sleep(0.2)  # simule un traitement réseau
        conn.journaliser(f"Tâche effectuée sur {service}", log)


def taches_paralleles(services):
    with open("log.txt", "a", encoding="utf-8") as log:
        with ThreadPoolExecutor(max_workers=len(services)) as executeur:
            # list() fait remonter les éventuelles exceptions des threads
            list(executeur.map(lambda s: traiter(s, log), services))


if __name__ == "__main__":
    print("--- Tâche simple ---")
    tache_simple()
    print("\n--- Simulation d'erreur ---")
    tache_avec_erreur()
    print("\n--- Connexions parallèles ---")
    taches_paralleles(["API A", "API B", "API C"])
