class Question:
    """
    Classe pour les questions du quiz :
    Args :
        (str) text      : texte de la question
        (list) choices  : liste de réponses possibles
        (str) answer    : réponse correcte
        (str) theme     : thème de la question
    """
    def __init__(self, text, choices, answer, theme):
        self.text = text
        self.choices = choices
        self.answer = answer
        self.theme = theme

    def is_correct(self, response):
        """
        Check si la réponse est correcte

        Args :
            (str) response : Réponse donnée par l'utilisateur
        Returns : 
            (bool) : True si la réponse est bonne, False sinon
        """
        return response == self.answer  #Check si la réponse est bonne
