"""Fonctions pédagogiques de lecture, de classement et de contrôle de séquences.

Module BCM3553 : fonctions reprises de la fiche de conception,
complétées par une lecture FASTA pour la synthèse.
Les groupes DEKRH, STNQYC et AVLIMFWPG constituent une partition pédagogique,
complétée par non_classes. Ils ne calculent pas une charge effective à un pH donné.
Le validateur propose un profil distinct, limité par défaut aux vingt lettres
usuelles : l'élargir ne modifie pas les catégories de classement.

Les fonctions attendent des chaînes, sauf les cas non conformes explicitement
traités dans leur docstring. Aucun exemple n'est exécuté à l'import;
l'import de ce fichier n'ouvre pas de données et n'impose pas d'affichage.
"""

def appartient_au_groupe(aa, groupe):
    """Indiquer si aa appartient au groupe, sans distinguer la casse.

    aa et groupe sont attendus comme chaînes. Renvoyer un booléen;
    False si le type ne convient pas ou si aa ne contient pas un caractère unique.
    Ne pas modifier les arguments et ne rien afficher.
    """
    # isinstance() vérifie le type avant d'utiliser les méthodes des chaînes.
    if not isinstance(aa, str) or not isinstance(groupe, str):
        return False
    return len(aa) == 1 and aa.upper() in groupe.upper()


def compter_groupe(sequence, groupe="DEKRH"):
    """Compter les caractères appartenant au groupe dans une chaîne sequence.

    Accepter les minuscules. Renvoyer un entier, y compris zéro pour une chaîne vide.
    Ignorer les caractères hors du groupe; ne pas valider toute la séquence.
    """
    # Ce compteur est local : chaque appel commence à zéro.
    nombre = 0
    for aa in sequence:
        if appartient_au_groupe(aa, groupe):
            nombre += 1
    return nombre


def classer_residu(aa):
    """Renvoyer une catégorie pédagogique pour un résidu.

    Résultats possibles : acides_basiques, polaires, apolaires, non_classes.
    Accepter les minuscules; ranger les entrées non reconnues dans non_classes.
    """
    if appartient_au_groupe(aa, "DEKRH"):
        return "acides_basiques"
    elif appartient_au_groupe(aa, "STNQYC"):
        return "polaires"
    elif appartient_au_groupe(aa, "AVLIMFWPG"):
        return "apolaires"
    return "non_classes"


def compter_categories(sequence):
    """Compter les catégories d'une chaîne sequence, sans affichage.

    Renvoyer (acides_basiques, polaires, apolaires, non_classes).
    Compter chaque caractère, y compris ceux hors des groupes choisis.
    Une chaîne vide donne (0, 0, 0, 0). Ne pas modifier l'entrée.
    """
    # Garder le même résultat que dans la fiche 1; utiliser ici un dictionnaire local.
    comptes = {"acides_basiques": 0, "polaires": 0, "apolaires": 0, "non_classes": 0}
    for aa in sequence:
        categorie = classer_residu(aa)
        comptes[categorie] += 1
    # Conserver explicitement l'ordre annoncé dans la docstring.
    return comptes["acides_basiques"], comptes["polaires"], comptes["apolaires"], comptes["non_classes"]


def valider_sequence(sequence, alphabet="ACDEFGHIKLMNPQRSTVWY"):
    """Renvoyer une liste de problèmes pour le profil de séquence choisi.

    Exiger une chaîne non vide; accepter les minuscules.
    alphabet doit être une chaîne de codes autorisés, sans espaces.
    Une liste vide signifie que ces contrôles réussissent, pas que l'identité
    biologique de la séquence est vérifiée. Ne rien supprimer de l'entrée.
    """
    # Signaler le mauvais type avant de parcourir l'entrée comme une séquence.
    if not isinstance(sequence, str):
        return ["La séquence doit être une chaîne de caractères."]
    if not sequence:
        return ["La séquence est vide."]
    problemes = []
    # Les ensembles repèrent chaque caractère inattendu une seule fois.
    inattendus = set(sequence.upper()) - set(alphabet.upper())
    for caractere in sorted(inattendus):
        # !r rend visibles les espaces, les tabulations et les fins de ligne.
        problemes.append(f"Caractère hors du profil choisi : {caractere!r}.")
    return problemes


def lire_fasta(chemin):
    """Lire un FASTA UTF-8 en dictionnaire {identifiant: sequence}.

    Utiliser le premier champ de chaque en-tête comme identifiant unique.
    Ignorer les lignes vides; conserver la casse et les espaces des lignes
    de séquence pour les contrôles ultérieurs. Ne pas vérifier leur alphabet.
    Refuser fichier vide, texte avant en-tête, identifiant absent ou répété,
    et enregistrement sans séquence en levant ValueError au premier problème.
    Laisser remonter les erreurs d'accès et de décodage. Ne rien afficher.
    """
    sequences = {}
    identifiant = None
    with open(chemin, "r", encoding="utf-8") as fichier:
        for numero, ligne in enumerate(fichier, start=1):
            # Ne retirer que les fins de ligne, sans nettoyer la séquence.
            ligne = ligne.rstrip("\r\n")
            if not ligne.strip():
                continue
            if ligne.startswith(">"):
                champs = ligne[1:].split()
                if not champs:
                    raise ValueError(f"Ligne {numero} : en-tête sans identifiant.")
                identifiant = champs[0]
                # Un dictionnaire écraserait sinon la première séquence de même clé.
                if identifiant in sequences:
                    raise ValueError(f"Ligne {numero} : identifiant répété {identifiant!r}.")
                sequences[identifiant] = ""
            else:
                if identifiant is None:
                    raise ValueError(f"Ligne {numero} : texte avant le premier en-tête.")
                # Ajouter à droite, dans l'ordre des lignes de cet enregistrement.
                sequences[identifiant] += ligne
    if not sequences:
        raise ValueError("Aucun enregistrement FASTA dans le fichier.")
    for identifiant, sequence in sequences.items():
        if not sequence:
            raise ValueError(f"Enregistrement {identifiant!r} sans séquence.")
    return sequences
