from reconnaissance import comparer_visage

resultat, confiance = comparer_visage('photos/toubs.jpeg')

if resultat:
    print(f"AUTORISE : {resultat['prenom']} {resultat['nom']} ({confiance}%)")
else:
    print(f"REFUSE ({confiance}%)")