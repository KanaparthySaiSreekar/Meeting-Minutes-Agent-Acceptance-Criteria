"""AI service for meeting summarization using Claude."""
import json
import os
from typing import Dict, List
from anthropic import Anthropic


class AIService:
    """Service for generating meeting summaries and extracting action items."""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        self.client = Anthropic(api_key=api_key)
        self.model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-6")

    def summarize_meeting(self, transcript: str) -> Dict:
        """
        Generate meeting summary, extract decisions and action items.

        Returns dict with:
        - summary: 3-7 sentence summary
        - decisions: list of decisions made
        - action_items: list of dicts with description, owner, due_hint
        - agenda_coverage: analysis of agenda coverage (if agenda present)
        """
        prompt = f"""Analyze this meeting transcript and provide:

1. A concise summary (3-7 sentences) that references concrete details like names and topics discussed
2. A list of decisions made (if any)
3. A list of action items with owners and due hints where identifiable
4. If an agenda is mentioned in the transcript, indicate which sections were covered vs not covered

Transcript:
{transcript}

Please respond with a JSON object in this exact format:
{{
  "summary": "3-7 sentence summary with concrete details",
  "decisions": ["decision 1", "decision 2"],
  "action_items": [
    {{"description": "task description", "owner": "person name or null", "due_hint": "due date hint or null"}}
  ],
  "agenda_coverage": "agenda analysis or 'no agenda provided'"
}}

Ensure the summary references specific names, topics, and details from the transcript.
If no decisions or action items exist, use empty arrays.
For action items without clear owners or due dates, use null."""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=8000,
                output_config={"effort": "medium"},
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract text from response
            if message.stop_reason != "end_turn":
                raise ValueError(f"No usable answer from the model ({message.stop_reason})")
            response_text = "".join(block.text for block in message.content if block.type == "text")

            # Parse JSON from response
            # Sometimes Claude wraps JSON in markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()

            result = json.loads(response_text)

            # Validate structure
            if not isinstance(result.get("summary"), str):
                raise ValueError("Summary must be a string")
            if not isinstance(result.get("decisions"), list):
                result["decisions"] = []
            if not isinstance(result.get("action_items"), list):
                result["action_items"] = []
            if "agenda_coverage" not in result:
                result["agenda_coverage"] = "no agenda provided"

            return result

        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse AI response as JSON: {e}")
        except Exception as e:
            raise RuntimeError(f"AI service error: {e}")
