from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .ai import answer_with_tools

@login_required
def chat(request):
    question = ""
    answer = ""
    if request.method == "POST":
        question = request.POST.get("question", "").strip()
        if question:
            try:
                answer = answer_with_tools(question)
            except Exception:
                answer = "الان نمی‌توانم پاسخ بدهم. کمی بعد دوباره امتحان کن."
    return render(request, "assistant/chat.html", {"question": question, "answer": answer})