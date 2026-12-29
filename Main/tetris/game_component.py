"""
Classe de base abstraite pour les composants du jeu.

Cette classe fournit une interface commune pour tous les composants
qui nécessitent une mise à jour temporelle et une réinitialisation.
"""

from abc import ABC, abstractmethod


class GameComponent(ABC):
    """Classe de base abstraite pour les composants du jeu.

    Les composants qui héritent de cette classe doivent:
    - Être mis à jour avec un delta de temps (update)
    - Être réinitialisés (reset)
    - Fournir des informations (get_info)
    - Partager une structure commune

    C'est une classe abstraite : elle ne peut pas être instanciée directement.
    """

    @abstractmethod
    def update(self, dt):
        """Met à jour le composant avec un delta de temps.

        Cette méthode est abstraite et doit être redéfinie par les sous-classes.

        Args:
            dt (float): Delta de temps en secondes
        """
        pass

    @abstractmethod
    def reset(self):
        """Réinitialise le composant à son état initial.

        Cette méthode est abstraite et doit être redéfinie par les sous-classes.
        """
        pass

    def get_info(self):
        """Retourne des informations sur le composant.

        Cette méthode fournit une implémentation par défaut qui peut être
        redéfinie par les sous-classes pour fournir des informations spécifiques.

        Returns:
            dict: Dictionnaire contenant les informations du composant
        """
        return {"type": self.__class__.__name__}
