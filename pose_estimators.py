from abc import ABC, abstractmethod
from pathlib import Path
import time
import cv2
import numpy as np

class EstimationPoint2D(ABC):
    """
    Classe mère abstraite définissant l'interface commune et les traitements vidéo
    pour tous les modèles d'estimation de pose 2D (RTMPose, SynthPose, etc.).
    """

    def init(
        self,
    ):
    @abstractmethod
    def detect_pose_image(self) :
            """
            Détecte les personnes et estime leurs points clés 2D sur une image RGB.
            Doit être obligatoirement implémentée par chaque classe fille.
            """
            pass
class RTMPoseEstimator(EstimationPoint2D):
    """Classe fille implémentant la détection 2D rapide via rtmlib (ONNX Runtime)."""

    def init(
        self
    ):
    def detect_pose_image(self):
            """Exécute l'inférence RTMPose WholeBody sur une image RGB."
            """
class SynthPoseEstimator(EstimationPoint2D):
    """Classe fille implémentant la détection 2D via HuggingFace (RT-DETR + ViTPose)."""

    def init(
        self
    ):

    def detect_pose_image(self):
            """Exécute l'inférence SynthPose sur une image RGB."
            """

    def generate_dict_from_inferencer(
    );
    def generate_dict_from_inferencer_multiperson(
    );