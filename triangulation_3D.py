from abc import ABC, abstractmethod
from itertools import combinations
from pathlib import Path
from typing import Optional
import os
import shutil

import cv2
import ezc3d
import numpy as np
import toml
from Pose2Sim import Pose2Sim


class BasePose3DTriangulator(ABC):
    """
    Classe mère abstraite définissant l'interface commune et les traitements utilitaires
    pour tous les algorithmes de triangulation 3D (Pose2Sim, RANSAC, etc.).
    """

    def __init__(self, *args, **kwargs):
        """Initialise la triangulation."""

    def get_camera_configurations(self, *args, **kwargs):
        """Extrait les configurations de caméras depuis le fichier de calibration."""
        return None

    def load_camera_parameters(self, *args, **kwargs):
        """Charge les paramètres des caméras."""
        return None

    @staticmethod
    def export_to_c3d(*args, **kwargs):
        """Exporte les trajectoires 3D (nb_frames, nb_points, 3) en fichier .c3d (en mm)."""
        return None

    @abstractmethod
    def process_camera_configuration(self, *args, **kwargs):
        """
        Triangule une liste de fichiers .h5 pour une configuration de caméras donnée.
        Doit être obligatoirement implémentée par chaque classe fille.
        """
        raise NotImplementedError

    def triangulate_folder(self, *args, **kwargs):
        """Point d'entrée unique : parcourt les configurations de caméras et les essais."""
        return None


class Pose2SimTriangulator(BasePose3DTriangulator):
    """Classe fille implémentant la triangulation 3D via Pose2Sim (JSON temporaires + Config.toml)."""

    def __init__(
        self,
    ):
        pass

    def process_camera_configuration(
        self,

    ):
     


class RansacTriangulator(BasePose3DTriangulator):
    """Classe fille implémentant la triangulation directe RANSAC + DLT pondérée (SVD) en mémoire."""

    def __init__(
        self,
       
    ):
        pass

    def process_camera_configuration(
        self,
    ):
     
