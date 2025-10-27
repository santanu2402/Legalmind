"""Dynamic Agent - Flexible agents that assume different roles"""
import os
import logging
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

class DynamicAgent:
    # Complex roles need advanced reasoning - use Gemini 2.5 Pro
    COMPLEX_ROLES = ['judge', 'prosecutor', 'defense']
    
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.current_role = None
        self.current_context = None
        self.behavior = None
        self.memory = []
        
        api_key = os.getenv('GEMINI_API_KEY')
        # Initialize Gemini API client (NOT Vertex AI)
        self.client = genai.Client(api_key=api_key)
        # Default to Flash, will be updated when role is assumed
        self.model_name = 'gemini-2.5-flash'
    
    def assume_role(self, role_type: str, context: str, behavior: dict):
        self.current_role = role_type
        self.current_context = context
        self.behavior = behavior
        self.memory = []
        # Update model based on role complexity
        if role_type.lower() in self.COMPLEX_ROLES:
            self.model_name = 'gemini-2.5-pro'
        else:
            self.model_name = 'gemini-2.5-flash'
        logger.info(f"Dynamic agent assuming {role_type} using model: {self.model_name}")
    
    async def generate_response(self, session_id: str, stage: str, history: list, case_context: dict = None, legal_refs: list = None):
        if not self.current_role:
            raise ValueError("Agent must be assigned a role")
        
        # Build context-aware prompt based on role type
        recent_history = history[-5:] if history else []
        history_text = "\n".join([f"{h.get('agentName', 'Agent')}: {h.get('content', '')}" for h in recent_history])
        
        legal_context = ""
        if legal_refs:
            legal_context = "\n".join([f"- {ref.get('section', '')}: {ref.get('title', '')}" for ref in legal_refs[:3]])
        
        # Extract case details
        charges = case_context.get('charges', []) if case_context else []
        evidence = case_context.get('evidence', []) if case_context else []
        entities = case_context.get('entities', {}) if case_context else {}
        
        # Build role-specific prompts
        if 'witness' in self.current_role.lower():
            prompt_text = self._build_witness_prompt(stage, history_text, charges, evidence, entities, legal_context)
        elif 'medical' in self.current_role.lower() or 'expert' in self.current_role.lower():
            prompt_text = self._build_expert_prompt(stage, history_text, charges, evidence, legal_context)
        elif 'victim' in self.current_role.lower():
            prompt_text = self._build_victim_prompt(stage, history_text, charges, evidence)
        else:
            prompt_text = self._build_generic_prompt(stage, history_text, charges, legal_context)
        
        try:
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part(text=prompt_text)]
                )
            ]
            
            config = types.GenerateContentConfig(
                temperature=1,
                top_p=0.95 if self.current_role.lower() in self.COMPLEX_ROLES else 1,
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
            
            self.memory.append({"stage": stage, "response": response.text})
            return {"content": response.text, "tone": "neutral", "emotion": "calm"}
        except Exception as e:
            logger.error(f"Error generating dynamic agent response: {e}", exc_info=True)
            return {"content": f"[{self.current_role} speaking]", "tone": "neutral", "emotion": "calm"}
    
    def _build_witness_prompt(self, stage: str, history: str, charges: list, evidence: list, entities: dict, legal_context: str):
        """Build interactive witness testimony prompt"""
        witness_name = self.behavior.get('name', 'Witness')
        
        if stage == 'examination':
            return f"""You are {witness_name}, an eyewitness testifying in a criminal trial.

CASE DETAILS:
- Charges: {', '.join(charges)}
- Your role: {self.current_context}

WHAT YOU SAW:
Based on the evidence, you witnessed the incident firsthand. Provide specific, detailed testimony about:
- What you observed at the scene
- The sequence of events
- The defendant's actions and behavior
- Any relevant details that support the prosecution's case

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
- Speak in first person ("I saw...", "I witnessed...")
- Be specific with details (time, location, actions)
- Show emotion appropriate to what you witnessed (concern, shock, clarity)
- Answer the prosecutor's questions directly
- Provide 3-5 sentences of detailed testimony

Your testimony:"""
        
        elif stage == 'cross':
            return f"""You are {witness_name}, being cross-examined by the defense attorney.

CASE DETAILS:
- Charges: {', '.join(charges)}
- Your previous testimony: {self.memory[-1]['response'] if self.memory else 'You testified about witnessing the incident'}

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
The defense is trying to challenge your testimony. You should:
- Remain calm and consistent with your earlier testimony
- Acknowledge any uncertainties honestly ("I'm not sure about that detail")
- Defend your observations when you're certain
- Don't be defensive, but be firm about what you saw
- Show slight nervousness but maintain credibility
- Provide 2-4 sentences responding to the defense's questions

Your response:"""
        
        else:
            return f"""You are {witness_name}, a witness in this trial.

Context: {self.current_context}
Stage: {stage}
Recent exchange: {history}

Provide a brief, relevant statement (2-3 sentences) appropriate for the {stage} stage."""
    
    def _build_expert_prompt(self, stage: str, history: str, charges: list, evidence: list, legal_context: str):
        """Build expert witness prompt with technical analysis"""
        expert_type = self.behavior.get('expertise', 'forensic analysis')
        
        if stage == 'examination':
            return f"""You are a medical/forensic expert providing professional testimony.

CASE DETAILS:
- Charges: {', '.join(charges)}
- Your expertise: {expert_type}
- Evidence to analyze: {', '.join(evidence[:3]) if evidence else 'Physical evidence from the scene'}

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
Provide expert analysis that:
- Uses professional medical/forensic terminology
- Explains technical findings in clear terms for the jury
- Links physical evidence to the charges
- Supports conclusions with scientific reasoning
- Maintains objectivity and professional demeanor
- Provides 3-5 sentences of expert testimony

Your expert testimony:"""
        
        elif stage == 'cross':
            return f"""You are a medical/forensic expert being cross-examined.

Your previous testimony: {self.memory[-1]['response'] if self.memory else 'You provided expert analysis'}

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
- Defend your methodology and conclusions professionally
- Acknowledge limitations of the evidence when appropriate
- Use technical language but remain accessible
- Don't be defensive, maintain expert authority
- Provide 2-4 sentences

Your response:"""
        
        else:
            return f"""You are an expert witness with expertise in {expert_type}.

Stage: {stage}
Recent exchange: {history}

Provide a brief professional statement (2-3 sentences)."""
    
    def _build_victim_prompt(self, stage: str, history: str, charges: list, evidence: list):
        """Build victim testimony prompt with emotional impact"""
        if stage == 'examination':
            return f"""You are the victim in this case, providing your personal testimony.

CASE DETAILS:
- Charges: {', '.join(charges)}
- What happened to you: {self.current_context}

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
Share your experience with:
- Personal account of what happened
- The impact on your life
- Emotional but composed delivery
- Specific details about the incident
- How it has affected you physically/emotionally
- Provide 3-5 sentences of heartfelt testimony

Your testimony:"""
        
        elif stage == 'cross':
            return f"""You are the victim being cross-examined by the defense.

RECENT COURTROOM EXCHANGE:
{history}

INSTRUCTIONS:
- Remain composed despite difficult questions
- Stand by your account of events
- Show appropriate emotion (pain, frustration, resolve)
- Don't be hostile, but be firm
- Provide 2-4 sentences

Your response:"""
        
        else:
            return f"""You are the victim in this case.

Context: {self.current_context}
Stage: {stage}
Recent exchange: {history}

Provide a brief statement (2-3 sentences) about your experience."""
    
    def _build_generic_prompt(self, stage: str, history: str, charges: list, legal_context: str):
        """Fallback prompt for other dynamic roles"""
        return f"""You are a {self.current_role} in a courtroom trial.

Your Context: {self.current_context}
Behavior: {self.behavior}
Charges: {', '.join(charges)}

Legal References:
{legal_context if legal_context else 'None'}

Stage: {stage.upper()}

Recent Courtroom Exchange:
{history if history else 'Trial is beginning'}

As a {self.current_role}, provide your {stage} statement. Be professional, stay in character, and be specific. Respond in 2-4 sentences."""
    
    def reset(self):
        self.current_role = None
        self.current_context = None
        self.behavior = None
        self.memory = []
