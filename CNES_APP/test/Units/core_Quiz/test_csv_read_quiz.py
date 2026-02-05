import sys
import os

# Add the project root to sys.path to allow imports from core
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from core.Quiz.quiz import Quiz

quiz = Quiz()

# Chemin vers le fichier CSV
csv_file = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'input', 'Quizz.csv')

# Charger les questions depuis le CSV
quiz.load_from_csv(csv_file)

# Vérifier que des questions ont été chargées
if not quiz.questions:
    print("Erreur : Aucune question chargée depuis le CSV.")

print("\n----------TEST DE LA METHODE : quiz.load_from_csv() ----------\n")
print(f"Nombre de questions chargées : {len(quiz.questions)}\n")

# Afficher les questions chargées pour vérification
for i, question in enumerate(quiz.questions):
    print(f"Question {i+1}: {question.text}")
    print(f"  Choix: {question.choices}")
    print(f"  Réponse correcte: {question.answer}")
    print(f"  Thème: {question.theme}")
    print()

# Vérifier que chaque question a les attributs requis
for question in quiz.questions:
    if not question.text or not question.choices or not question.answer or not question.theme:
        print("Erreur : Une question est incomplète.")