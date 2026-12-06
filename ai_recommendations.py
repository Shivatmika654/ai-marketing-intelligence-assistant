
import os
import json

from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_recommendations(audit_results):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return {
            "error": "Gemini API key is missing. Check your .env file."
        }

    try:

        client = genai.Client(api_key=api_key)

        prompt = f"""
You are an expert SEO consultant and digital marketing strategist.

Analyze the following actual SEO audit results:

{json.dumps(audit_results, indent=2, default=str)}

Your task is to generate exactly 5 practical SEO recommendations.

IMPORTANT RULES:

1. Base recommendations on the supplied audit results.
2. Never invent SEO problems that are not supported by the audit.
3. If fewer than 5 actionable issues exist, provide relevant
   optimization opportunities and clearly identify them as suggestions.
4. Do not invent website performance measurements.
5. Do not change or recalculate the original SEO score.
6. Use simple professional language.
7. Avoid duplicate recommendations.

For each recommendation provide:

- issue: The SEO problem or opportunity.
- priority: HIGH, MEDIUM, or LOW.
- reason: Why this matters for SEO.
- solution: The recommended improvement.
- expected_impact: The potential benefit, without guaranteeing rankings.
- action_steps: Exactly 3 practical implementation steps.

Priority guidelines:

HIGH:
Important technical SEO issues that should be addressed first.

MEDIUM:
Improvements that can strengthen website optimization.

LOW:
Minor improvements and additional optimization opportunities.

Return ONLY valid JSON in this exact structure:

{{
    "recommendations": [
        {{
            "issue": "SEO issue or opportunity",
            "priority": "HIGH",
            "reason": "Why this matters",
            "solution": "Recommended solution",
            "expected_impact": "Potential SEO benefit",
            "action_steps": [
                "First action",
                "Second action",
                "Third action"
            ]
        }}
    ]
}}

Do not include Markdown code fences or explanations outside the JSON.
"""

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if not response.text:
            return {
                "error": "Gemini returned an empty response."
            }

        # Remove Markdown code fences if returned by Gemini.

        response_text = response.text.strip()

        if response_text.startswith("```"):
            response_text = response_text.replace(
                "```json", "", 1
            )

            if response_text.endswith("```"):
                response_text = response_text[:-3]

            response_text = response_text.strip()

        # Convert Gemini JSON response into Python dictionary.

        recommendations = json.loads(response_text)

        if not isinstance(recommendations, dict):
            raise ValueError("Unexpected Gemini response format.")

        items = recommendations.get("recommendations")

        if not isinstance(items, list) or len(items) != 5:
            raise ValueError(
                "Gemini did not return exactly 5 recommendations."
            )

        valid_priorities = {"HIGH", "MEDIUM", "LOW"}

        for item in items:

            if not isinstance(item, dict):
                raise ValueError("Invalid recommendation item.")

            required_fields = [
                "issue",
                "priority",
                "reason",
                "solution",
                "expected_impact",
                "action_steps"
            ]

            for field in required_fields:
                if field not in item:
                    raise ValueError(
                        f"Missing recommendation field: {field}"
                    )

            if item["priority"] not in valid_priorities:
                raise ValueError("Invalid priority classification.")

            if (
                not isinstance(item["action_steps"], list)
                or len(item["action_steps"]) != 3
            ):
                raise ValueError("Each recommendation needs 3 action steps.")

        return recommendations

    except json.JSONDecodeError:
        return {
            "error": "Gemini returned invalid JSON. Please try again."
        }

    except Exception as error:
        return {
            "error": f"AI recommendation error: {error}"
        }
