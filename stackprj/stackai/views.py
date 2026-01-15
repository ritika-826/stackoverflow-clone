from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import os
from openai import OpenAI
from django.conf import settings
import json

# OpenRouter client
client = OpenAI(
    api_key=settings.OPENAI_API_KEY,
    base_url=settings.DEESEEK_BASE_URL
)

@csrf_exempt
def ai_suggest(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=400)

    try:
        data = json.loads(request.body)
        title = data.get("question", "").strip()
        if not title:
            return JsonResponse({"suggestions": []})

        prompt = f"Suggest 3 similar programming or tech-related questions for: {title}"

        # Call OpenRouter / DeepSeek
        response = client.chat.completions.create(
            model="deepseek/deepseek-chat-v3.1",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=300
        )

        # ✅ Access the content attribute, not dictionary
        content = response.choices[0].message.content

        suggestions = [
            s.strip("-•* \n")
            for s in content.split("\n")
            if s.strip()
        ]

        return JsonResponse({"suggestions": suggestions})

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({"suggestions": ["AI suggestion error."], "error": str(e)}, status=500)
