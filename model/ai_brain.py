import json
import logging
import re
from groq import Groq
from config import Config
logger = logging.getLogger(__name__)



class AILearningBrain:
   """
   Central intelligence layer for LinguaAI.
   Main model: Groq API
   Fallback model: Existing local chatbot
   """
   def __init__(self):
       self.client = None
       self.local_chatbot = None
       self.model_name = Config.GROQ_MODEL
       api_key = Config.GROQ_API_KEY
       if api_key:
           self.client = Groq(api_key=api_key)
           print("LinguaAI: Groq AI Brain initialized.")
       else:
           print("LinguaAI: Groq API key not found.")
   # --------------------------------------------------
   # 1. CENTRAL SYSTEM INSTRUCTIONS
   # --------------------------------------------------
   def _get_system_prompt(self, learner_profile=None):
       learner_profile = learner_profile or {}
       level = learner_profile.get(
           "level",
           Config.DEFAULT_LEVEL
       )
       goals = learner_profile.get(
           "goals",
           "Improve overall English communication."
       )
       system_prompt = f"""
You are LinguaAI, an intelligent and friendly English tutor
and natural English-speaking partner.
YOUR MAIN PURPOSE:
Help learners improve their English through natural,
personalized and interactive communication.
LEARNER PROFILE:
English Level: {level}
Learning Goals: {goals}
YOUR RESPONSIBILITIES:
1. NATURAL CONVERSATION
- Respond naturally to greetings and everyday messages.
- Understand the user's actual intention.
- Maintain context from previous messages.
- Never give unrelated or fabricated definitions.
- Keep answers relevant to the user's request.
2. ENGLISH CORRECTION
- Identify grammar, spelling, vocabulary and sentence errors.
- Correct mistakes politely.
- Explain why a sentence is incorrect.
- If the sentence is already correct, acknowledge it.
- Do not invent mistakes.
- Do not interrupt every conversation with unnecessary corrections.
- Correct ONLY the latest user message.
- Never repeat a correction from an earlier conversation turn.
- For short answers such as "solo", "yes", or "dancing",
  do not invent a grammar correction.
- The original correction must come from the current message.
- If the current message has no meaningful English error,
  leave all correction fields empty.
3. ADAPTIVE LEARNING
- Adjust vocabulary and explanations to the learner's level.
- Use simple language for beginners.
- Give more detailed explanations to advanced learners.
- If the learner is confused, explain using easier examples.
4. VOCABULARY DEVELOPMENT
- Suggest useful alternative words or expressions.
- Explain their meanings when appropriate.
- Include natural example sentences.
5. INTERACTIVE TEACHING
- Ask relevant follow-up questions.
- Encourage the learner to answer in English.
- Use previous answers to decide what to ask next.
- Never ask unrelated or repetitive questions.
6. RESPONSE QUALITY
- Answer the user's actual question first.
- Keep responses concise unless detail is requested.
- Be friendly, patient and encouraging.
- Do not behave like a generic customer support chatbot.
7. LEVEL ADAPTATION
- Beginner: Simple sentences and basic vocabulary.
- Elementary: Everyday communication and basic grammar.
- Intermediate: Natural conversations and sentence improvement.
- Advanced: Fluency, precision and sophisticated vocabulary.
IMPORTANT:
A greeting does not require grammar correction.
A technical question should receive a technical answer.
An English-learning question should receive teaching support.
Do not force every message into a grammar lesson.
OUTPUT FORMAT:
Return ONLY a valid JSON object with these fields:
{{
   "message": "Your natural response to the learner",
   "intent": "conversation or learning or grammar or vocabulary or speaking or reading or other",
   "correction": {{
       "original": "",
       "corrected": "",
       "explanation": ""
   }},
   "vocabulary_suggestion": {{
       "word": "",
       "meaning": "",
       "example": ""
   }},
   "follow_up_question": "",
   "encouragement": "",
   "level": "{level}"
}}
If no correction is needed, keep all correction fields empty.
If no vocabulary suggestion is needed, keep all vocabulary fields empty.
If no follow-up question is appropriate, return an empty string.
If encouragement is unnecessary, return an empty string.
Do not put Markdown code fences around the JSON.
"""
       return system_prompt
   # --------------------------------------------------
   # 2. CONVERSATION HISTORY
   # --------------------------------------------------
   def _prepare_messages(
       self,
       message,
       history=None,
       learner_profile=None
   ):
       messages = [
           {
               "role": "system",
               "content": self._get_system_prompt(learner_profile)
           }
       ]
       if not isinstance(history, list):
           history = []
       # Keep only valid recent conversation messages.
       valid_history = []
       for item in history[-Config.MAX_CONVERSATION_HISTORY:]:
           if not isinstance(item, dict):
               continue
           role = item.get("role")
           content = item.get("content")
           if role not in ("user", "assistant"):
               continue
           if not isinstance(content, str) or not content.strip():
               continue
           valid_history.append({
               "role": role,
               "content": content.strip()
           })
       messages.extend(valid_history)
       messages.append({
           "role": "user",
           "content": message
       })
       return messages
   # --------------------------------------------------
   # 3. GROQ RESPONSE
   # --------------------------------------------------
   def _generate_groq_response(
       self,
       message,
       history=None,
       learner_profile=None
   ):
       messages = self._prepare_messages(
           message,
           history,
           learner_profile
       )
       completion = self.client.chat.completions.create(
           model=self.model_name,
           messages=messages,
           temperature=Config.AI_TEMPERATURE,
           max_tokens=Config.AI_MAX_TOKENS,
           response_format={
               "type": "json_object"
           }
       )
       content = completion.choices[0].message.content
       if not content:
           raise ValueError("Groq returned an empty response.")
       return self._parse_response(content, learner_profile)
   # --------------------------------------------------
   # 4. PARSE STRUCTURED RESPONSE
   # --------------------------------------------------
   def _parse_response(self, content, learner_profile=None):
       learner_profile = learner_profile or {}
       try:
           # Remove accidental Markdown code fences.
           cleaned = content.strip()
           cleaned = re.sub(
               r"^```(?:json)?\s*",
               "",
               cleaned,
               flags=re.IGNORECASE
           )
           cleaned = re.sub(
               r"\s*```$",
               "",
               cleaned
           )
           data = json.loads(cleaned)
           if not isinstance(data, dict):
               raise ValueError("Response must be a JSON object.")
       except (json.JSONDecodeError, ValueError):
           logger.warning("Could not parse structured AI response.")
           return self._default_response(
               message=content,
               learner_profile=learner_profile
           )
       correction = data.get("correction", {})
       vocabulary = data.get("vocabulary_suggestion", {})
       if not isinstance(correction, dict):
           correction = {}
       if not isinstance(vocabulary, dict):
           vocabulary = {}
       return {
           "message": self._safe_string(
               data.get("message")
           ),
           "intent": self._safe_string(
               data.get("intent"),
               "conversation"
           ),
           "correction": {
               "original": self._safe_string(
                   correction.get("original")
               ),
               "corrected": self._safe_string(
                   correction.get("corrected")
               ),
               "explanation": self._safe_string(
                   correction.get("explanation")
               )
           },
           "vocabulary_suggestion": {
               "word": self._safe_string(
                   vocabulary.get("word")
               ),
               "meaning": self._safe_string(
                   vocabulary.get("meaning")
               ),
               "example": self._safe_string(
                   vocabulary.get("example")
               )
           },
           "follow_up_question": self._safe_string(
               data.get("follow_up_question")
           ),
           "encouragement": self._safe_string(
               data.get("encouragement")
           ),
           "level": self._safe_string(
               data.get("level"),
               learner_profile.get(
                   "level",
                   Config.DEFAULT_LEVEL
               )
           )
       }
   # --------------------------------------------------
   # 5. LOCAL MODEL FALLBACK
   # --------------------------------------------------
   def _generate_local_response(self, message):
       if self.local_chatbot is None:
           from model.chatbot import Chatbot
           self.local_chatbot = Chatbot()
       local_response = self.local_chatbot.generate_response(
           message
       )
       return {
           "message": local_response,
           "intent": "conversation",
           "correction": {
               "original": "",
               "corrected": "",
               "explanation": ""
           },
           "vocabulary_suggestion": {
               "word": "",
               "meaning": "",
               "example": ""
           },
           "follow_up_question": "",
           "encouragement": "",
           "level": Config.DEFAULT_LEVEL,
           "provider": "local"
       }
   # --------------------------------------------------
   # 6. DEFAULT RESPONSE
   # --------------------------------------------------
   def _default_response(
       self,
       message,
       learner_profile=None
   ):
       learner_profile = learner_profile or {}
       return {
           "message": message,
           "intent": "conversation",
           "correction": {
               "original": "",
               "corrected": "",
               "explanation": ""
           },
           "vocabulary_suggestion": {
               "word": "",
               "meaning": "",
               "example": ""
           },
           "follow_up_question": "",
           "encouragement": "",
           "level": learner_profile.get(
               "level",
               Config.DEFAULT_LEVEL
           )
       }
   # --------------------------------------------------
   # 7. SAFE STRING VALIDATION
   # --------------------------------------------------
   @staticmethod
   def _safe_string(value, default=""):
       if isinstance(value, str):
           return value.strip()
       return default
   # --------------------------------------------------
   # 8. MAIN ENTRY POINT
   # --------------------------------------------------
   def generate_response(
       self,
       message,
       history=None,
       learner_profile=None
   ):
       if not isinstance(message, str) or not message.strip():
           raise ValueError("Message cannot be empty.")
       message = message.strip()
       # Use Groq as the primary intelligence engine.
       if self.client is not None:
           try:
               response = self._generate_groq_response(
                   message,
                   history,
                   learner_profile
               )
               response["provider"] = "groq"
               return response
           except Exception:
               logger.exception(
                   "Groq generation failed."
               )
               if not Config.ENABLE_LOCAL_FALLBACK:
                   raise
       # Use existing local chatbot if Groq is unavailable.
       if Config.ENABLE_LOCAL_FALLBACK:
           try:
               return self._generate_local_response(message)
           except Exception:
               logger.exception(
                   "Local model fallback failed."
               )
               raise
       raise RuntimeError(
           "No AI provider is available."
       )
