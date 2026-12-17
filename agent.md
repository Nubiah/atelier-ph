# Atelier p–h — instructions de travail

Lire ce fichier avant toute modification. Expliquer en français les changements et leurs limites à JeeBay. Le produit est un outil de tracé pédagogique, pas un calculateur certifié.

## Sources et exécution
- Interface et événements : `interface.html`. Garder une seule occurrence du marqueur `/*PLANCHES*/`. La page doit fonctionner sans réseau, y compris sous un sous-chemin GitHub Pages. Aucun service distant ni suivi des élèves.
- Physique : `moteur.py` pour les profils courants ; `R449A.py`, `R513A.py`, `R454C.py`, `R455A.py` pour les mélanges explicites. Chaque moteur produit des SVG dans `data/`. `build.py` assemble `site/index.html`. Ne jamais modifier cet artefact à la main. Le publier avec les sources dans le même commit. Utiliser les commandes du README.
- Les planches sont précalculées. Les segments entre points ne sont pas des transformations calculées. Ne pas confondre lecture graphique et flash thermodynamique.

## Décisions pédagogiques
- Une planche complète par fluide, A3 paysage minimum (420 × 297 mm). Impression sans panneau de commandes. Signature « Mise en forme A. Gibey » en bas à droite ; rien à gauche, aucun nom d’établissement.
- Enthalpie en kJ/kg sur les deux bords, pression absolue logarithmique en bar à l’extérieur. Température de bulle à droite de l’axe gauche et de rosée à gauche de l’axe droit. Conserver la zone de pointage : 352 × 220 mm, origine à 34 mm du bas et de la gauche. Si ce cadre change, adapter aussi la conversion souris et les tests.
- Saturation bleu nuit graduée en température, titre massique turquoise. Pas d’isothermes dans la cloche. T en °C rouge, s en J/(kg·K) vert pointillé, v en dm³/kg bleu mixte. Synchroniser couleurs et classes SVG dans build.py. Privilégier la lisibilité au crayon.

## Garde-fous numériques
- HEOS, unités SI en calcul. Recalage IIR à 0 °C liquide saturé : h = 200 kJ/kg, s = 1000 J/(kg·K). Pour les mélanges, Q molaire n’est pas Qmass. Documenter les approximations pseudo-pures. Ne jamais mélanger les états de deux fluides.
- Ne pas masquer une divergence ou extrapoler. Pour les mélanges explicites, comparer la continuation à l’enveloppe sur le domaine commun ; ne pas assimiler le maximum de pression au point critique. Conserver les contrôles de raccordement. R744 : domaine transcritique, 6–140 bar. R717 : −100 à 2100 kJ/kg. R455A et R454C sont distincts.
- Pour ajouter un profil, revoir le domaine, le calage, la légende, les références numériques et les effectifs dans le moteur, le gabarit, le build et les tests. Un contrôle HEOS interne ne remplace pas REFPROP.

## Vérifications avant livraison
- `python generate.py` puis `npm test`. Ouvrir le résultat ; vérifier la lecture et le placement d’un point, le changement de fluide, le masquage par famille, l’export SVG et l’impression A3. Contrôler R744, R717 et au moins un mélange à glissement.
- Ne pas publier de données personnelles, secrets ou dossiers locaux. Le workflow Pages publie seulement `site/` après les tests sur main. Ne pas pousser sans accord ni destination explicite. Documenter toute nouvelle décision durable ici.
