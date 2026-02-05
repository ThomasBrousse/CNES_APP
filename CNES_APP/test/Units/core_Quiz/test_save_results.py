import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from core.Quiz.quiz import Quiz
from core.Quiz.user import User
from core.filepath_handler import FilePathHandler

quiz = Quiz()

print("\n----------TEST DE LA METHODE : quiz.save_results_to_csv() ----------\n")
# Charger les questions depuis le CSV (filepath = data/input/Quizz.csv)
csv_file_input = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'input', 'Quizz.csv')
quiz.load_from_csv(csv_file_input)

# Créer utilisateur
user = User("TestUser_2")

# Simuler des réponses
answers = ["1961", "4", "2022", "Diamant", "1965", "25 décembre 2021", "2011", "3"]
for index, answer in enumerate(answers):
    user.answer(quiz.questions[index].text, answer)
    quiz.answer_question(index, answer)

# Chemin vers le fichier CSV de sortie (filepath = data/output/Quizz_Results.csv)
csv_file_output = FilePathHandler.get_quiz_results_csv()

# Sauvegarder les résultats
quiz.save_results_to_csv(user, csv_file_output)

print("Résultats sauvegardés dans le fichier.")
print("Voir le fichier à : data\output\Quizz_Results.csv\n")