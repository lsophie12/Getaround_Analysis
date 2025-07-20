GetAround est le Airbnb des voitures. 
Vous pouvez louer des voitures à n'importe qui pour quelques heures ou quelques jours ! 
Fondée en 2009, cette entreprise a connu une croissance rapide. En 2019, elle comptait plus de 5 millions d'utilisateurs et environ 20 000 voitures disponibles dans le monde.

En tant que partenaire de Jedha, ils ont proposé de grands défis :

# Contexte
Lors de la location d'une voiture, nos utilisateurs doivent effectuer un processus d'enregistrement au début de la location et un processus de sortie à la fin de la location afin de :   

Évaluer l’état de la voiture et informer les autres parties des dommages préexistants ou survenus pendant la location.   
Comparez les niveaux de carburant.   
Mesurez le nombre de kilomètres parcourus.   
L'enregistrement et le départ de nos locations peuvent s'effectuer selon trois flux distincts :   

📱 Contrat de location mobile sur applications natives : le conducteur et le propriétaire se rencontrent et signent tous deux le contrat de location sur le smartphone du propriétaire   
Connect : le conducteur ne rencontre pas le propriétaire et ouvre la voiture avec son smartphone   
📝 Contrat papier (négligeable)   

# Projet 🚧
Pour cette étude de cas, nous vous suggérons de vous mettre à notre place et d'exécuter une analyse que nous avons réalisée en 2017 🔮 🪄   

Avec Getaround, les conducteurs réservent des voitures pour une durée déterminée, allant d'une heure à plusieurs jours. 
Ils sont censés restituer la voiture à l'heure, mais il arrive parfois que des conducteurs soient en retard à la restitution.   

Les retours tardifs à la caisse peuvent générer de fortes frictions pour le prochain conducteur si la voiture était censée être louée à nouveau le même jour : le service 
client signale souvent des utilisateurs insatisfaits car ils ont dû attendre le retour de la voiture de la location précédente ou des utilisateurs qui ont même dû annuler leur 
location car la voiture n'a pas été restituée à temps.   

# Objectifs 🎯
Afin d'atténuer ces problèmes, nous avons décidé d'instaurer un délai minimum entre deux locations. Une voiture ne sera pas affichée dans les résultats de recherche si les 
heures d'arrivée ou de départ demandées sont trop proches d'une location déjà réservée.   

Cela résout le problème des départs tardifs mais nuit également potentiellement aux revenus de Getaround/des propriétaires : nous devons trouver le bon compromis.   

Notre chef de produit doit encore décider :  

seuil : quelle doit être la durée minimale du délai ?   
portée : devrions-nous activer la fonctionnalité pour toutes les voitures, uniquement pour les voitures connectées ?   
Afin de les aider à prendre la bonne décision, ils vous demandent des données. Voici les premières analyses auxquelles ils pourraient penser pour amorcer la discussion. 
N'hésitez pas à effectuer les analyses complémentaires que vous jugez pertinentes.   

Quelle part des revenus de notre propriétaire serait potentiellement affectée par cette fonctionnalité ?   
Combien de locations seraient affectées par la fonctionnalité en fonction du seuil et de la portée que nous choisissons ?   
À quelle fréquence les conducteurs sont-ils en retard au pointage suivant ? Quel est l'impact sur le conducteur suivant ?   
Combien de cas problématiques cela permettra-t-il de résoudre en fonction du seuil et de la portée choisis ?   

## Tableau de bord Web   
Commencez par créer un tableau de bord qui aidera l'équipe de gestion produit à répondre aux questions ci-dessus. Vous pouvez utiliser streamlittoute autre technologie de votre choix.   

## Apprentissage automatique - /predictpoint final
En complément de la question ci-dessus, l'équipe de science des données travaille sur l'optimisation des prix . Elle a collecté des données pour proposer des prix optimaux 
aux propriétaires de voitures grâce au machine learning.   

Vous devez fournir au moins un point de terminaison /predict . L'URL complète ressemblerait à ceci : https://your-url.com/predict.   

Ce point de terminaison accepte la méthode POST avec des données d'entrée JSON et doit renvoyer les prédictions. Nous supposons que les entrées seront toujours correctement formatées .
Cela signifie que vous n'avez pas à gérer les erreurs.      

## Page de documentation
Vous devez fournir aux utilisateurs une documentation sur votre API.   

Elle doit être située à l' /docsadresse de votre site web. Si l'on reprend l'exemple d'URL ci-dessus, elle devrait se trouver directement à https://your-url.com/docsl'adresse .   

## Production en ligne
Vous devez héberger votre API en ligne . Nous vous recommandons d'utiliser Hugging Face , car c'est gratuit. Vous pouvez toutefois choisir un autre hébergeur.  

# Livrable 📬
Pour réaliser ce projet, vous devrez livrer :  

Un tableau de bord en production (accessible via une page web par exemple)  
L' intégralité du code est stockée dans un dépôt GitHub . Vous devrez inclure l'URL du dépôt.  
Une API en ligne documentée sur le serveur Hugging Face (ou tout autre fournisseur de votre choix) contenant au moins un /predict point de terminaison respectant la description technique ci-dessus.
Nous devrions pouvoir demander le point de terminaison de l'API /predicten utilisant curl ou python.   

# Partie 1 : Web dashboard

Cette partie correspond au dossier Delay/Getaround_Delay/ dans le dépôt Git.   
Elle propose un dashboard Streamlit pour explorer les retards de location sur la plateforme Getaround.  

Le dashboard est hébergé sur Hugging Face Spaces à l'addresse suivante : https://sophiel12-getaround-delay.hf.space   

Etapes de mise en place :   
 - Créer un Space sur Hugging Face, de type Docker.
 - Ajouter les fichiers : Dockerfile, requirements.txt, le script Streamlit (app.py)

Si vous voulez tester en local, assurez-vous que Docker est démarré   
docker build -t mon-streamlit-app .   
docker run -p 7860:7860 mon-streamlit-app   

# Partie 2 : Machine Learning

Cette partie correspond au dossier Pricing/ dans le dépôt Git.   
Elle propose de créer un modèle d'optimisation des prix et utilise mlflow pour le suivi d’expérience, avec stockage sur AWS (S3 + RDS PostgreSQL).
Elle est déployée sur Hugging Face Spaces également.  

Etapes de mise en place du mlflow :
 - créer un user IAM sur AWS avec les droits AmazonS3FullAccess et AmazonRDSFullAccess et télécharger le fichier .csv contenant les clés d'accès
 - Créer un bucket S3 sur AWS pour stocker les artefacts
 - Créer une base de données PostgreSQL RDS sur AWS
 - Créer un space sur Hugging Face de type Docker
 - Ajouter les fichiers Dockerfile, requirements.txt
 - Mettre les variables dans secrets : AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, BACKEND_STORE_URI (postgresql://{user}:{password}@{endpoint}:5432/{database_name}?sslmode=require), ARTIFACT_STORE_URI (s3://<nom-du-bucket>/mlflow-artifacts/)

# Partie 3 : API

Cette partie correspond au dossier api/ dans le dépôt Git.   
L'API est également hébergée sur Hugging Face Spaces.  
Déployée à l’adresse : https://sophiel12-getaround-pricing.hf.space   
Documentation disponible ici : https://sophiel12-getaround-pricing.hf.space/docs   

Etapes : 
 - Créer un Space sur Hugging Face, de type Docker
 - Ajouter les fichiers : Dockerfile, requirements.txt, app.py, model_local   

Pour tester le fonctionnement de l'API, utiliser le fichier test_api.ipynb







