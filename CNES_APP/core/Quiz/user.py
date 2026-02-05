class User:
    """
    Représente un utilisateur du quiz
    Args:
        (str) username : nom d'utilisateur
    """
    def __init__(self, username):
        self.username = username
        self.answers = {}  # {question_text: response}
        self.has_exported = False  # Track if results have been exported

    def answer(self, question_text, response):
        """
        Stocke la réponse donnée par l'utilisateur

        Args:
            (str) question_text : texte de la question
            (str) response : réponse donnée
        """
        self.answers[question_text] = response
