def rang_reciproque(attendus: list[str], trouves: list[str]) -> float:
    """Rang réciproque d'une question.
    - rangs comptés à partir de 1 : trouves[0] est le rang 1 ;
    - on prend la PREMIÈRE source attendue trouvée (le plus petit rang), même si une
      deuxième attendue est aussi dans les résultats ;
    - 1 / rang ; aucun attendu trouvé -> 0.0 ; attendus vide -> 0.0.
    """
    for rang, id_trouve in enumerate(trouves, start=1):
        if id_trouve in attendus:
            return 1 / rang
    return 0.0

def mrr(questions: list[tuple[list[str], list[str]]]) -> float:
    """Moyenne des rangs réciproques sur toutes les questions. Liste vide -> 0.0."""
    if not questions:
        return 0.0
    return sum(rang_reciproque(a, t) for a, t in questions) / len(questions)