import duckdb

try:
    from src.config.settings import DB_CONFIG, POSTGRES_DB_ALIAS
except ModuleNotFoundError:
    from config.settings import DB_CONFIG, POSTGRES_DB_ALIAS


def create_duckdb_connection():
    """
    Crée une connexion DuckDB et charge l'extension PostgreSQL.

    L'extension doit avoir été installée au préalable avec :

        INSTALL postgres;

    Une fois installée, seul LOAD est nécessaire.
    """

    connection = duckdb.connect()

    connection.execute("LOAD postgres;")

    connection_string = (
        f"host={DB_CONFIG['host']} "
        f"port={DB_CONFIG['port']} "
        f"dbname={DB_CONFIG['dbname']} "
        f"user={DB_CONFIG['user']} "
        f"password={DB_CONFIG['password']}"
    )

    connection.execute(
        f"""
        ATTACH '{connection_string}'
        AS {POSTGRES_DB_ALIAS}
        (TYPE postgres);
        """
    )

    return connection


def lire_produit_par_code(code: str) -> dict | None:
    """Lit les données PostgreSQL nécessaires à la prédiction du Nutri-Score."""
    requete = f"""
        SELECT p.nutriscore_grade, n.energy_kcal, n.fat, n.saturated_fat,
               n.carbohydrates, n.sugars, n.proteins, n.salt, n.fiber
        FROM {POSTGRES_DB_ALIAS}.public.products AS p
        LEFT JOIN {POSTGRES_DB_ALIAS}.public.nutrients AS n ON n.code = p.code
        WHERE p.code = ?
    """
    with create_duckdb_connection() as connection:
        resultat = connection.execute(requete, [code])
        ligne = resultat.fetchone()
        if ligne is None:
            return None
        colonnes = [colonne[0] for colonne in resultat.description]
        return dict(zip(colonnes, ligne, strict=True))
