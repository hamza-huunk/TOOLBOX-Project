import sys  # Importe le module système (donne notamment accès à sys.modules, la liste des modules chargés en mémoire)
import types  # Importe le module types pour créer dynamiquement un faux module vide
from pathlib import Path  # Importe Path pour manipuler proprement les chemins de dossiers

# Évite une erreur si save_and_export.py n'est pas dans le même dossier
sys.modules.setdefault("save_and_export", types.ModuleType("save_and_export"))  # Enregistre un module factice "save_and_export" uniquement s'il n'est pas déjà chargé

from base_choose_person import Choose_Person  # Importe la classe Choose_Person depuis le fichier base_choose_person.py

# 1. Entrées minimales : 1 point (le nez) et 1 caméra
keypoints_dict = {0: "nose"}  # Définit un dictionnaire associant l'indice 0 au nom d'articulation "nose"
list_name_camera = ["cam_1"]  # Définit la liste contenant le nom d'une seule caméra ("cam_1")

# 2. On crée 3 fausses personnes sur 1 seule image
personne_1 = {"keypoints": [[10.0, 20.0]], "keypoint_scores": [0.9]}  # première -> [0] : coordonnées (x=10, y=20) et score de confiance 0.9
personne_2 = {"keypoints": [[100.0, 150.0]], "keypoint_scores": [0.8]}  # milieu -> ignorée : coordonnées (x=100, y=150) et score de confiance 0.8
personne_3 = {"keypoints": [[300.0, 400.0]], "keypoint_scores": [0.5]}  # dernière -> [-1] : coordonnées (x=300, y=400) et score de confiance 0.5

data_outputs = [  # Crée la structure globale des détections 2D (une sous-liste par caméra)
    [  # cam_1 : liste de toutes les images (frames) vues par la caméra 1
        {"predictions": [[personne_1, personne_2, personne_3]]}  # image 0 : dictionnaire au format MMPose contenant les 3 personnes détectées
    ]  # Fin de la liste des images de cam_1
]  # Fin de data_outputs

# 3. Création de Choose_Person (generate_hdf5=False pour ne rien enregistrer sur le disque)
chooser = Choose_Person(  # Instancie un objet Choose_Person stocké dans la variable chooser
    model_name="test",  # Donne un nom fictif au modèle (utile pour les métadonnées si la sauvegarde était active)
    dictionary_keypoints_export=keypoints_dict,  # Transmet le dictionnaire des noms d'articulations ({0: "nose"})
    generate_hdf5=False,  # Désactive l'écriture de fichiers .h5 sur le disque pour ce test
)  # Fin de la création de l'objet chooser

# 4. Exécution du tri
dict_first, dict_last = chooser.process_single_task(  # Appelle le traitement d'une tâche et récupère les deux dictionnaires retournés (1re et dernière personne)
    task="test_simple",  # Nom de la tâche fictive affichée dans la console
    data_outputs=data_outputs,  # Passe les fausses détections 2D créées à l'étape 2
    list_name_camera=list_name_camera,  # Passe la liste des noms de caméras (["cam_1"])
    path_export=Path("./export_first"),  # Chemin de sortie fictif pour la 1re personne (non utilisé ici car generate_hdf5=False)
    path_export_last_person=Path("./export_last"),  # Chemin de sortie fictif pour la dernière personne (non utilisé ici)
)  # Fin de l'appel à process_single_task

# 5. Affichage direct du résultat
print("Première personne :", dict_first["cam_1"]["nose"])  # Affiche le tableau NumPy [[u, v, conf]] du nez de la 1re personne (attendu : [[10., 20., 0.9]])
print("Dernière personne :", dict_last["cam_1"]["nose"])  # Affiche le tableau NumPy [[u, v, conf]] du nez de la dernière personne (attendu : [[300., 400., 0.5]])