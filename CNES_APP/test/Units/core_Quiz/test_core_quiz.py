import sys
import os

# Add the project root to sys.path to allow imports from core
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from core.Quiz.question import Question
from core.Quiz.quiz import Quiz
from core.Quiz.user import User
from core.Quiz.result import Result
from core.Quiz.statistics import Statistics

#Instance objet Quiz
quiz = Quiz()

#Questions du quiz csv
quiz.questions = [
    Question("En quelle année le CNES a-t-il été créé ?", ["1958", "1961", "1963", "1964"], "1961", "CNES"),
    Question("Sur combien de centres est implanté le CNES ?", ["3", "4", "5"], "4", "CNES"),
    Question("En quelle année a eu lieu le premier vol du lanceur VEGA-C ?", ["2017", "2020", "2022"], "2022", "CSG"),
    Question("Quel a été le premier lanceur tiré depuis le CSG ?", ["Topaze", "Diamant", "Fusée Sonde", "Diamant"], "Diamant", "CSG"),
    Question("En quelle année fut créée la base du CSG ?", ["1963", "1964", "1965"], "1965", "CSG"),
    Question("Le satellite James Webb a été lancé le :", ["23 décembre 2021", "24 décembre 2021", "25 décembre 2021"], "25 décembre 2021", "CSG"),
    Question("Le premier lancement Soyuz en Guyane eut lieu en :", ["2009", "2010", "2011"], "2011", "CSG"),
    Question("Combien d'îles composent les îles du salut ?", ["2", "3", "4"], "3", "GUYANE"),
]

#Création du user
user = User("TestUser")

#Simulation des réponses
answers = ["1958", "4", "2022", "Diamant", "1965", "25 décembre 2021", "2011", "3"]  # 1ere et 4eme réponse fausse

for index, answer in enumerate(answers):
    user.answer(quiz.questions[index].text, answer) #Attribue les réponses à l'user
    quiz.answer_question(index, answer) #Attribue les réponses et créé le Result de l'utilisateur

#Affichage de tous les résultats
print("\n----------TEST DE core/Quiz par : test_core.py ----------")
print("\nRésultats du quiz pour l'utilisateur :", user.username)
for result in quiz.results:
    status = "Correct" if result.correct else "Faux"
    print(f"Question: {result.question_text} | Réponse: {result.user_response} | {status} | Thème: {result.theme}")

#Calcul du score 
score_total = quiz.calculate_score()
print(f"\nScore total : {score_total} / {len(quiz.questions)}")

#Bonnes réponses par thème
theme_scores = Statistics.score_by_theme(quiz.results)
print("\nScore par thème :", theme_scores)

#% global de bonnes réponses
accuracy = Statistics.overall_accuracy(quiz.results)
print(f"Précision globale : {accuracy:.2f}%")