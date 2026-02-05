class Result:
    """
    Représente le résultat d'une question :
    
    Args :
        (str) question_text 
        (str) user_response
        (bool) correct 
        (str) theme
    """
    def __init__(self, question_text, user_response, correct, theme):
        self.question_text = question_text
        self.user_response = user_response
        self.correct = correct
        self.theme = theme
