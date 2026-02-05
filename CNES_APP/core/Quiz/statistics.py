import csv
from collections import defaultdict
from ..filepath_handler import FilePathHandler

class Statistics:
    """
    Méthodes d'analyse les résultats des utilisateurs
    """

    @staticmethod
    def score_by_theme(results):
        """
        Retourne un dictionnaire de scores par thèmes

        Args :
            (list[Result]) results : Liste d'objets Result
        Returns :
            (dict[str, int]): dictionnaire avec les thèmes comme clés et les scores comme valeurs
        """
        theme_scores = defaultdict(int)
        for res in results:
            if res.correct:
                theme_scores[res.theme] += 1
        return dict(theme_scores)

    @staticmethod
    def overall_accuracy(results):
        """
        Retourne le pourcentage (%int) : réponses correctes / total questions

        Args:
            (list[Result]) results : Liste d'objets Result
        Returns:
            (int) : Pourcentage de réponses correctes
        """
        if not results:
            return 0
        correct_count = sum(res.correct for res in results)
        return (correct_count / len(results)) * 100

    @staticmethod
    def load_scores_from_csv(csv_path):
        """
        Lit le CSV des résultats et retourne un dictionnaire des scores des différents utilisateur

        Args:
            (str) csv_path : filepath vers le fichier CSV 
        Returns:
            (dict[str, int]) : dictionnaire des scores par utilisateur
        """
        user_scores = defaultdict(int)
        try:
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file, delimiter=';')
                for row in reader:
                    if len(row) >= 4:
                        question, correct_str, theme, user = row[0], row[1], row[2], row[3]
                        if correct_str.lower() == 'true':
                            user_scores[user] += 1
        except FileNotFoundError:
            print(f"Fichier {csv_path} non trouvé.")
        except Exception as e:
            print(f"Erreur lors de la lecture du fichier : {e}")
        return dict(user_scores)
