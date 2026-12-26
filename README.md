# TP8 Python : gestionnaires de contexte

## Exercice 1 : ressources temporaires
`exercice1_contextes.py` : `__enter__`/`__exit__`, `contextmanager`, `ExitStack`, base SQLite et reprise sur exception.

## Exercice 2 : connexions
`exercice2_connexions.py` : `ConnectionManager`, journal horodaté, simulation d'erreur et connexions parallèles.

## Exercice 3 : traitement par lot
- `exercice3_batch.py` : classe `BatchProcessor`
- `operations.csv` : exemple d'opérations (`opération;valeur`)

## Exécution
```bash
python exercice1_contextes.py
python exercice2_connexions.py
python exercice3_batch.py
```
