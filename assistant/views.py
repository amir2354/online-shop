
from django.shortcuts import render
from products.models import Product
from django.contrib.auth.decorators import login_required
from .ai import answer_with_tools
from django.core.cache import cache

@login_required
def chat(request):
    question = ""
    answer = ""
    products = []
    history = request.session.get("chat_history", [])
    if request.method == "POST":
        if "new_chat" in request.POST:
            history = []
            request.session['chat_history'] = history
        question = request.POST.get("question", "").strip()
        if question:
            key = "AI_limit_" + str(request.user.id)
            cache.add(key, 0, 86400)
            if cache.get(key) >= 10:
                answer = "سقف سوال های شما پر شده، بعدا دوباره امتحان کن!"
            else :
                cache.incr(key)
                try:
                    answer, shown_ids = answer_with_tools(question, history)
                    products = Product.objects.filter(id__in = shown_ids)
                    history.append({"role": "user", "content": question})
                    history.append({"role": "assistant", "content": answer})
                    history = history[-10:]
                    request.session['chat_history'] = history
                except Exception:
                    answer = "الان نمی‌توانم پاسخ بدهم. کمی بعد دوباره امتحان کن."
            
    return render(request, "assistant/chat.html", {"question": question, "answer": answer, "history" : history, "products" : products})