# 🏗️ OpenBuild AI - Backend SaaS

## 📌 Description

OpenBuild AI est une plateforme SaaS permettant la gestion d’abonnements pour un système de génération de plans de construction.

Ce backend implémente une architecture complète incluant :

* Authentification sécurisée (JWT)
* Gestion des utilisateurs et des rôles
* Système d’abonnement (Basic / Pro / Enterprise)
* Simulation de paiement
* Contrôle d’accès basé sur l’abonnement
* Renouvellement automatique des abonnements

---

## 🚀 Technologies utilisées

* **FastAPI** (Backend API)
* **PostgreSQL** (Base de données)
* **SQLAlchemy** (ORM)
* **Pydantic** (Validation des données)
* **JWT (JSON Web Token)** (Authentification)
* **Uvicorn** (Serveur ASGI)

---

## 🧠 Architecture du projet

```
app/
│
├── core/              # Configuration, sécurité, permissions
├── models/            # Modèles SQLAlchemy
├── schemas/           # Schémas Pydantic
├── services/          # Logique métier
├── routes/            # Endpoints API
└── main.py            # Point d’entrée
```

---

## 🔐 Authentification

Le système utilise JWT pour sécuriser les routes.

### Endpoints :

* `POST /auth/register`
* `POST /auth/login`
* `GET /auth/me`

---

## 👥 Gestion des utilisateurs

* Rôles :

  * `USER`
  * `ADMIN`

* Les routes sensibles sont protégées selon le rôle.

---

## 📦 Système d’abonnement

### Plans disponibles :

| Plan       | Description                                     |
| ---------- | ----------------------------------------------- |
| BASIC      | Génération limitée                              |
| PRO        | Génération illimitée + fonctionnalités avancées |
| ENTERPRISE | Accès complet + API dédiée                      |

---

## 💳 Système de paiement (Mock)

Simulation de paiement pour activer un abonnement.

### Endpoints :

* `GET /payments/pricing` → Voir les prix
* `POST /payments/checkout` → Créer un paiement
* `POST /payments/confirm` → Confirmer et activer abonnement

---

## 📊 Gestion des abonnements

### Endpoints :

* `GET /subscriptions/me` → Voir abonnement utilisateur
* `POST /subscriptions/assign-plan` → (Admin uniquement)

---

## 🔒 Contrôle d’accès

Les fonctionnalités sont protégées selon l’abonnement :

* Accès refusé sans abonnement
* Limitation des actions selon le plan
* Vérification automatique à chaque requête

---

## 🔄 Renouvellement automatique

Le système vérifie automatiquement :

* Expiration de l’abonnement
* Mise à jour de la date de renouvellement
* Réinitialisation des limites mensuelles

---

## ⚙️ Installation

### 1. Cloner le projet

```
git clone https://github.com/ton-username/openbuild-ai.git
cd openbuild-ai/backend
```

---

### 2. Créer un environnement virtuel

```
python -m venv venv
venv\Scripts\activate
```

---

### 3. Installer les dépendances

```
pip install -r requirements.txt
```

---

### 4. Configurer les variables d’environnement

Créer un fichier `.env` :

```
DATABASE_URL=postgresql://user:password@localhost/openbuild_ai
SECRET_KEY=your_secret_key
ALGORITHM=HS256
```

---

### 5. Lancer le serveur

```
uvicorn app.main:app --reload
```

---

### 6. Accéder à la documentation

```
http://127.0.0.1:8000/docs
```

---

## 🧪 Exemple de flow utilisateur

1. Inscription / connexion
2. Choix d’un plan
3. Paiement (simulation)
4. Activation de l’abonnement
5. Accès aux fonctionnalités selon le plan

---

## 🎯 Objectif du projet

Mettre en place un backend SaaS robuste permettant :

* la gestion des abonnements
* la sécurisation des accès
* la préparation à une intégration future d’IA

---

## 📌 Améliorations futures

* Intégration Stripe (paiement réel)
* Génération de plans avec IA
* Interface frontend (Angular / Mobile)
* Dashboard administrateur

---

## 👨‍💻 Auteur

Projet réalisé dans le cadre d’un PFE en Intelligence Artificielle.

---
