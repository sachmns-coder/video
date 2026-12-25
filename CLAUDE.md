# Montage vidéo

Dépôt de montage. Réponds en français.

## Dossiers
- `Inspirations/` : vidéos dont on imite le style
- `Scripts/` : textes et scripts des vidéos
- `Vidéos finies/` : exports définitifs uniquement
- `edit/` : fichiers de travail (ignorés par git)
- Ne jamais modifier ni écraser un rush original.

## Règle de style
Avant **chaque** montage, lis `style.md` et suis-le (rythme, cadrage, sous-titres, couleurs, sons, animations).
S'il n'existe pas encore, demande 3 à 5 vidéos d'inspiration, analyse-les avec le skill `watch`, puis écris-le.
En cas d'écart entre `style.md` et les réglages par défaut d'un skill, `style.md` l'emporte.

## Démarrage
Si `.venv/` ou `node_modules/` manque : `./installer.sh` (environ 7 Go).
Puis `export PATH="$PWD/.venv/bin:$PATH" HYPERFRAMES_NO_TELEMETRY=1`.

## Outils
| Besoin | Outil | Commande / skill |
|---|---|---|
| Lire le style d'une vidéo | claude-video | skill `watch`, moteur `--engine local` |
| Couper blancs et ratés | video-use | skill `video-use` ; scripts dans `.claude/skills/video-use/helpers/` |
| Sous-titres mot à mot | WhisperX | `whisperx <audio> --language fr --model small --device cpu --compute_type int8 --output_format json` |
| Animations | HyperFrames | skill `hyperframes` ; CLI `node node_modules/hyperframes/bin/hyperframes.mjs` |
| Bruitages | ElevenLabs | skill `sound-effects` (clé ElevenLabs) |

- HyperFrames : copier `node_modules/gsap/dist/gsap.min.js` dans `assets/` du projet, au lieu du CDN jsdelivr (bloqué en session cloud).
- Ne pas envoyer la note d'usage HyperFrames (`events`, `feedback`).
- Les sous-titres se posent en dernier. Vérifier des images du rendu avant de le livrer.

## Clés
Jamais dans le chat, dans git ou dans un fichier du dépôt. En session cloud, passer par `request_credential`.
