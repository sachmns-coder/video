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
Puis `source env.sh` dans **chaque** commande qui utilise les outils (depuis la racine).

## Outils
| Besoin | Outil | Commande / skill |
|---|---|---|
| Lire le style d'une vidéo | claude-video | skill `watch`, moteur `--engine local` |
| Couper blancs et ratés | video-use | skill `video-use` ; scripts dans `.claude/skills/video-use/helpers/` |
| Sous-titres mot à mot | WhisperX | `whisperx <audio> --language fr --model large-v3-turbo --device cpu --compute_type int8 --output_format json` |
| Animations | HyperFrames | skill `hyperframes` ; CLI `node node_modules/hyperframes/bin/hyperframes.mjs` |
| Bruitages | ElevenLabs | skill `sound-effects` (clé ElevenLabs) |

- WhisperX donne le minutage de chaque mot, mais se trompe parfois sur le texte : le relire et le corriger avec la transcription ElevenLabs de `video-use` avant d'incruster les sous-titres. Un mot oublié décale aussi le minutage des mots voisins : dans ce cas, prendre celui d'ElevenLabs. Le modèle `small` est plus rapide, mais moins fiable.
- Skill `watch` : `local_whisperx.py` utilise le détecteur de voix `pyannote` (inclus) au lieu de `silero` (téléchargement bloqué en session cloud). À refaire si le skill est mis à jour.
- HyperFrames : copier `node_modules/gsap/dist/gsap.min.js` dans `assets/` du projet, au lieu du CDN jsdelivr (bloqué en session cloud).
- Ne pas envoyer la note d'usage HyperFrames (`events`, `feedback`).
- Les sous-titres se posent en dernier. Vérifier des images du rendu avant de le livrer.

## Clés
Jamais dans le chat, dans git ou dans un fichier du dépôt. En session cloud, passer par `request_credential`.
