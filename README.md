# Atelier p–h

**Tracer et lire un cycle frigorifique sur un diagramme pression–enthalpie.** Atelier p–h est un outil pédagogique en français pour travailler en classe, au vidéoprojecteur ou au crayon sur une feuille A3. Il contient 25 diagrammes précalculés et fonctionne sans connexion Internet.

[Ouvrir Atelier p–h sur GitHub Pages](https://nubiah.github.io/atelier-ph/) · [Télécharger le fichier autonome](https://github.com/Nubiah/atelier-ph/raw/refs/heads/main/site/index.html)

![Diagramme du R449A : pression à l’extérieur, températures de bulle et de rosée à l’intérieur](docs/R449A.png)

## Prise en main

1. Choisir un fluide. La pression **absolue** se lit en bar sur l’échelle logarithmique verticale ; l’enthalpie massique en kJ/kg sur l’axe horizontal.
2. Afficher les familles utiles : titres, isothermes, isentropes et isochores. Les valeurs peuvent être masquées pour un exercice.
3. Survoler le diagramme pour lire les coordonnées. Pour positionner un point, cliquer sur **Placer à la souris** ou saisir **h puis p**.
4. Relier les points et, si nécessaire, fermer le cycle. Exporter les points en CSV ou la planche en SVG. **Exporter le CSV avant de fermer la page** : les points ne sont pas enregistrés durablement.
5. Pour le PDF ou le papier : **Imprimer / PDF**, A3 paysage, échelle 100 %, sans marges ni en-têtes du navigateur.

### Exemple : observer le glissement de température

Sur le R449A, suivre l’isobare 5 bar abs. Lire la température de bulle à gauche puis la température de rosée à droite. Refaire la lecture avec le R513A. Pourquoi ces deux valeurs sont-elles presque confondues pour le second fluide ?

## Fluides disponibles

| Famille | Références |
|---|---|
| CO₂ et ammoniac | R744, R717 |
| Hydrocarbures | R170, R290, R600, R600a, R1270 |
| Autres fluides purs | R12, R22, R23, R32, R134a, R152A, R245fa, R1233zd(E), R1234yf, R1234ze(E) |
| Modèles pseudo-purs | R404A, R407C, R410A, R507A |
| Mélanges explicites | R449A, R454C, R455A, R513A |

Le R744 couvre 6 à 140 bar abs., y compris le domaine transcritique. Pour le R717, la plage d’enthalpie s’étend de −100 à 2 100 kJ/kg.

## Conventions et limites

Les planches utilisent CoolProp 8.1.0, moteur HEOS, avec une référence IIR recalée au liquide saturé à 0 °C : h = 200 kJ/kg et s = 1 000 J/(kg·K). Les isothermes ne traversent pas la zone diphasique afin de laisser la place aux tracés. Les titres des modèles pseudo-purs sont interpolés entre les branches.

**Le tracé est manuel.** Un segment entre deux points ne constitue pas un calcul de transformation. Les lectures sont graphiques, notamment près du point critique. Les contrôles internes ne remplacent pas une validation indépendante par REFPROP. Cet outil n’est pas destiné au dimensionnement de sécurité.

## Utilisation hors ligne et développement

Ouvrir `site/index.html` directement dans un navigateur. Ni Python ni Node.js ne sont requis pour utiliser cette page. Pour lancer un serveur local : `python3 -m http.server 8000 --directory site`, puis ouvrir <http://localhost:8000/>.

Pour régénérer les planches depuis la racine du dépôt (Python 3.13 et Node.js 24) :

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
npm ci
python generate.py
npm test
```

- `moteur.py` et les quatre scripts de mélanges calculent les planches SVG dans `data/`.
- `interface.html` contient l’interface. `build.py` assemble l’application dans `site/index.html`. Si les SVG sont déjà disponibles, `python build.py` suffit après une modification du gabarit.
- `npm test` contrôle le chargement des 25 planches, le masquage des isothermes et le placement de points sur R744 et R717.
- Inclure le site régénéré dans le même commit que les sources. Consulter les [consignes de développement](agent.md).

## Publication

Dans **Settings → Pages → Build and deployment**, choisir **GitHub Actions**. Le [workflow Pages](.github/workflows/pages.yml) teste les pull requests sans les publier. Sur `main`, après les tests, il déploie uniquement `site/`. Il peut également être lancé manuellement depuis **Actions → Pages → Run workflow**. La CI teste le HTML versionné, sans recalculer les abaques.

## Références

[CoolProp — interface de calcul](https://coolprop.org/coolprop/HighLevelAPI.html) · [Modélisation des mélanges](https://coolprop.org/fluid_properties/Mixtures.html) · [GitHub Pages](https://docs.github.com/fr/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

Mise en forme A. Gibey.
