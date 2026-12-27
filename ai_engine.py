
import os
from dotenv import load_dotenv

load_dotenv()


def get_ai_recommendation(analysis):
    # Import the optional SDK only when recommendations are requested, so
    # image analysis and enhancement can still start without that package.
    try:
        from adaption import Adaption
    except ImportError as error:
        raise RuntimeError(
            "The Adaption SDK is not installed; AI recommendations are unavailable."
        ) from error

    """
    Generate road safety recommendations
    using the Adaption API.
    """

    api_key = os.getenv("ADAPTION_API_KEY")

    if not api_key:
        raise ValueError("ADAPTION_API_KEY is missing from .env")

    client = Adaption(api_key=api_key)

    prompt = f"""
    You are FogGuard AI, a road safety assistant.

    Analyze these computer vision indicators:

    Brightness: {analysis['brightness']}
    Contrast: {analysis['contrast']}
    Haze indicator: {analysis['haze_indicator']}
    Estimated visibility: {analysis['visibility']}
    Risk category: {analysis['risk']}

    Provide:
    1. Road condition explanation.
    2. Potential safety risks.
    3. Five practical driving safety recommendations.

    Important:
    - Do not claim that these measurements are certified.
    - Do not invent road objects or traffic conditions.
    - Clearly explain uncertainty.
    """

    response = client.responses.create(
        model="qwen3.5-397b",
        instructions="Give clear, practical road safety advice.",
        input=prompt
    )

    return response.output_text


if __name__ == "__main__":
    sample_analysis = {
        "brightness": 85,
        "contrast": 32,
        "haze_indicator": 68,
        "visibility": "Low",
        "risk": "High"
    }

    try:
        result = get_ai_recommendation(sample_analysis)
        print("\nFOGGUARD AI RESPONSE\n")
        print(result)

    except Exception as error:
        print("Adaption integration error:", error)
