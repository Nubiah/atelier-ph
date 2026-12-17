# Atelier p–h

Application pédagogique autonome en français pour 25 fluides frigorifiques. Lecture des coordonnées, choix des isolignes, points et segments manuels, export SVG et CSV, impression A3. Les planches sont précalculées avec CoolProp HEOS, sans serveur de calcul. Voir [les limites et conventions](agent.md).

## Utiliser
Ouvrir `site/index.html` dans Safari ou Chrome, ou lancer `python3 -m http.server 8000 --directory site` et visiter http://localhost:8000/. Pour imprimer : A3 paysage, sans marges ni en-têtes.

## Publier sur GitHub Pages
Dans Settings → Pages → Build and deployment, sélectionner **GitHub Actions**. Pousser la branche `main` ou exécuter **Actions → Pages → Run workflow** sur `main`. Le workflow vérifie l’interface, publie seulement `site/` et donne le lien dans l’environnement github-pages. Une pull request exécute les tests sans publier. L’URL effective est celle retournée par GitHub. Le site est destiné à être public.

## Développer
Python 3.13 et Node.js 24. Depuis la racine :
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
npm ci
python generate.py
npm test
```
Si seuls les textes ou l’interface changent et que les SVG sont présents, `python build.py` suffit avant `npm test`. Versionner `site/index.html` avec les changements. La CI teste le site livré sans recalculer les abaques. Le téléchargement direct du HTML suffit pour un usage hors ligne.

Sources : [CoolProp](https://coolprop.org/), [GitHub Pages](https://docs.github.com/fr/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). Mise en forme A. Gibey.
