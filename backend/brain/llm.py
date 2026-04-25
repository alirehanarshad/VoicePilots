"""
LLM Handler — Groq + GPT-OSS 120B integration for the Brain.

Provides:
    - Conversational response generation (streaming)
    - Intent classification (fast, no-think mode)
    - Action parsing (fast, no-think mode)
    - Graceful fallback when API key is missing
"""

import json
import re
from typing import Optional, List, Any, AsyncGenerator, Union

try:
    from groq import AsyncGroq # type: ignore
except ImportError:
    # Comprehensive dummy class to satisfy the type checker's requirement for a callable
    class AsyncGroq: # type: ignore
        def __init__(self, *args: Any, **kwargs: Any) -> None: pass
        async def __aenter__(self) -> Any: return self
        async def __aexit__(self, *args: Any, **kwargs: Any) -> None: pass
        @property
        def chat(self) -> Any: return self
        @property
        def completions(self) -> Any: return self
        async def create(self, *args: Any, **kwargs: Any) -> Any: return self

from brain.prompts import ( # type: ignore
    SYSTEM_PROMPT, 
    INTENT_DETECTION_PROMPT, 
    ACTION_PARSE_PROMPT, 
    GRAND_ROUTER_PROMPT, 
    ACTION_FILTER_PROMPT, 
    AGENT_INSTRUCTIONS, 
    build_messages
)
from config.settings import settings # type: ignore


class LLMHandler:
    """
    Core LLM interface using Groq's API with GPT-OSS 120B.
    """

    def __init__(
        self,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ):
        self.model: str = model or settings.LLM_MODEL
        self.intent_model: str = settings.INTENT_MODEL
        self.temperature: float = temperature if temperature is not None else settings.LLM_TEMPERATURE
        self.max_tokens: int = max_tokens if max_tokens is not None else settings.LLM_MAX_TOKENS

        api_key = settings.GROQ_API_KEY
        self._available = bool(api_key and api_key != "your_groq_api_key_here")

        if self._available:
            self.client = AsyncGroq(api_key=api_key) # type: ignore
            print(f"  [Brain] LLM initialized — Response: {self.model} | Intent: {self.intent_model}")
        else:
            self.client = None
            print("  [Brain] WARNING: No valid GROQ_API_KEY found. LLM is disabled.")

    # ── Core Generation ─────────────────────────

    async def generate_response(self, user_message: str, history: Optional[List[dict]] = None, pilot_name: str = "Assistant") -> str:
        """
        Generate a conversational response (blocking).
        """
        if not self._available:
            return self._fallback_response(user_message)

        pilot_name = pilot_name.title() if pilot_name else "Assistant"
        
        # Resolve circular dependency for pm (Persistent Memory)
        try:
            from brain.service import pm # type: ignore
            lt_context = pm.get_context_string()
        except (ImportError, AttributeError):
            lt_context = ""

        instr = AGENT_INSTRUCTIONS.get(pilot_name, f"You are {pilot_name}. Respond in the user's language.")
        agent_instruction = f"Strictly adhere to these instructions:\n\n{instr}\n\nUSER FACTS (Reference only):\n{lt_context}" if lt_context else instr
        
        dynamic_system_prompt = SYSTEM_PROMPT.format(pilot_name=pilot_name, agent_specific_instruction=agent_instruction)
        messages = build_messages(dynamic_system_prompt, history or [], user_message)

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            raw_content = response.choices[0].message.content.strip()
            return self._clean_think_tags(raw_content)

        except Exception as e:
            print(f"  [Brain] LLM Error: {e}")
            return f"I encountered an error processing your request. Please try again."

    async def generate_stream(self, user_message: str, history: Optional[List[dict]] = None, pilot_name: str = "Assistant") -> AsyncGenerator[str, None]:
        """
        Generate a conversational response (streaming).
        """
        if not self._available:
            yield self._fallback_response(user_message)
            return

        pilot_name = pilot_name.title() if pilot_name else "Assistant"
        
        # Resolve circular dependency for pm
        try:
            from brain.service import pm # type: ignore
            lt_context = pm.get_context_string()
        except (ImportError, AttributeError):
            lt_context = ""

        instr = AGENT_INSTRUCTIONS.get(pilot_name, f"You are {pilot_name}. Respond in the user's language.")
        agent_instruction = f"Strictly adhere to these instructions:\n\n{instr}\n\nUSER FACTS (Reference only):\n{lt_context}" if lt_context else instr
        
        dynamic_system_prompt = SYSTEM_PROMPT.format(pilot_name=pilot_name, agent_specific_instruction=agent_instruction)
        messages = build_messages(dynamic_system_prompt, history or [], user_message)

        if user_message == "NO_SPEECH_DETECTED_FALLBACK_PHRASE":
            yield "I'm sorry, I didn't quite catch that. Could you please repeat?"
            return

        async def _try_stream(model_name: str) -> AsyncGenerator[str, None]:
            stream = await self.client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True,
            )
            
            in_think_block = False
            think_buffer = ""

            async for chunk in stream:
                delta = chunk.choices[0].delta
                if not delta.content:
                    continue
                token = delta.content
                think_buffer += token

                while think_buffer:
                    if in_think_block:
                        end_idx = think_buffer.find("</think>")
                        if end_idx != -1:
                            in_think_block = False
                            think_buffer = think_buffer[end_idx + len("</think>"):] # type: ignore
                        else:
                            think_buffer = ""
                    else:
                        start_idx = think_buffer.find("<think>")
                        if start_idx != -1:
                            before = think_buffer[0:start_idx] # type: ignore
                            if before:
                                yield before
                            in_think_block = True
                            think_buffer = think_buffer[start_idx + len("<think>"):] # type: ignore
                        else:
                            yield think_buffer
                            think_buffer = ""
                            break

        try:
            async for token in _try_stream(self.model):
                yield token
        except Exception as e:
            error_msg = str(e)
            print(f"  [Brain] LLM Stream Error (model={self.model}): {error_msg}")
            if self.model != "llama-3.3-70b-versatile":
                try:
                    async for token in _try_stream("llama-3.3-70b-versatile"):
                        yield token
                    return
                except Exception:
                    pass
            yield f"I'm having trouble connecting to my AI backend. Error: {str(error_msg)[0:80]}" # type: ignore

    async def generate_task_confirmation(self, task_description: str, pilot_name: str = "Assistant") -> str:
        """
        Generate a very short, one-sentence formal confirmation for a task.
        """
        if not self._available:
            return f"Task archived: {task_description}"

        prompt = (
            f"You are {pilot_name}, a professional AI agent.\n"
            f"The user has just given you a TASK: \"{task_description}\".\n"
            "Generate a ONE-SENTENCE formal confirmation that you have archived this task. "
            "No conversational fillers or emojis. Format: 'Task archived: [Summary]'"
        )

        try:
            response = await self.client.chat.completions.create(
                model=self.intent_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=60,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            return f"Task archived: {str(task_description)[0:50]}..." # type: ignore


    def _clean_think_tags(self, text: str) -> str:
        clean = re.sub(r'(?i)<think>.*?</think>', '', text, flags=re.DOTALL).strip()
        clean = re.sub(r'(?i)<think>.*', '', clean, flags=re.DOTALL).strip()
        clean = re.sub(r'(?i).*?</think>', '', clean, flags=re.DOTALL).strip()
        return clean

    async def classify_intent(self, user_message: str) -> str:
        if user_message == "NO_SPEECH_DETECTED_FALLBACK_PHRASE":
            return "conversation"
        if not self._available:
            return "conversation"

        prompt = INTENT_DETECTION_PROMPT.format(user_message=user_message)
        try:
            response = await self.client.chat.completions.create(
                model=self.intent_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=5,
            )
            raw_result = response.choices[0].message.content.strip()
            clean_result = self._clean_think_tags(raw_result).lower()
            return "action" if "action" in clean_result else "conversation"
        except Exception:
            return "conversation"

    async def parse_action(self, user_message: str) -> dict:
        if not self._available:
            return {"action_type": "unknown", "action_description": user_message, "requires_approval": True}

        prompt = ACTION_PARSE_PROMPT.format(user_message=user_message)
        try:
            response = await self.client.chat.completions.create(
                model=self.intent_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=150,
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content.strip())
        except Exception:
            return {"action_type": "unknown", "action_description": user_message, "requires_approval": True}

    async def filter_action(self, action_data: dict) -> dict:
        if not self._available:
            return {"safety_status": "DANGEROUS", "reasoning": "AI backend not available."}

        prompt = ACTION_FILTER_PROMPT.format(
            action_type=action_data.get("action_type", "unknown"),
            action_description=action_data.get("action_description", "None"),
            arguments=json.dumps(action_data.get("arguments", {}))
        )
        try:
            response = await self.client.chat.completions.create(
                model=self.intent_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=200,
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content.strip())
        except Exception as e:
            return {"safety_status": "DANGEROUS", "reasoning": f"Filtering error: {str(e)}"}

    async def parse_grand_route(self, user_message: str) -> dict:
        fallback_result = {"Corrected_Text": user_message, "Intent": "Response", "Category": None, "Execution_Target": None, 
                           "Task": None, "Permission": "not_required", "Confidence_Score": 1.0, "Action_Description": "None", "Clarification_Question": "None"}
        if not self._available or user_message == "NO_SPEECH_DETECTED_FALLBACK_PHRASE":
            return fallback_result

        prompt = GRAND_ROUTER_PROMPT.format(user_message=user_message)
        try:
            response = await self.client.chat.completions.create(
                model=self.intent_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=250,
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content.strip())
        except Exception:
            return fallback_result

    def _fallback_response(self, user_message: str) -> str:
        return f"I'm currently running without an AI backend. Please add your GROQ_API_KEY to .env. Message: \"{user_message}\""

    @property
    def is_available(self) -> bool:
        return self._available
