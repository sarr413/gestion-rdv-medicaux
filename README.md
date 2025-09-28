# Application de Gestion de Rendez-vous Médicaux

Une application Django moderne pour la gestion des rendez-vous médicaux avec une interface utilisateur intuitive et responsive.

## 🚀 Fonctionnalités

### ✨ Authentification
- Connexion/Inscription avec email et mot de passe
- Intégration Google OAuth (optionnel)
- Gestion des profils utilisateurs
- Système de déconnexion sécurisé

### 👥 Gestion des Patients
- Ajout, modification et suppression de patients
- Informations complètes : données personnelles, contact d'urgence, notes médicales
- Recherche et filtrage des patients
- Historique des rendez-vous par patient

### 📅 Gestion des Rendez-vous
- Planification de nouveaux rendez-vous
- Modification et annulation des rendez-vous
- Différents types de consultations (consultation, contrôle, urgence, suivi)
- Statuts multiples (planifié, confirmé, en cours, terminé, annulé, reporté)
- Filtrage par date, statut et recherche

### 📊 Tableau de Bord
- Vue d'ensemble des statistiques
- Rendez-vous du jour
- Cartes statistiques interactives
- Actions rapides
- Interface moderne avec sidebar

## 🛠️ Technologies Utilisées

- **Backend**: Django 4.2.7
- **Frontend**: Bootstrap 5.3, Font Awesome 6.4
- **Base de données**: SQLite (développement)
- **Authentification**: Django Allauth
- **Formulaires**: Django Crispy Forms
- **Styles**: CSS personnalisé avec variables CSS

## 📦 Installation

### Prérequis
- Python 3.8+
- pip

### Étapes d'installation

1. **Cloner le projet**
   ```bash
   cd "App de gestion de rv"
   ```

2. **Créer un environnement virtuel**
   ```bash
   python -m venv venv
   
   # Sur Windows
   venv\Scripts\activate
   
   # Sur macOS/Linux
   source venv/bin/activate
   ```

3. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configuration de l'environnement**
   - Copier le fichier `.env` et modifier les variables si nécessaire
   - La configuration par défaut utilise SQLite et est prête pour le développement

5. **Migrations de la base de données**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Créer un superutilisateur**
   ```bash
   python manage.py createsuperuser
   ```

7. **Lancer le serveur de développement**
   ```bash
   python manage.py runserver
   ```

8. **Accéder à l'application**
   - Application: http://127.0.0.1:8000/
   - Administration: http://127.0.0.1:8000/admin/

## 🎨 Structure du Projet

```
App de gestion de rv/
├── rendez_vous_app/          # Configuration principale Django
│   ├── settings.py           # Paramètres Django
│   ├── urls.py              # URLs principales
│   └── wsgi.py              # Configuration WSGI
├── core/                    # App principale (accueil, dashboard)
│   ├── views.py             # Vues principales
│   ├── urls.py              # URLs de l'app core
│   └── models.py            # Modèles (vide pour cette app)
├── accounts/                # Gestion des utilisateurs
│   ├── models.py            # Modèle Profile
│   └── admin.py             # Administration des profils
├── patients/                # Gestion des patients
│   ├── models.py            # Modèle Patient
│   ├── views.py             # Vues CRUD patients
│   ├── forms.py             # Formulaires patients
│   └── urls.py              # URLs patients
├── appointments/            # Gestion des rendez-vous
│   ├── models.py            # Modèle RendezVous
│   ├── views.py             # Vues CRUD rendez-vous
│   ├── forms.py             # Formulaires rendez-vous
│   └── urls.py              # URLs rendez-vous
├── templates/               # Templates HTML
│   ├── base.html            # Template de base
│   ├── base_dashboard.html  # Template dashboard
│   ├── core/                # Templates core
│   ├── account/             # Templates authentification
│   ├── patients/            # Templates patients
│   └── appointments/        # Templates rendez-vous
├── static/                  # Fichiers statiques
│   ├── css/style.css        # Styles personnalisés
│   └── js/main.js           # JavaScript personnalisé
├── requirements.txt         # Dépendances Python
├── manage.py               # Script de gestion Django
└── README.md               # Documentation
```

## 🎯 Utilisation

### Première Connexion
1. Créer un compte via la page d'inscription
2. Se connecter avec les identifiants créés
3. Accéder au tableau de bord

### Gestion des Patients
1. Aller dans "Mes Patients" via la sidebar
2. Cliquer sur "Nouveau Patient" pour ajouter un patient
3. Remplir les informations obligatoires (nom, prénom, date de naissance, sexe, téléphone)
4. Ajouter des informations optionnelles (email, adresse, profession, contact d'urgence, notes médicales)

### Planification des Rendez-vous
1. Aller dans "Mes rendez-vous" via la sidebar
2. Cliquer sur "Nouveau Rendez-vous"
3. Sélectionner un patient existant
4. Choisir la date, l'heure et le type de consultation
5. Ajouter un motif et des notes si nécessaire

### Tableau de Bord
- Vue d'ensemble des statistiques (nombre total de patients et rendez-vous)
- Liste des rendez-vous du jour
- Actions rapides pour créer rapidement patients et rendez-vous

## 🔧 Configuration Avancée

### Google OAuth (Optionnel)
Pour activer l'authentification Google :

1. Créer un projet sur Google Cloud Console
2. Configurer OAuth 2.0
3. Ajouter les clés dans le fichier `.env` :
   ```
   GOOGLE_OAUTH2_CLIENT_ID=votre_client_id
   GOOGLE_OAUTH2_CLIENT_SECRET=votre_client_secret
   ```

### Base de Données de Production
Pour utiliser PostgreSQL en production :

1. Installer psycopg2 : `pip install psycopg2-binary`
2. Modifier `settings.py` pour configurer PostgreSQL
3. Créer la base de données et lancer les migrations

## 🎨 Personnalisation

### Couleurs et Thème
Les couleurs principales sont définies dans `static/css/style.css` via les variables CSS :
- `--primary-color`: #3498db (Bleu principal)
- `--success-color`: #27ae60 (Vert)
- `--danger-color`: #e74c3c (Rouge)
- `--dark-color`: #2c3e50 (Gris foncé)

### Logo
Le logo "RV" peut être personnalisé en modifiant les classes `.logo-home` et `.logo-text` dans le CSS.

## 📱 Responsive Design

L'application est entièrement responsive et s'adapte à tous les écrans :
- Desktop : Sidebar fixe avec navigation complète
- Tablet : Sidebar adaptative
- Mobile : Sidebar en overlay avec bouton toggle

## 🔒 Sécurité

- Protection CSRF sur tous les formulaires
- Validation côté serveur et client
- Authentification requise pour toutes les fonctionnalités
- Isolation des données par utilisateur (chaque docteur ne voit que ses patients/rendez-vous)

## 🚀 Déploiement

### Développement
L'application est prête pour le développement avec les paramètres par défaut.

### Production
Pour déployer en production :

1. Modifier `DEBUG = False` dans settings.py
2. Configurer `ALLOWED_HOSTS`
3. Utiliser une base de données robuste (PostgreSQL)
4. Configurer les fichiers statiques avec un serveur web (Nginx)
5. Utiliser un serveur WSGI (Gunicorn)

## 🤝 Contribution

Pour contribuer au projet :

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/nouvelle-fonctionnalite`)
3. Commit les changements (`git commit -am 'Ajout nouvelle fonctionnalité'`)
4. Push vers la branche (`git push origin feature/nouvelle-fonctionnalite`)
5. Créer une Pull Request

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 📞 Support

Pour toute question ou problème :
- Créer une issue sur GitHub
- Consulter la documentation Django : https://docs.djangoproject.com/

## 🔄 Versions

- **v1.0.0** : Version initiale avec toutes les fonctionnalités de base
  - Authentification complète
  - Gestion des patients et rendez-vous
  - Tableau de bord interactif
  - Interface responsive moderne
