import os
import json
from typing import Dict, Any, List, Optional
from groq import Groq

class LLMService:
    """
    Service class to handle all Groq API calls.
    Performs summarization, entity extraction, and conversational Q&A.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        # Retrieve provided key, or fallback to environment variable
        self.api_key = api_key or os.getenv("GROQ_API_KEY", "")
        if not self.api_key:
            raise ValueError(
                "Groq API Key is not set. Please set the GROQ_API_KEY environment variable "
                "or input your key in the sidebar."
            )
        self.client = Groq(api_key=self.api_key)

    def test_connection(self, model: str = "llama-3.3-70b-versatile") -> bool:
        """Simple health check to verify if the API key and model work."""
        try:
            self.client.chat.completions.create(
                messages=[{"role": "user", "content": "Hello"}],
                model=model,
                max_tokens=5
            )
            return True
        except Exception:
            return False

    def summarize_document(self, text: str, model: str = "llama-3.3-70b-versatile") -> Dict[str, Any]:
        """
        Generates a structured summary, takeaways, document type, and tone of the text.
        Leverages Groq's JSON mode for reliable downstream structure.
        """
        # Truncate text context to ~60,000 characters to keep it clean and avoid token overflows
        context = text[:60000]
        
        system_prompt = (
            "You are a senior document auditor. Analyze the following document text and extract the overall summary. "
            "You MUST respond ONLY with a JSON object containing the following keys:\n"
            "- 'summary': A concise, professional executive summary of the document (3-5 sentences).\n"
            "- 'takeaways': A list of 4-7 key bullet points highlighting main concepts or metrics.\n"
            "- 'tone': The tone of the document (e.g. 'Formal', 'Technical', 'Urgent', 'Informative').\n"
            "- 'document_type': Inferred type of document (e.g. 'Legal Agreement', 'Financial Report', 'Meeting Minutes', 'Technical Doc').\n"
            "Do not include any pre-text or post-text. The output must be valid, parseable JSON."
        )
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Document content to analyze:\n\n{context}"}
                ],
                model=model,
                response_format={"type": "json_object"},
                temperature=0.3
            )
            
            result_str = response.choices[0].message.content
            return json.loads(result_str)
        except Exception as e:
            # Fallback structure if JSON parsing or connection fails
            return {
                "summary": f"Could not generate automated summary. Error: {str(e)}",
                "takeaways": ["Unable to load takeaways due to API error"],
                "tone": "Error",
                "document_type": "Unknown"
            }

    def extract_insights_and_entities(self, text: str, model: str = "llama-3.3-70b-versatile") -> Dict[str, Any]:
        """
        Mines the document text for key insights, entities, and action items.
        """
        context = text[:60000]
        
        system_prompt = (
            "You are an expert analyst. Process the document text and extract critical insights, key entities, and action items. "
            "You MUST respond ONLY with a JSON object containing the following keys:\n"
            "- 'insights': A list of 3-5 high-value insights, findings, or business conclusions (each 1-2 sentences).\n"
            "- 'entities': A list of objects, where each object has:\n"
            "  - 'name': The name of the person, organization, system, place, or key metric.\n"
            "  - 'type': In one word, the entity type (e.g. Person, Org, Location, Date, Metric, Law).\n"
            "  - 'significance': Brief description of their context or role in the document.\n"
            "- 'action_items': A list of specific actionable next steps, tasks, or milestones mentioned in the document. "
            "Specify the assignee and deadline if mentioned, otherwise write 'Unassigned' or 'No Deadline'.\n"
            "Do not include any explanation. Output must be valid, parseable JSON."
        )
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Document content to analyze:\n\n{context}"}
                ],
                model=model,
                response_format={"type": "json_object"},
                temperature=0.2
            )
            
            result_str = response.choices[0].message.content
            return json.loads(result_str)
        except Exception as e:
            return {
                "insights": [f"Could not extract insights. Error: {str(e)}"],
                "entities": [],
                "action_items": []
            }

    def chat_with_document(
        self, 
        document_text: str, 
        question: str, 
        history: List[Dict[str, str]], 
        model: str = "llama-3.3-70b-versatile"
    ) -> str:
        """
        Conducts a conversational chat grounded in the document content.
        
        Args:
            document_text (str): Extracted document text.
            question (str): User's query.
            history (List[Dict[str, str]]): List of previous messages in format [{"role": "user"/"assistant", "content": "..."}]
            model (str): Groq model name.
            
        Returns:
            str: Assistant response.
        """
        context = document_text[:50000]  # Reserve tokens for chat history and response
        
        system_prompt = (
            "You are an intelligent, objective document assistant. You answer user queries based on the provided document content. "
            "Be precise, directly cite findings where possible, and match the format of the question (e.g. lists, short summaries, tables). "
            "If the document does not contain the answer, explicitly state that: 'I cannot find that information in the document, "
            "but based on general knowledge...' and offer a helpful response if appropriate, but make it clear what is grounded in the document "
            "and what is general AI knowledge.\n\n"
            f"Here is the GROUND TRUTH document content:\n{context}"
        )
        
        # Build the message thread
        messages = [{"role": "system", "content": system_prompt}]
        
        # Append history (limited to last 10 messages for token efficiency)
        for msg in history[-10:]:
            messages.append({"role": msg["role"], "content": msg["content"]})
            
        # Append current question
        messages.append({"role": "user", "content": question})
        
        try:
            response = self.client.chat.completions.create(
                messages=messages,
                model=model,
                temperature=0.4
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"I ran into an error connecting to the AI service: {str(e)}"
