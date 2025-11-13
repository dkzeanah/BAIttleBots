"""
Sparse Input Handler

Processes incomplete or sparse user inputs and converts them into
structured prompts and instructions.
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class InputCompleteness(Enum):
    """Levels of input completeness"""
    COMPLETE = "complete"
    PARTIAL = "partial"
    SPARSE = "sparse"
    FRAGMENT = "fragment"


@dataclass
class ParsedInput:
    """Result of parsing sparse input"""
    original: str
    intent: str
    context: str
    completeness: InputCompleteness
    missing_fields: List[str]
    extracted_params: Dict[str, any]
    suggested_prompt: str
    confidence: float


class SparseInputHandler:
    """
    Handles sparse, incomplete, or fragmented user inputs.

    Converts partial instructions into structured prompts that can be
    processed by AI systems or used to guide further user interaction.
    """

    def __init__(self):
        # Intent patterns - what is the user trying to do?
        self.intent_patterns = {
            'create': [
                r'\b(create|make|build|generate|new)\b',
                r'\b(add|insert|construct)\b'
            ],
            'modify': [
                r'\b(change|modify|update|edit|alter)\b',
                r'\b(adjust|refactor|revise)\b'
            ],
            'query': [
                r'\b(show|list|display|get|find)\b',
                r'\b(what|where|which|how)\b',
                r'\b(search|query|lookup)\b'
            ],
            'analyze': [
                r'\b(analyze|calculate|compute|estimate)\b',
                r'\b(compare|evaluate|assess)\b'
            ],
            'configure': [
                r'\b(set|configure|setup|define)\b',
                r'\b(enable|disable|toggle)\b'
            ],
            'delete': [
                r'\b(delete|remove|drop|clear)\b',
                r'\b(erase|purge|clean)\b'
            ]
        }

        # Context patterns - what is the subject matter?
        self.context_patterns = {
            'dome': [
                r'\b(dome|geodesic|structure)\b',
                r'\b(radius|diameter|frequency)\b'
            ],
            'material': [
                r'\b(material|wood|metal|pvc|strut)\b',
                r'\b(panel|connector|hardware)\b'
            ],
            'cost': [
                r'\b(cost|price|budget|expense)\b',
                r'\b(dollar|money|affordable)\b'
            ],
            'database': [
                r'\b(database|table|relation|db)\b',
                r'\b(save|load|store|retrieve)\b'
            ],
            'visualization': [
                r'\b(show|display|render|visualize)\b',
                r'\b(view|graph|plot|chart)\b'
            ],
            'settings': [
                r'\b(setting|config|preference|option)\b',
                r'\b(profile|template|preset)\b'
            ]
        }

        # Required fields for different contexts
        self.required_fields = {
            'dome': ['frequency', 'size'],
            'material': ['name', 'type'],
            'cost': ['dome_id'],
            'database': ['operation'],
            'visualization': ['dome_id'],
            'settings': ['key', 'value']
        }

    def parse_sparse_input(self, user_input: str) -> ParsedInput:
        """
        Parse sparse user input and extract structured information

        Args:
            user_input: The user's input string (may be incomplete)

        Returns:
            ParsedInput object with analysis results
        """
        user_input = user_input.strip()

        # Detect intent
        intent = self._detect_intent(user_input)

        # Detect context
        context = self._detect_context(user_input)

        # Extract any parameters present in the input
        extracted_params = self._extract_parameters(user_input, context)

        # Determine completeness
        completeness = self._assess_completeness(
            user_input, intent, context, extracted_params
        )

        # Identify missing fields
        missing_fields = self._identify_missing_fields(context, extracted_params)

        # Generate suggested prompt
        suggested_prompt = self._generate_prompt(
            intent, context, extracted_params, missing_fields
        )

        # Calculate confidence
        confidence = self._calculate_confidence(
            intent, context, extracted_params, completeness
        )

        return ParsedInput(
            original=user_input,
            intent=intent,
            context=context,
            completeness=completeness,
            missing_fields=missing_fields,
            extracted_params=extracted_params,
            suggested_prompt=suggested_prompt,
            confidence=confidence
        )

    def _detect_intent(self, text: str) -> str:
        """Detect the user's intent from input"""
        text_lower = text.lower()
        scores = {intent: 0 for intent in self.intent_patterns}

        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    scores[intent] += 1

        if max(scores.values()) > 0:
            return max(scores, key=scores.get)

        return "unknown"

    def _detect_context(self, text: str) -> str:
        """Detect the context/subject matter from input"""
        text_lower = text.lower()
        scores = {context: 0 for context in self.context_patterns}

        for context, patterns in self.context_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    scores[context] += 1

        if max(scores.values()) > 0:
            return max(scores, key=scores.get)

        return "general"

    def _extract_parameters(self, text: str, context: str) -> Dict[str, any]:
        """Extract any parameters present in the input"""
        params = {}

        # Extract numbers
        numbers = re.findall(r'\b\d+(?:\.\d+)?\b', text)
        if numbers:
            params['numbers'] = [float(n) for n in numbers]

        # Extract quoted strings
        quoted = re.findall(r'"([^"]+)"', text)
        if quoted:
            params['quoted_text'] = quoted

        # Context-specific extraction
        if context == 'dome':
            # Look for frequency
            freq_match = re.search(r'frequency[:\s]+(\d+)', text, re.IGNORECASE)
            if freq_match:
                params['frequency'] = int(freq_match.group(1))

            # Look for size indicators
            size_match = re.search(r'(\d+(?:\.\d+)?)\s*(ft|feet|m|meter|inch)', text, re.IGNORECASE)
            if size_match:
                params['size'] = float(size_match.group(1))
                params['unit'] = size_match.group(2)

        elif context == 'material':
            # Look for material names (quoted or capitalized)
            if 'quoted_text' in params and params['quoted_text']:
                params['name'] = params['quoted_text'][0]

        elif context == 'settings':
            # Look for key=value pairs
            kv_matches = re.findall(r'(\w+)\s*[=:]\s*([^\s,]+)', text)
            for key, value in kv_matches:
                params[key] = value

        return params

    def _assess_completeness(self, text: str, intent: str,
                            context: str, params: Dict) -> InputCompleteness:
        """Assess how complete the input is"""
        word_count = len(text.split())

        # Very short inputs are likely fragments
        if word_count <= 2:
            return InputCompleteness.FRAGMENT

        # Check if we have required fields for the context
        required = self.required_fields.get(context, [])
        if required:
            found = sum(1 for field in required if field in params)
            completeness_ratio = found / len(required)

            if completeness_ratio >= 0.8:
                return InputCompleteness.COMPLETE
            elif completeness_ratio >= 0.4:
                return InputCompleteness.PARTIAL
            else:
                return InputCompleteness.SPARSE

        # If no required fields defined, use heuristics
        if word_count >= 10 and intent != "unknown" and context != "general":
            return InputCompleteness.COMPLETE
        elif word_count >= 5:
            return InputCompleteness.PARTIAL
        else:
            return InputCompleteness.SPARSE

    def _identify_missing_fields(self, context: str, params: Dict) -> List[str]:
        """Identify which required fields are missing"""
        required = self.required_fields.get(context, [])
        return [field for field in required if field not in params]

    def _generate_prompt(self, intent: str, context: str,
                        params: Dict, missing: List[str]) -> str:
        """Generate a prompt that can be used for AI processing"""
        # Start with intent and context
        prompt_parts = [f"Intent: {intent}", f"Context: {context}"]

        # Add extracted parameters
        if params:
            param_str = ", ".join(f"{k}={v}" for k, v in params.items())
            prompt_parts.append(f"Parameters: {param_str}")

        # Add missing fields
        if missing:
            missing_str = ", ".join(missing)
            prompt_parts.append(f"Missing: {missing_str}")

        # Generate natural language prompt
        if intent == "create" and context == "dome":
            if 'frequency' in params and 'size' in params:
                prompt = f"Create a {params['frequency']}-frequency dome with {params['size']} {params.get('unit', 'ft')} diameter"
            else:
                prompt = f"Create a dome (need to specify: {', '.join(missing)})"

        elif intent == "modify" and context == "material":
            if 'name' in params:
                prompt = f"Modify material '{params['name']}'"
            else:
                prompt = "Modify a material (need to specify material name)"

        elif intent == "query" and context == "database":
            prompt = "Query the database (specify what to retrieve)"

        elif intent == "configure" and context == "settings":
            if params:
                settings = ", ".join(f"{k}={v}" for k, v in params.items()
                                   if k not in ['quoted_text', 'numbers'])
                prompt = f"Configure settings: {settings}"
            else:
                prompt = "Configure settings (specify setting name and value)"

        else:
            # Generic prompt
            prompt = f"{intent.capitalize()} something related to {context}"

        # Add structured metadata
        metadata = "\n".join(prompt_parts)
        return f"{prompt}\n\n[Metadata]\n{metadata}"

    def _calculate_confidence(self, intent: str, context: str,
                             params: Dict, completeness: InputCompleteness) -> float:
        """Calculate confidence in the parsing"""
        score = 0.0

        # Intent detection confidence
        if intent != "unknown":
            score += 0.25

        # Context detection confidence
        if context != "general":
            score += 0.25

        # Parameter extraction confidence
        if params:
            score += 0.25

        # Completeness confidence
        completeness_scores = {
            InputCompleteness.COMPLETE: 0.25,
            InputCompleteness.PARTIAL: 0.15,
            InputCompleteness.SPARSE: 0.10,
            InputCompleteness.FRAGMENT: 0.05
        }
        score += completeness_scores.get(completeness, 0.0)

        return min(score, 1.0)

    def format_for_llm(self, parsed: ParsedInput) -> str:
        """
        Format parsed input for LLM consumption

        Returns a prompt that can be sent to an AI model for further processing
        """
        template = f"""# Sparse Input Processing

**Original Input:** {parsed.original}

**Analysis:**
- Intent: {parsed.intent}
- Context: {parsed.context}
- Completeness: {parsed.completeness.value} (confidence: {parsed.confidence:.2%})

**Extracted Parameters:**
{self._format_params(parsed.extracted_params)}

**Missing Information:**
{', '.join(parsed.missing_fields) if parsed.missing_fields else 'None'}

**Suggested Action:**
{parsed.suggested_prompt}

**Instructions:**
Based on the analysis above, please generate a complete and actionable command or query.
If information is missing, provide sensible defaults or ask for clarification.
"""
        return template

    def _format_params(self, params: Dict) -> str:
        """Format parameters for display"""
        if not params:
            return "None extracted"

        lines = []
        for key, value in params.items():
            lines.append(f"- {key}: {value}")
        return "\n".join(lines)

    def suggest_completions(self, parsed: ParsedInput) -> List[str]:
        """
        Suggest possible completions for sparse input

        Returns a list of suggested complete commands
        """
        suggestions = []

        if parsed.context == "dome" and parsed.intent == "create":
            if 'frequency' not in parsed.extracted_params:
                suggestions.append("Specify frequency (1-5)")
            if 'size' not in parsed.extracted_params:
                suggestions.append("Specify size with unit (e.g., '10 ft')")

        elif parsed.context == "material" and parsed.intent in ["create", "modify"]:
            if 'name' not in parsed.extracted_params:
                suggestions.append("Specify material name")

        elif parsed.context == "settings" and parsed.intent == "configure":
            suggestions.append("Specify setting in format: key=value")

        return suggestions
