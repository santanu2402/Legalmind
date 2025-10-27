"""Fixed Agent - Permanent agents with consistent personalities"""
import os
import logging
from google import genai
from google.genai import types
from .retry_handler import with_retry

logger = logging.getLogger(__name__)

class FixedAgent:
    # Complex roles need advanced reasoning - use Gemini 2.5 Pro
    COMPLEX_ROLES = ['judge', 'prosecutor', 'defense']
    # Simple roles can use faster Gemini 2.5 Flash
    SIMPLE_ROLES = ['accused', 'witness', 'investigator']
    
    def __init__(self, agent_id: str, name: str, role_type: str, personality: dict):
        self.agent_id = agent_id
        self.name = name
        self.role_type = role_type
        self.personality = personality
        
        api_key = os.getenv('GEMINI_API_KEY')
        if api_key:
            # Initialize Gemini API client (NOT Vertex AI)
            self.client = genai.Client(api_key=api_key)
            
            # Use Gemini 2.5 Pro for complex legal reasoning roles
            # Use Gemini 2.5 Flash for simpler roles (faster, cheaper)
            if role_type.lower() in self.COMPLEX_ROLES:
                self.model_name = 'gemini-2.5-pro'
            else:
                self.model_name = 'gemini-2.5-flash'
            
            logger.info(f"Agent {name} ({role_type}) using model: {self.model_name}")
        else:
            logger.warning("GEMINI_API_KEY not set")
            self.client = None
            self.model_name = None
    
    @with_retry(max_retries=3, base_delay=1.0)
    async def _call_gemini(self, prompt_text: str) -> str:
        """Call Gemini API with retry logic using new unified client"""
        if not self.client or not self.model_name:
            raise ValueError("Gemini client not configured")
        
        contents = [
            types.Content(
                role="user",
                parts=[types.Part(text=prompt_text)]
            )
        ]
        
        # Configure based on role complexity
        if self.role_type.lower() in self.COMPLEX_ROLES:
            config = types.GenerateContentConfig(
                temperature=1,
                top_p=0.95,
                max_output_tokens=8192,
                safety_settings=[
                    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
                    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF")
                ]
            )
        else:
            config = types.GenerateContentConfig(
                temperature=1,
                top_p=1,
                max_output_tokens=4096,
                safety_settings=[
                    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
                    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF")
                ]
            )
        
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=contents,
            config=config
        )
        
        return response.text
    
    async def generate_response(self, session_id: str, stage: str, history: list, case_context: dict, legal_refs: list = None):
        """
        Generate response with retry logic
        Requirements: 7.8
        """
        # Build context-aware prompt
        recent_history = history[-3:] if history else []
        history_text = "\n".join([f"{h.get('agentName', 'Agent')}: {h.get('content', '')}" for h in recent_history])
        
        legal_context = ""
        if legal_refs:
            legal_context = "\n".join([f"- {ref.get('section', '')}: {ref.get('title', '')}" for ref in legal_refs[:3]])
        
        prompt = f"""You are {self.name}, a {self.role_type} in a courtroom trial.

Your Personality: {self.personality.get('traits', [])}
Speaking Style: {self.personality.get('speaking_style', 'professional')}

Case Details:
- Charges: {', '.join(case_context.get('charges', ['Unknown']))}
- Stage: {stage.upper()}

Legal References Available:
{legal_context if legal_context else 'None'}

Recent Courtroom Exchange:
{history_text if history_text else 'Trial is beginning'}

As {self.name}, provide your {stage} statement. Be professional, stay in character, and reference legal codes when appropriate. Respond in 2-4 sentences."""
        
        try:
            content = await self._call_gemini(prompt)
            return {
                "content": content,
                "tone": self._get_tone(),
                "emotion": self._get_emotion()
            }
        except Exception as e:
            logger.error(f"Error generating response after retries: {e}")
            # Fallback response
            return {
                "content": f"[{self.name}] I am ready to proceed with the {stage} phase of this trial.",
                "tone": self._get_tone(),
                "emotion": "calm"
            }
    
    def _get_tone(self):
        tone_map = {
            "judge": "authoritative",
            "prosecutor": "assertive",
            "defense": "defensive",
            "accused": "defensive",
            "investigator": "neutral"
        }
        return tone_map.get(self.role_type, "neutral")
    
    def _get_emotion(self):
        emotion_map = {
            "judge": "solemn",
            "prosecutor": "confident",
            "defense": "concerned",
            "accused": "anxious",
            "investigator": "calm"
        }
        return emotion_map.get(self.role_type, "calm")
