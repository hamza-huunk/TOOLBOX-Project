from abc import ABC, abstractmethod  # Importe les outils pour créer une classe abstraite (ABC) et des méthodes obligatoires (@abstractmethod)
from pathlib import Path  # Importe Path pour manipuler proprement les chemins de fichiers et dossiers
from typing import Optional  # Permet d'indiquer qu'un paramètre peut être d'un certain type ou valoir None
import numpy as np  # Importe NumPy (renommé np) pour manipuler les tableaux numériques et valeurs NaN
import save_and_export  # Importe le module local qui gère la sauvegarde des fichiers HDF5 (.h5)


class Base_Choose_Person(ABC):  # Déclare la classe mère abstraite (ne peut pas être instanciée directement)
    """
    Classe mère abstraite définissant le squelette de sélection des sujets
    uniquement à partir des points 2D déjà détectés (sans relancer les vidéos).
    """

    def __init__(  # Constructeur exécuté lors de la création d'une classe fille
        self,  # Référence vers l'objet courant
        model_name: str,  # Nom du modèle utilisé (ex. "rtmpose"), stocké plus tard dans metadata
        dictionary_keypoints_export: Optional[dict] = None,  # Dictionnaire optionnel {id: "nom_articulation"} (None par défaut)
    ) -> None:  # Indique que le constructeur ne retourne aucune valeur
        self.model_name = model_name  # Enregistre le nom du modèle dans l'attribut d'instance self.model_name
        self.dictionary_keypoints_export = dictionary_keypoints_export  # Enregistre le dictionnaire des points clés dans l'objet

    def get_tasks_to_process(  # Méthode utilitaire pour lister les dossiers de tâches à traiter
        self,  # Référence vers l'objet courant
        folder_to_process: Path,  # Dossier racine contenant les sous-dossiers de tâches
        list_task_to_process: Optional[list[str]] = None,  # Liste optionnelle des noms de tâches à garder (None = toutes)
    ) -> list[Path]:  # Retourne une liste d'objets Path (un par dossier de tâche retenu)
        """Liste et filtre les sous-dossiers de tâches à analyser (hors User et calibration)."""
        all_tasks = [  # Initialise la liste de tous les sous-dossiers valides par compréhension de liste
            folder  # Élément ajouté à la liste all_tasks
            for folder in folder_to_process.glob("*")  # Parcourt tout ce qui se trouve dans folder_to_process
            if folder.is_dir() and folder.name not in ["User", "calibration"]  # Ne garde que les dossiers, en excluant "User" et "calibration"
        ]  # Fin de la liste all_tasks

        if list_task_to_process is not None:  # Vérifie si l'utilisateur a fourni un filtre de tâches précis
            filtered_tasks = []  # Crée une liste vide qui contiendra uniquement les tâches autorisées
            for folder in all_tasks:  # Parcourt chaque dossier trouvé dans all_tasks
                if folder.name in list_task_to_process:  # Vérifie si le nom du dossier figure dans la liste demandée
                    filtered_tasks.append(folder)  # Ajoute le dossier à la liste filtrée
                else:  # Sinon (le dossier n'est pas dans la liste)
                    print(f"Skipping {folder.name} as it is not in the list of tasks to process.")  # Affiche un message indiquant que la tâche est ignorée
            return filtered_tasks  # Retourne uniquement les tâches filtrées

        return all_tasks  # Si aucun filtre n'est fourni, retourne tous les dossiers de tâches trouvés

    # --- Méthodes abstraites à implémenter dans les classes filles ---

    @abstractmethod  # Rend la méthode obligatoire dans toute classe fille qui hérite de Base_Choose_Person
    def select_main_subject(  # Signature de la méthode chargée de récupérer le premier sujet
        self,  # Référence vers l'objet courant
        data_outputs: list[list[dict]],  # Points 2D bruts structurés par caméra puis par image (frame)
        list_name_camera: list[str],  # Liste des noms des caméras dans le même ordre que data_outputs
    ) -> dict:  # Doit retourner un dictionnaire structuré {caméra: {articulation: tableau (N, 3)}}
        """Sélectionne la première personne détectée (indice [0]) depuis les points 2D."""
        pass  # Corps vide : l'implémentation réelle se fait dans la classe fille

    @abstractmethod  # Rend la méthode obligatoire dans toute classe fille
    def select_last_subject(  # Signature de la méthode chargée de récupérer le dernier sujet
        self,  # Référence vers l'objet courant
        data_outputs: list[list[dict]],  # Points 2D bruts structurés par caméra puis par image
        list_name_camera: list[str],  # Liste des noms des caméras dans le même ordre que data_outputs
    ) -> dict:  # Doit retourner un dictionnaire structuré {caméra: {articulation: tableau (N, 3)}}
        """Sélectionne la dernière personne détectée (indice [-1]) depuis les points 2D."""
        pass  # Corps vide : l'implémentation réelle se fait dans la classe fille

    @abstractmethod  # Rend la méthode obligatoire dans toute classe fille
    def save_results(  # Signature de la méthode chargée d'enregistrer les résultats
        self,  # Référence vers l'objet courant
        task: str,  # Nom de la tâche traitée (sert à nommer les fichiers)
        dict_first_person: dict,  # Dictionnaire des points 2D de la première personne ([0])
        dict_last_person: dict,  # Dictionnaire des points 2D de la dernière personne ([-1])
        path_export: Path,  # Dossier de sortie pour la première personne
        path_export_last_person: Path,  # Dossier de sortie pour la dernière personne
    ) -> None:  # Ne retourne rien (action de sauvegarde uniquement)
        """Sauvegarde les dictionnaires 2D de la première et de la dernière personne."""
        pass  # Corps vide : l'implémentation réelle se fait dans la classe fille

    # --- Méthodes concrètes d'orchestration (patron Template Method) ---

    def process_single_task(  # Enchaîne toutes les étapes pour une seule tâche donnée
        self,  # Référence vers l'objet courant
        task: str,  # Nom de la tâche en cours
        data_outputs: list[list[dict]],  # Données brutes de détection 2D pour cette tâche
        list_name_camera: list[str],  # Noms des caméras associées aux données
        path_export: Path,  # Dossier où exporter le fichier de la 1re personne
        path_export_last_person: Path,  # Dossier où exporter le fichier de la dernière personne
    ) -> tuple[dict, dict]:  # Retourne un couple contenant (dict_first_person, dict_last_person)
        """Exécute le choix des sujets et la sauvegarde pour une tâche à partir des points 2D."""
        print(f"Processing {task}")  # Affiche le début du traitement de la tâche

        dict_first_person = self.select_main_subject(data_outputs, list_name_camera)  # Extrait les points 2D de la 1re personne ([0])
        dict_last_person = self.select_last_subject(data_outputs, list_name_camera)  # Extrait les points 2D de la dernière personne ([-1])
        print(f"Processing for {task} done")  # Confirme dans la console que la sélection est terminée

        self.save_results(  # Appelle la méthode de sauvegarde définie dans la classe fille
            task=task,  # Transmet le nom de la tâche
            dict_first_person=dict_first_person,  # Transmet les données de la 1re personne
            dict_last_person=dict_last_person,  # Transmet les données de la dernière personne
            path_export=path_export,  # Transmet le dossier de sortie de la 1re personne
            path_export_last_person=path_export_last_person,  # Transmet le dossier de sortie de la dernière personne
        )  # Fin de l'appel à save_results
        return dict_first_person, dict_last_person  # Renvoie les deux dictionnaires pour permettre leur inspection ou réutilisation

    def run(  # Point d'entrée principal pour traiter plusieurs tâches d'un coup
        self,  # Référence vers l'objet courant
        tasks_data_2d: dict[str, tuple[list[list[dict]], list[str]]],  # Dictionnaire associant chaque nom de tâche au couple (data_outputs, list_name_camera)
        path_export: Path,  # Dossier de sauvegarde pour la 1re personne
        path_export_last_person: Path,  # Dossier de sauvegarde pour la dernière personne
        list_task_to_process: Optional[list[str]] = None,  # Liste optionnelle des tâches à traiter (None = toutes)
    ) -> None:  # Ne retourne rien
        """
        Lance la sélection de sujets sur un dictionnaire de tâches déjà estimées en 2D.

        tasks_data_2d : {
            "nom_tache": (data_outputs, list_name_camera),
            ...
        }
        """
        print("Starting subject selection from 2D points...")  # Annonce le démarrage du traitement global
        for task, (data_outputs, list_name_camera) in tasks_data_2d.items():  # Parcourt chaque tâche et décompose son couple (points 2D, noms des caméras)
            if list_task_to_process is not None and task not in list_task_to_process:  # Si un filtre existe et que cette tâche n'en fait pas partie
                print(f"Skipping {task} as it is not in the list of tasks to process.")  # Informe que la tâche est sautée
                continue  # Passe immédiatement à la tâche suivante dans la boucle

            self.process_single_task(  # Lance le traitement complet sur la tâche courante
                task=task,  # Nom de la tâche courante
                data_outputs=data_outputs,  # Points 2D de la tâche courante
                list_name_camera=list_name_camera,  # Noms des caméras de la tâche courante
                path_export=path_export,  # Dossier de sortie pour la 1re personne
                path_export_last_person=path_export_last_person,  # Dossier de sortie pour la dernière personne
            )  # Fin de l'appel à process_single_task


class Choose_Person(Base_Choose_Person):  # Déclare la classe fille concrète héritant de Base_Choose_Person
    """
    Classe fille concrète implémentant la sélection du premier sujet ([0]),
    du dernier sujet ([-1]) et leur exportation au format HDF5 (.h5)
    directement à partir des points 2D.
    """

    def __init__(  # Constructeur de la classe fille Choose_Person
        self,  # Référence vers l'objet courant
        model_name: str,  # Nom du modèle transmis à la classe mère
        dictionary_keypoints_export: Optional[dict] = None,  # Dictionnaire optionnel des noms d'articulations transmis à la classe mère
        generate_hdf5: bool = True,  # Interrupteur : True pour écrire les fichiers .h5, False pour ne rien enregistrer sur disque
    ) -> None:  # Ne retourne rien
        super().__init__(  # Appelle le constructeur de la classe mère (Base_Choose_Person)
            model_name=model_name,  # Initialise self.model_name
            dictionary_keypoints_export=dictionary_keypoints_export,  # Initialise self.dictionary_keypoints_export
        )  # Fin de l'appel au constructeur parent
        self.generate_hdf5 = generate_hdf5  # Stocke l'option d'export HDF5 dans l'instance

    def _extract_subject_dict(  # Méthode interne (préfixée _) qui extrait et reformate un sujet donné (0 ou -1)
        self,  # Référence vers l'objet courant
        data_outputs: list[list[dict]],  # Points 2D bruts par caméra et par image
        list_name_camera: list[str],  # Noms des caméras correspondants
        subject_index: int,  # Indice de la personne à extraire (0 pour la 1re, -1 pour la dernière)
    ) -> dict:  # Retourne {nom_camera: {nom_articulation: tableau NumPy (nb_frames, 3)}}
        """
        Convertit les points 2D bruts d'un sujet (subject_index : 0 ou -1)
        en dictionnaire structuré par caméra et par articulation : {cam: {keypoint: (N, 3)}}.
        """
        dict_out: dict[str, dict] = {}  # Crée le dictionnaire final vide qui regroupera toutes les caméras
        keypoint_names = (  # Détermine les noms des articulations à utiliser
            list(self.dictionary_keypoints_export.values())  # Récupère uniquement les noms (valeurs) du dictionnaire fourni
            if self.dictionary_keypoints_export  # Si dictionary_keypoints_export a été fourni et n'est pas vide
            else None  # Sinon, laisse à None (on générera des noms automatiques plus bas)
        )  # Fin de l'affectation de keypoint_names

        for cam_name, cam_output in zip(list_name_camera, data_outputs):  # Parcourt chaque caméra en associant son nom à sa liste de frames
            if not cam_output:  # Vérifie si la liste de frames de cette caméra est vide
                dict_out[cam_name] = {}  # Associe un dictionnaire vide à cette caméra
                continue  # Passe directement à la caméra suivante

            # Récupère le nombre de keypoints depuis la première frame valide
            first_preds = cam_output[0]["predictions"][0]  # Accède à la liste des personnes détectées dans la toute première image
            nb_keypoints = len(first_preds[subject_index]["keypoints"])  # Compte combien de points clés possède la personne ciblée
            names = (  # Définit la liste définitive des noms d'articulations
                keypoint_names  # Utilise les noms fournis par l'utilisateur
                if keypoint_names is not None  # Si keypoint_names n'est pas None
                else [f"kp_{i}" for i in range(nb_keypoints)]  # Sinon génère des noms génériques : "kp_0", "kp_1", ...
            )  # Fin de l'affectation de names

            nb_frames = len(cam_output)  # Calcule le nombre total d'images (frames) pour cette caméra
            cam_dict = {name: np.full((nb_frames, 3), np.nan, dtype=np.float64) for name in names}  # Crée un tableau (nb_frames, 3) rempli de NaN (u, v, confiance) pour chaque articulation

            for f_idx, frame in enumerate(cam_output):  # Parcourt chaque image en récupérant son indice (f_idx) et son contenu (frame)
                persons = frame["predictions"][0]  # Récupère la liste de toutes les personnes détectées sur cette image
                if not persons:  # Si aucune personne n'a été détectée sur cette image
                    continue  # Laisse la ligne à [NaN, NaN, NaN] et passe à l'image suivante
                person = persons[subject_index]  # Sélectionne la personne voulue (0 = première, -1 = dernière)
                kps = person["keypoints"]  # Extrait la liste des coordonnées [u, v] de cette personne
                scores = person["keypoint_scores"]  # Extrait la liste des scores de confiance associés à chaque point

                for kp_idx, name in enumerate(names):  # Parcourt chaque articulation avec son indice (kp_idx) et son nom
                    if kp_idx < len(kps):  # Vérifie que l'indice ne dépasse pas le nombre de points réellement disponibles
                        u, v = kps[kp_idx][:2]  # Extrait les deux coordonnées pixels u (x) et v (y) du point clé
                        conf = scores[kp_idx]  # Extrait le score de confiance correspondant à ce point clé
                        cam_dict[name][f_idx] = [u, v, conf]  # Écrit [u, v, conf] à la ligne f_idx du tableau de cette articulation

            dict_out[cam_name] = cam_dict  # Enregistre le dictionnaire des articulations sous la clé de la caméra courante

        return dict_out  # Retourne le dictionnaire complet structuré pour toutes les caméras

    def select_main_subject(  # Implémente la méthode abstraite pour la 1re personne
        self,  # Référence vers l'objet courant
        data_outputs: list[list[dict]],  # Points 2D bruts par caméra et par image
        list_name_camera: list[str],  # Noms des caméras correspondants
    ) -> dict:  # Retourne le dictionnaire 2D formaté de la 1re personne
        """Sélectionne la première personne détectée (indice [0])."""
        return self._extract_subject_dict(data_outputs, list_name_camera, subject_index=0)  # Réutilise _extract_subject_dict en ciblant l'indice 0

    def select_last_subject(  # Implémente la méthode abstraite pour la dernière personne
        self,  # Référence vers l'objet courant
        data_outputs: list[list[dict]],  # Points 2D bruts par caméra et par image
        list_name_camera: list[str],  # Noms des caméras correspondants
    ) -> dict:  # Retourne le dictionnaire 2D formaté de la dernière personne
        """Sélectionne la dernière personne détectée (indice [-1])."""
        return self._extract_subject_dict(data_outputs, list_name_camera, subject_index=-1)  # Réutilise _extract_subject_dict en ciblant l'indice -1

    def save_results(  # Implémente la méthode abstraite de sauvegarde en HDF5
        self,  # Référence vers l'objet courant
        task: str,  # Nom de la tâche traitée
        dict_first_person: dict,  # Dictionnaire de la 1re personne
        dict_last_person: dict,  # Dictionnaire de la dernière personne
        path_export: Path,  # Dossier de sortie pour la 1re personne
        path_export_last_person: Path,  # Dossier de sortie pour la dernière personne
    ) -> None:  # Ne retourne rien
        """Sauvegarde les dictionnaires 2D de la 1re et de la dernière personne en .h5."""
        if not self.generate_hdf5:  # Vérifie si l'export HDF5 est désactivé
            return  # Quitte immédiatement la méthode sans écrire aucun fichier

        # Sauvegarde de la première personne (<tache>.h5)
        filename_first = f"{task}.h5"  # Construit le nom du fichier pour la 1re personne (ex. "marche.h5")
        dict_first_person["metadata"] = {  # Ajoute une clé d'étiquette "metadata" au dictionnaire de la 1re personne
            "model": self.model_name,  # Enregistre le nom du modèle utilisé
            "task": task,  # Enregistre le nom de la tâche
            "subject_index": 0,  # Indique qu'il s'agit du sujet d'indice 0 (premier)
        }  # Fin du dictionnaire metadata de la 1re personne
        save_and_export.save_hdf5(dict_first_person, path_export, filename_first)  # Enregistre le fichier .h5 de la 1re personne sur le disque

        # Sauvegarde de la dernière personne (<tache>_last_person.h5)
        filename_last = f"{task}_last_person.h5"  # Construit le nom du fichier pour la dernière personne (ex. "marche_last_person.h5")
        dict_last_person["metadata"] = {  # Ajoute une clé d'étiquette "metadata" au dictionnaire de la dernière personne
            "model": self.model_name,  # Enregistre le nom du modèle utilisé
            "task": task,  # Enregistre le nom de la tâche
            "subject_index": -1,  # Indique qu'il s'agit du sujet d'indice -1 (dernier)
        }  # Fin du dictionnaire metadata de la dernière personne
        save_and_export.save_hdf5(dict_last_person, path_export_last_person, filename_last)  # Enregistre le fichier .h5 de la dernière personne sur le disque
        print(f"Processing first and last person data for {task} done")  # Confirme dans la console que les deux fichiers ont été traités et sauvegardés