
# Importe ABC pour créer une classe abstraite
from abc import ABC, abstractmethod

# Importe Path pour manipuler les chemins des dossiers et des fichiers
from pathlib import Path

# Importe Optional pour indiquer qu'un paramètre peut être None
from typing import Optional

# Importe le module qui permet de sauvegarder les résultats
import save_and_export

# Importe la classe qui réalise l'estimation des points 2D
from pose_estimators import Pose_Estimation_2D


# ============================================================
# CLASSE MERE ABSTRAITE
# ============================================================

# ABC indique que cette classe est une classe abstraite
class Base_Choose_Person(ABC):

    # Cette méthode initialise les paramètres de la classe
    def __init__(
        self,
        estimator: Pose_Estimation_2D,  # Modèle chargé de détecter les points 2D
        model_name: str,                # Nom du modèle utilisé
        extension_video: str = ".avi",  # Extension des vidéos
        video_folder_name: str = "videos",  # Nom du dossier des vidéos
        dictionary_keypoints_export: Optional[dict] = None,  # Points à exporter
    ) -> None:

        # Enregistre le modèle d'estimation 2D dans l'objet
        self.estimator = estimator

        # Enregistre le nom du modèle
        self.model_name = model_name

        # Enregistre l'extension des vidéos
        self.extension_video = extension_video

        # Enregistre le nom du dossier contenant les vidéos
        self.video_folder_name = video_folder_name

        # Enregistre les points que l'on souhaite exporter
        self.dictionary_keypoints_export = dictionary_keypoints_export

    # ========================================================
    # METHODE 1 : SELECTION DES TACHES
    # ========================================================

    # Cette méthode récupère les tâches à traiter
    def get_tasks_to_process(
        self,
        folder_to_process: Path,  # Chemin du dossier principal
        list_task_to_process: Optional[list[str]] = None,  # Liste des tâches souhaitées
    ) -> list[Path]:

        # Cherche les dossiers présents dans le dossier principal
        all_tasks = [
            folder
            for folder in folder_to_process.glob("*")

            # Vérifie que l'élément trouvé est un dossier
            if folder.is_dir()

            # Ignore les dossiers User et calibration
            and folder.name not in ["User", "calibration"]
        ]

        # Vérifie si une liste précise de tâches a été donnée
        if list_task_to_process is not None:

            # Crée une liste vide pour stocker les tâches retenues
            filtered_tasks = []

            # Parcourt tous les dossiers trouvés
            for folder in all_tasks:

                # Vérifie si le nom du dossier est dans la liste demandée
                if folder.name in list_task_to_process:

                    # Ajoute cette tâche à la liste des tâches retenues
                    filtered_tasks.append(folder)

                else:
                    # Affiche un message si la tâche n'est pas sélectionnée
                    print(f"Skipping {folder.name}")

            # Retourne uniquement les tâches sélectionnées
            return filtered_tasks

        # Si aucune liste n'est donnée, retourne toutes les tâches
        return all_tasks

    # ========================================================
    # METHODES ABSTRAITES
    # Elles seront définies dans la classe fille
    # ========================================================

    # Cette méthode devra sélectionner la première personne détectée
    @abstractmethod
    def select_main_subject(
        self,
        data_outputs: list[list[dict]],  # Résultats de détection des personnes
        list_name_camera: list[str],     # Noms des caméras utilisées
    ) -> dict:
        pass  # La méthode sera programmée dans la classe fille

    # Cette méthode devra sélectionner la dernière personne détectée
    @abstractmethod
    def select_last_subject(
        self,
        data_outputs: list[list[dict]],  # Résultats de détection des personnes
        list_name_camera: list[str],     # Noms des caméras utilisées
    ) -> dict:
        pass  # La méthode sera programmée dans la classe fille

    # Cette méthode devra sauvegarder les résultats obtenus
    @abstractmethod
    def save_results(
        self,
        task: str,                  # Nom de la tâche traitée
        dict_first_person: dict,    # Données de la première personne
        dict_last_person: dict,     # Données de la dernière personne
        path_export: Path,          # Dossier de sauvegarde de la première personne
        path_export_last_person: Path,  # Dossier de sauvegarde de la dernière personne
    ) -> None:
        pass  # La méthode sera programmée dans la classe fille

    # ========================================================
    # METHODE CONCRETE : TRAITEMENT D'UNE TACHE
    # ========================================================

    # Cette méthode réalise toutes les étapes pour une seule tâche
    def process_single_task(
        self,
        task_folder: Path,             # Dossier de la tâche à traiter
        path_export: Path,             # Dossier de sauvegarde
        path_export_last_person: Path, # Dossier de sauvegarde de la dernière personne
        testing: bool = False,         # Indique si le mode test est activé
    ) -> None:

        # Récupère le nom de la tâche à partir de son dossier
        task = task_folder.name

        # Affiche le nom de la tâche en cours de traitement
        print(f"Processing {task}")

        # Construit le chemin vers le dossier contenant les vidéos
        path_to_video_folder = task_folder / self.video_folder_name

        # Lance l'estimation des poses 2D sur les vidéos
        data_outputs, list_name_camera = self.estimator.process_folder(
            path_to_video_folder=path_to_video_folder,  # Dossier des vidéos
            extension_video=self.extension_video,      # Extension des vidéos
            testing=testing,                           # Mode test ou normal
        )

        # Sélectionne la première personne détectée
        dict_first_person = self.select_main_subject(
            data_outputs, list_name_camera
        )

        # Sélectionne la dernière personne détectée
        dict_last_person = self.select_last_subject(
            data_outputs, list_name_camera
        )

        # Affiche un message indiquant que la sélection est terminée
        print(f"Processing for {task} done")

        # Appelle la méthode qui sauvegarde les deux résultats
        self.save_results(
            task=task,
            dict_first_person=dict_first_person,
            dict_last_person=dict_last_person,
            path_export=path_export,
            path_export_last_person=path_export_last_person,
        )

    # ========================================================
    # METHODE CONCRETE : TRAITEMENT DE TOUTES LES TACHES
    # ========================================================

    # Cette méthode lance le traitement de toutes les tâches
    def run(
        self,
        folder_to_process: Path,  # Dossier principal contenant les tâches
        path_export: Path,        # Dossier de sauvegarde de la première personne
        path_export_last_person: Path,  # Dossier de sauvegarde de la dernière personne
        list_task_to_process: Optional[list[str]] = None,  # Tâches à traiter
        testing: bool = False,    # Active ou non le mode test
    ) -> None:

        # Affiche le chemin du dossier principal
        print(f"Starting processing for folder: {folder_to_process}")

        # Récupère les tâches qui doivent être traitées
        final_tasks = self.get_tasks_to_process(
            folder_to_process,
            list_task_to_process
        )

        # Affiche les noms des tâches retenues
        print(f"Final task to process: {[folder.name for folder in final_tasks]}")

        # Parcourt les tâches une par une
        for task_folder in final_tasks:

            # Lance le traitement complet de la tâche actuelle
            self.process_single_task(
                task_folder=task_folder,
                path_export=path_export,
                path_export_last_person=path_export_last_person,
                testing=testing,
            )


# ============================================================
# CLASSE FILLE CONCRETE
# ============================================================

# Cette classe hérite des méthodes de Base_Choose_Person
class Choose_Person(Base_Choose_Person):

    # Initialise la classe fille
    def __init__(
        self,
        estimator: Pose_Estimation_2D,
        model_name: str,
        extension_video: str = ".avi",
        video_folder_name: str = "videos",
        dictionary_keypoints_export: Optional[dict] = None,
        generate_hdf5: bool = True,  # Active ou désactive la sauvegarde HDF5
    ) -> None:

        # Appelle le constructeur de la classe mère
        # pour initialiser les paramètres communs
        super().__init__(
            estimator=estimator,
            model_name=model_name,
            extension_video=extension_video,
            video_folder_name=video_folder_name,
            dictionary_keypoints_export=dictionary_keypoints_export,
        )

        # Enregistre le choix de sauvegarder ou non les fichiers HDF5
        self.generate_hdf5 = generate_hdf5

    # ========================================================
    # SELECTION DE LA PREMIERE PERSONNE
    # ========================================================

    # Cette méthode sélectionne la première personne détectée
    def select_main_subject(
        self,
        data_outputs: list[list[dict]],
        list_name_camera: list[str],
    ) -> dict:

        # Appelle la méthode de l'estimateur pour organiser les points 2D
        # de la première personne dans un dictionnaire
        return self.estimator.generate_dict_from_inferencer(
            data_outputs,
            list_name_camera,
            self.dictionary_keypoints_export,
        )

    # ========================================================
    # SELECTION DE LA DERNIERE PERSONNE
    # ========================================================

    # Cette méthode sélectionne la dernière personne détectée
    def select_last_subject(
        self,
        data_outputs: list[list[dict]],
        list_name_camera: list[str],
    ) -> dict:

        # Parcourt les résultats de chaque caméra
        last_person_outputs = [
            [
                {
                    # Conserve uniquement la dernière personne [-1]
                    # détectée dans chaque image
                    "predictions": [[frame["predictions"][0][-1]]]
                }

                # Parcourt toutes les images de cette caméra
                for frame in cam_output
            ]

            # Parcourt les résultats de toutes les caméras
            for cam_output in data_outputs
        ]

        # Transforme les résultats de la dernière personne
        # en dictionnaire de points 2D
        return self.estimator.generate_dict_from_inferencer(
            last_person_outputs,
            list_name_camera,
            self.dictionary_keypoints_export,
        )

    # ========================================================
    # SAUVEGARDE DES RESULTATS
    # ========================================================

    # Cette méthode sauvegarde les données des deux personnes
    def save_results(
        self,
        task: str,
        dict_first_person: dict,
        dict_last_person: dict,
        path_export: Path,
        path_export_last_person: Path,
    ) -> None:

        # Vérifie si la sauvegarde HDF5 est activée
        if not self.generate_hdf5:

            # Si elle est désactivée, on quitte la méthode
            return

        # ----------------------------------------------------
        # SAUVEGARDE DE LA PREMIERE PERSONNE
        # ----------------------------------------------------

        # Construit le nom du fichier de la première personne
        filename_first = f"{task}.h5"

        # Ajoute des informations complémentaires au dictionnaire
        dict_first_person["metadata"] = {
            "model": self.model_name,  # Nom du modèle utilisé
            "task": task,              # Nom de la tâche
            "subject_index": 0,        # Indice de la première personne
        }

        # Sauvegarde le dictionnaire dans un fichier HDF5
        save_and_export.save_hdf5(
            dict_first_person,
            path_export,
            filename_first,
        )

        # ----------------------------------------------------
        # SAUVEGARDE DE LA DERNIERE PERSONNE
        # ----------------------------------------------------

        # Construit le nom du fichier de la dernière personne
        filename_last = f"{task}_last_person.h5"

        # Ajoute les informations complémentaires au dictionnaire
        dict_last_person["metadata"] = {
            "model": self.model_name,  # Nom du modèle utilisé
            "task": task,              # Nom de la tâche
            "subject_index": -1,       # Indice de la dernière personne
        }

        # Sauvegarde le dictionnaire dans un fichier HDF5
        save_and_export.save_hdf5(
            dict_last_person,
            path_export_last_person,
            filename_last,
        )

        # Affiche un message pour confirmer la fin de la sauvegarde
        print(f"Processing first and last person data for {task} done")
