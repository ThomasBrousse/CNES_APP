import csv
from .question import Question
from .result import Result
from ..filepath_handler import FilePathHandler

class Quiz:
    """
    Classe Quiz : gère le chargement des questions, les réponses et le score.
    """
    def __init__(self):
        self.questions = []  # Liste de Question
        self.results = []    # Liste de Result

    def load_from_csv(self, csv_file=None):
        """
        Charge les questions depuis un fichier CSV.
        Format de CSV attendu : question;possibilités : choix1;choix2;choix3 ... ;reponse;theme

        Args :
            str csv_file : filepath du csv de lecture
        """
        if csv_file is None:
            csv_file = FilePathHandler.get_quiz_input_csv()

        self.questions.clear()
        with open(csv_file, newline='', encoding='utf-8') as f:
            reader = csv.reader(f, delimiter=';')
            next(reader, None)  # Skip le header
            for row in reader:
                if len(row) != 4:
                    continue  # Ignorer les lignes mal formées
                text = row[0]
                choices = row[1].split(";")
                answer = row[2]
                theme = row[3]
                self.questions.append(Question(text, choices, answer, theme))

    def calculate_score(self):
        """
        Calcule le score total basé sur les résultats stockés

        Returns :
            (int) score : Nombre de questions correctes/nombre total de questions
        """
        return sum(result.correct for result in self.results)

    def answer_question(self, question_index, response):
        """
        Enregistre la réponse d'une question et crée un l'objet Result correspondant

        Args :
            (int) question_index    : index de la question
            (str) response          : réponse de l'utilisateur
        """
        question = self.questions[question_index]
        correct = question.is_correct(response)
        result = Result(question.text, response, correct, question.theme)
        self.results.append(result)

    def save_results_to_csv(self, user, csv_file=None):
        """
        Sauvegarde les résultats du quiz pour un utilisateur dans un fichier CSV
        Format CSV : question_text;correct;theme;username
        
        Args : 
            (User) user     : Utilisateur concerné
            (str) csv_file  : filepath csv écriture
        """
        if csv_file is None:
            csv_file = FilePathHandler.get_quiz_results_csv()

        with open(csv_file, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=";")
            for result in self.results:
                writer.writerow([result.question_text, result.correct, result.theme, user.username])