"""
Service IA pour l'analyse de symptômes et suggestions de prescription
Architecture prête pour intégration avec OpenAI ou modèle local

Usage futur:
    from services.ai_prescription import AIPrescritionService
    service = AIPrescriptionService(api_key="your-key", model="gpt-4")
    result = service.analyze(symptoms="fièvre, maux de tête", age=35, sex="M")
"""
import os
import json
from datetime import datetime


class AIPrescriptionService:
    """
    Service de prescription IA - Architecture modulaire

    Compatible avec:
    - OpenAI GPT-4 / GPT-3.5
    - Modèles locaux via Ollama (llama3, mistral, etc.)
    - Hugging Face Inference API
    """

    SYSTEM_PROMPT = """Tu es un assistant médical informatif. Ton rôle est de fournir
des informations générales sur les médicaments courants basées sur les symptômes décrits.

RÈGLES IMPORTANTES:
1. Tu ne poses JAMAIS de diagnostic médical définitif
2. Tu recommandes TOUJOURS de consulter un médecin pour confirmation
3. Tu mentionnes les contre-indications importantes
4. Tu indiques quand une urgence médicale est suspectée
5. Tes réponses sont en français, claires et accessibles

Format de réponse JSON:
{
  "suggestions": [{"name": "...", "reason": "...", "warning": "..."}],
  "advice": ["conseil 1", "conseil 2"],
  "urgency": "low|medium|high",
  "disclaimer": "...",
  "see_doctor_if": ["condition 1", "condition 2"]
}"""

    def __init__(self, provider='openai', api_key=None, model=None, base_url=None):
        self.provider = provider
        self.api_key = api_key or os.environ.get('AI_API_KEY')
        self.model = model or self._default_model()
        self.base_url = base_url  # Pour modèles locaux Ollama

    def _default_model(self):
        models = {
            'openai': 'gpt-4',
            'ollama': 'llama3',
            'huggingface': 'mistralai/Mistral-7B-Instruct-v0.2'
        }
        return models.get(self.provider, 'gpt-4')

    def _build_user_message(self, symptoms, age=None, sex=None, antecedents=None):
        msg = f"Symptômes: {symptoms}"
        if age:
            msg += f"\nÂge: {age} ans"
        if sex:
            msg += f"\nSexe: {sex}"
        if antecedents:
            msg += f"\nAntécédents médicaux: {antecedents}"
        msg += "\n\nQuels médicaments courants pourraient aider, et quand consulter un médecin?"
        return msg

    def analyze(self, symptoms, age=None, sex=None, antecedents=None):
        """
        Analyser les symptômes et retourner des suggestions

        Returns:
            dict: {suggestions, advice, urgency, disclaimer, see_doctor_if}
        """
        if not self.api_key and self.provider != 'ollama':
            return self._fallback_response(symptoms)

        user_message = self._build_user_message(symptoms, age, sex, antecedents)

        try:
            if self.provider == 'openai':
                return self._call_openai(user_message)
            elif self.provider == 'ollama':
                return self._call_ollama(user_message)
            elif self.provider == 'huggingface':
                return self._call_huggingface(user_message)
        except Exception as e:
            print(f"AI Service Error: {e}")
            return self._fallback_response(symptoms)

    def _call_openai(self, user_message):
        """Intégration OpenAI - Décommenter et installer openai package"""
        # import openai
        # client = openai.OpenAI(api_key=self.api_key)
        # response = client.chat.completions.create(
        #     model=self.model,
        #     messages=[
        #         {"role": "system", "content": self.SYSTEM_PROMPT},
        #         {"role": "user", "content": user_message}
        #     ],
        #     response_format={"type": "json_object"}
        # )
        # return json.loads(response.choices[0].message.content)
        raise NotImplementedError("OpenAI non configuré - définir AI_API_KEY")

    def _call_ollama(self, user_message):
        """Intégration Ollama local - Décommenter pour utiliser"""
        # import requests
        # url = self.base_url or "http://localhost:11434/api/generate"
        # payload = {
        #     "model": self.model,
        #     "prompt": f"{self.SYSTEM_PROMPT}\n\nUtilisateur: {user_message}",
        #     "format": "json",
        #     "stream": False
        # }
        # resp = requests.post(url, json=payload)
        # return json.loads(resp.json()['response'])
        raise NotImplementedError("Ollama non configuré")

    def _call_huggingface(self, user_message):
        """Intégration HuggingFace - Décommenter pour utiliser"""
        raise NotImplementedError("HuggingFace non configuré")

    def _fallback_response(self, symptoms):
        """Réponse par défaut si IA non disponible"""
        return {
            'status': 'fallback',
            'suggestions': [],
            'advice': [
                'Consultez un professionnel de santé pour un diagnostic précis.',
                'En cas d\'urgence: CHU Sylvanus Olympio, tél: +228 22 21 25 01',
                'Contactez les services d\'urgence locaux'
            ],
            'urgency': 'unknown',
            'disclaimer': '⚠️ Cette information ne remplace pas un avis médical. Consultez toujours un médecin.',
            'see_doctor_if': ['Symptômes persistants > 48h', 'Fièvre élevée (> 39°C)', 'Difficultés respiratoires']
        }
