def decouper(texte: str, taille_max: int = 800, chevauchement: int = 100) -> list[str]:
    if taille_max <= 0:
        raise ValueError("taille_max doit être strictement positif")
    if not 0 <= chevauchement < taille_max:
        raise ValueError("chevauchement doit être entre 0 et taille_max - 1")

    if not texte:
        return []
    if len(texte) <= taille_max:
        return [texte]

    extraits = []
    debut = 0
    while debut < len(texte):
        extrait = texte[debut:debut + taille_max]
        extraits.append(extrait)
        if debut + taille_max >= len(texte):
            break  # ce dernier extrait atteint la fin du texte : on s'arrête
        debut += taille_max - chevauchement
    return extraits