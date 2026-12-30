# Suivi de Candidatures

Application web personnelle de suivi de candidatures, hébergée sur **Vercel** avec un backend **Python**, une base de données **Supabase** et des rappels automatiques par e-mail via **Resend**.

## Fonctionnalités
- **Suivi complet** : entreprise, poste, lien, source (ajout dynamique), date de dépôt, statut coloré et contact optionnel.
- **Relances automatiques** : date prévue calculée à **J+14** par défaut (strictement supérieure à la date du jour), modifiable manuellement pour indiquer la date effective.
- **Extraction automatique d'URL** : pré-remplissage des champs depuis le lien de l'offre via `/api/extract_job`.
- **Rappels par e-mail** : envoi quotidien automatique des relances du jour via Vercel Cron et Resend (`nanchiivan65@gmail.com`).
- **Export CSV** compatible Excel.

## Structure du projet
```text
├── index.html            # Interface web (Tailwind CSS)
├── requirements.txt      # Dépendances Python
├── vercel.json           # Planification du cron quotidien (8h00 UTC)
└── api/
    ├── candidatures.py   # CRUD vers Supabase
    ├── extract_job.py    # Extraction d'infos depuis une URL
    └── cron_relances.py  # Envoi des rappels par e-mail (Resend)