import duckdb

try:
    from src.config.settings import DB_CONFIG, POSTGRES_DB_ALIAS
except ModuleNotFoundError:
    from config.settings import DB_CONFIG, POSTGRES_DB_ALIAS


def create_duckdb_connection():
    """Crée une connexion DuckDB attachée à la base PostgreSQL NutriScope."""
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


def _executer_lecture(code: str, requete_sql: str) -> dict | None:
    """Exécute une lecture produit paramétrée et associe les noms aux valeurs."""
    with create_duckdb_connection() as connection:
        resultat = connection.execute(requete_sql, [code])
        ligne = resultat.fetchone()
        if ligne is None:
            return None
        colonnes = [description[0] for description in resultat.description]
        return dict(zip(colonnes, ligne, strict=True))


def lire_produit_par_code(code: str) -> dict | None:
    """Lit le grade enregistré et les nutriments, en conservant les NULL."""
    requete_sql = f"""
        SELECT
            p.nutriscore_grade,
            n.energy_kcal,
            n.fat,
            n.saturated_fat,
            n.carbohydrates,
            n.sugars,
            n.proteins,
            n.salt,
            n.fiber
        FROM {POSTGRES_DB_ALIAS}.public.products AS p
        LEFT JOIN {POSTGRES_DB_ALIAS}.public.nutrients AS n ON n.code = p.code
        WHERE p.code = ?
    """
    return _executer_lecture(code, requete_sql)


def lire_fiche_produit_par_code(code: str) -> dict | None:
    """Lit la fiche, la marque, les catégories et les nutriments d'un produit."""
    requete_sql = f"""
        SELECT
            p.code,
            p.name,
            b.name AS brand,
            p.nutriscore_grade,
            p.nutriscore_score,
            p.completeness,
            COALESCE(
                LIST(c.tag ORDER BY c.tag) FILTER (WHERE c.tag IS NOT NULL),
                []
            ) AS categories,
            n.energy_kcal,
            n.proteins,
            n.carbohydrates,
            n.sugars,
            n.fat,
            n.saturated_fat,
            n.fiber,
            n.salt
        FROM {POSTGRES_DB_ALIAS}.public.products AS p
        LEFT JOIN {POSTGRES_DB_ALIAS}.public.brands AS b ON b.id = p.brand_id
        LEFT JOIN {POSTGRES_DB_ALIAS}.public.nutrients AS n ON n.code = p.code
        LEFT JOIN {POSTGRES_DB_ALIAS}.public.products_categories AS pc ON pc.code = p.code
        LEFT JOIN {POSTGRES_DB_ALIAS}.public.categories AS c ON c.id = pc.category_id
        WHERE p.code = ?
        GROUP BY
            p.code, p.name, b.name, p.nutriscore_grade, p.nutriscore_score,
            p.completeness, n.energy_kcal, n.proteins, n.carbohydrates,
            n.sugars, n.fat, n.saturated_fat, n.fiber, n.salt
    """
    return _executer_lecture(code, requete_sql)
