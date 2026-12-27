# CallCenter Sales Copilot

Copilote multi-agent pour un centre d'appels de vente. Il aide un commercial pendant
et apres un appel : reponses produits et politiques, historique client, brouillon
d'e-mail de suivi et note CRM.

Regle de base : aucune action d'ecriture ne part sans validation humaine. Le serveur
s'arrete avant l'envoi et attend la decision d'un reviseur.

Aucun service payant. Windows 11, 8 Go de RAM.

---

## Demarrage rapide (debutant, Windows)

1. Installez **Docker Desktop** : https://www.docker.com/products/docker-desktop/
   Ouvrez-le une fois, et attendez le message « Engine running ».
2. Mettez votre cle Groq dans le fichier `.env` (voir plus bas).
3. Double-cliquez sur **`start.bat`**.
   Le script demarre Docker si besoin, construit l'image, lance le serveur et ouvre
   la page de test : http://127.0.0.1:8000/docs
4. Pour arreter : double-cliquez sur **`stop.bat`**.

Le conteneur s'appelle `callcenter-sales-copilot`. Le serveur redemarre tout seul
apres un redemarrage de Docker.

### Ou trouver la cle Groq (gratuite)

1. Creez un compte sur https://console.groq.com/
2. Menu **API Keys**, puis **Create API Key**.
3. Copiez la cle (elle commence par `gsk_`).
4. Ouvrez `.env` avec le Bloc-notes, collez la cle apres `GROQ_API_KEY=`, enregistrez.

Le fichier `.env` n'est jamais envoye sur git (il est dans `.gitignore`) ni dans l'image
Docker (il est dans `.dockerignore`).

### Les cles du fichier .env

| Variable | Role |
|---|---|
| `GROQ_API_KEY` | Votre cle Groq |
| `API_KEY_EMPLOYEE` | Cle du commercial pour `/chat` |
| `API_KEY_REVIEWER` | Cle du reviseur pour `/approve` |
| `WEBHOOK_SECRET` | Secret HMAC des tickets et des webhooks |

Si une cle manque, l'API refuse tous les appels. C'est voulu : pas de cle, pas d'acces.

### Essayer le copilote

Page web de test : **http://127.0.0.1:8000/docs**
Ouvrez `POST /chat`, cliquez sur **Try it out**, ajoutez l'en-tete `X-API-Key` avec la
valeur de `API_KEY_EMPLOYEE`, puis envoyez :

```json
{
  "query": "Quelle est la politique de remboursement pour les offres entreprise ?",
  "user_id": "rep-1"
}
```

En ligne de commande (sans Docker) :

```bash
python main.py --ask "Quelle est la politique de remboursement pour les offres entreprise ?"
```

### Approuver un brouillon

Quand la demande est un brouillon d'e-mail ou de note CRM, la reponse contient
`"status": "pending_approval"` et un `thread_id`. Rien n'est envoye.

Un reviseur appelle ensuite `POST /approve` avec sa propre cle :

```json
{
  "thread_id": "le-thread-id-recopie",
  "approved": true
}
```

- `approved: true` : le brouillon est signe (HMAC) et marque comme livre.
- `approved: false` : rien n'est envoye, la reponse dit que l'action est refusee.

Le serveur verifie la decision dans le code, pas seulement dans le texte du modele.

---

## Lancer sans Docker

1. Copiez `.env.example` vers `.env` et remplissez la cle Groq.
2. Installez : `pip install -r requirements.txt` (ou `uv sync`).
3. Preparez les donnees : `python -m scripts.seed_db` puis `python -m scripts.ingest`.
4. Posez une question : `python main.py --ask "..."`.
5. API locale : `uvicorn api.main:app --port 8000`

## Tests et controle

- Tests : `python -m pytest -q` (22 tests)
- Recherche documents : `python -m scripts.check_rag` (5 cas)
- Superviseur : `python -m scripts.check_supervisor`
- Evaluation qualite : `python -m evals.suites.llm_as_judge`
  Le rapport est ecrit dans `evals/reports/` : reussis, echecs, erreurs, latence P95,
  cout par requete.

## Ajouter vos documents

1. Ouvrez `data/kb.json` et ajoutez vos fiches (produits, prix, politiques).
2. Reconstruisez l'image : `docker compose up -d --build`

Le copilote lit les fiches et repond dans la langue de la question.

## Fichiers utiles

| Fichier | Role |
|---|---|
| `start.bat` / `stop.bat` | Demarrer / arreter le serveur (Windows) |
| `.env` | Vos cles et vos reglages (prive) |
| `data/kb.json` | Base de connaissances (20 fiches) |
| `database/copilot.db` | Base clients SQLite |
| `docker-compose.yml` | Reglages Docker, conteneur durci |
| `docs/architecture.md` | Architecture, ecarts, limites |
| `docs/phase0_audit.md` | Audit des 160 concepts |
| `docs/build_log.md` | Journal des etapes |

## Environnement

- Python 3.12+ ou Docker Desktop
- Cle Groq (niveau gratuit)
- Aucun frais
