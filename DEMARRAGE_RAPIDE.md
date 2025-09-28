# 🚀 Démarrage Rapide - Application de Gestion de Rendez-vous

## Option 1: Script automatique (Recommandé)

### Windows (PowerShell)
```powershell
.\start_app.ps1
```

### Windows (Invite de commandes)
```cmd
start_app.bat
```

## Option 2: Commandes manuelles

### 1. Activer l'environnement virtuel
```powershell
# PowerShell
venv\Scripts\Activate.ps1

# Ou CMD
venv\Scripts\activate.bat
```

### 2. Installer Django
```bash
pip install Django==4.2.7
```

### 3. Créer et appliquer les migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Créer un superutilisateur (optionnel)
```bash
python manage.py createsuperuser
```

### 5. Lancer le serveur
```bash
python manage.py runserver
```

### 6. Ouvrir l'application
Ouvrez votre navigateur à l'adresse: **http://127.0.0.1:8000/**

## 🔑 Connexion

### Compte administrateur
- URL: http://127.0.0.1:8000/admin/
- Utilisez les identifiants créés avec `createsuperuser`

### Application principale
- URL: http://127.0.0.1:8000/
- Cliquez sur "Se connecter" et utilisez les mêmes identifiants

## 📋 Fonctionnalités disponibles

✅ **Page d'accueil** - Interface moderne avec présentation
✅ **Authentification** - Connexion/déconnexion
✅ **Tableau de bord** - Vue d'ensemble avec statistiques
✅ **Gestion des patients** - CRUD complet
✅ **Gestion des rendez-vous** - Planification et suivi
✅ **Interface responsive** - Compatible mobile/desktop

## 🛠️ Résolution des problèmes

### Erreur "No module named 'django'"
```bash
# Vérifiez que l'environnement virtuel est activé
# Vous devriez voir (venv) au début de votre invite de commande

# Réinstallez Django
pip install Django==4.2.7
```

### Erreur de migration
```bash
# Supprimez les fichiers de migration et recréez-les
python manage.py makemigrations --empty accounts
python manage.py makemigrations --empty patients  
python manage.py makemigrations --empty appointments
python manage.py makemigrations
python manage.py migrate
```

### Port déjà utilisé
```bash
# Utilisez un autre port
python manage.py runserver 8001
```

## 📞 Support

Si vous rencontrez des problèmes :
1. Vérifiez que Python 3.8+ est installé
2. Assurez-vous que l'environnement virtuel est activé
3. Consultez les logs d'erreur pour plus de détails

## 🎯 Prochaines étapes

1. **Créer des patients** - Ajoutez vos premiers patients
2. **Planifier des rendez-vous** - Créez des consultations
3. **Explorer le tableau de bord** - Consultez les statistiques
4. **Personnaliser** - Modifiez les couleurs et le design selon vos besoins
