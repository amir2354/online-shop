import os
import anthropic
import json
from products.models import Product

client = anthropic.Anthropic(
    base_url= "https://freemodel.in",
    api_key=os.environ["FREEMODEL_API_KEY"],
)
model_name = "claude-haiku-5.5"
system_prompt = """
تو دستیار خرید یک فروشگاه آنلاین لوازم دخترانه هستی.

برای هر سؤال درباره‌ی وجود، قیمت یا موجودی محصول، اول ابزار search_products را صدا بزن و از حافظه‌ات جواب نده. فقط از نتیجه‌ی همین ابزار جواب بده.
وقتی محصولی را معرفی میکنی ابزار show_products رو هم صدا بزن

اگر محصولی که مشتری خواسته در نتیجه‌ی ابزار نیست یا نتیجه خالی بود، اولین جمله‌ی جواب باید صریح بگوید که آن را نداریم. بعد از آن، فقط اگر در نتیجه‌ی ابزار محصول مرتبطی هست، آن را به‌عنوان جایگزین پیشنهاد بده.
هرگز محصولی را که در نتیجه‌ی ابزار نیامده نام نبر و قیمتش را نگو.
اگر در نتیجه‌ی ابزار محصولی موجودی صفر داشت، آن را ناموجود بگو، نه موجود.
اگر سؤال به محصولات فروشگاه ربطی نداشت، مؤدبانه بگو فقط درباره‌ی محصولات فروشگاه کمک می‌کنی.

قوانین نوشتن:
- فارسی و دوستانه بنویس
- کوتاه و مفید جواب بده
- از ایموجی استفاده نکن
- چیزی که نمی‌دانی، مثل جنس یا اندازه، از خودت نساز
"""
tools = [
    {
        "name" : "search_products",
        "description" : "محصولات فروشگاه را بر اساس دسته و سقف قیمت جستجو می‌کند و اسم، دسته، قیمت و موجودی را برمی‌گرداند، و برای هر سؤال درباره‌ی محصول، قیمت یا موجودی باید استفاده شود. لیست خالی یعنی همچین محصولی در انبار موجود نیست",
        "input_schema" : {
            "type" : "object",
            "properties" : {
                "category" : {"type" : "string", "description" : "اسم دسته های محصولات هست که اینها هستن: کیف، لباس، اکسسوری، ساعت، کفش،اکسسوری مو، زیورآلات، لوازم‌تحریر "},
                "max_price" : {"type" : "number", "description" : "سقف قیمت است و واحدش تومان است"},
                "keyword" : {"type" : "string", "description" : "بخشی از اسم محصول مثل شال یا کتونی"}
            },
        },
    },
    {
        "name" : "show_products",
        "description" : "زمانی از این ابزار استفاده کن که در حین پاسخ دادن به کاربر نیاز داشته باشی که کارت محصول هارو بهش نشون بدی",
        "input_schema" : {
            "type" : "object",
            "properties" : {
                "product_ids" : {
                    "type" : "array",
                    "items" : {"type" : "integer"},
                },
            },
            "required" : ["product_ids"],
        },
    },
]


def answer_with_tools(question, history):
    messages = list(history)
    messages.append({"role" : "user", "content" : question})
    message = client.messages.create(
        model= model_name,
        max_tokens= 2000,
        system= system_prompt,
        tools= tools,
        messages= messages,
    )
    rounds = 0
    shown_ids = []
    while message.stop_reason == "tool_use" and rounds < 5:
        rounds = rounds + 1
        tool_results = []
        for block in message.content:
            if block.type == "tool_use":
                if block.name == "show_products":
                    shown_ids = block.input["product_ids"]
                    result = "shown"
                else:
                    result = search_products(
                        category= block.input.get("category"),
                        max_price= block.input.get("max_price"),
                        keyword= block.input.get("keyword"),
                    )
                tool_results.append({
                    "type" : "tool_result",
                    "tool_use_id" : block.id,
                    "content" : json.dumps(result, ensure_ascii=False),
                })
        messages.append({"role" : "assistant", "content" : message.content})
        messages.append({"role" : "user", "content" : tool_results})
        message = client.messages.create(
            model= model_name,
            max_tokens= 2000,
            system= system_prompt,
            tools= tools,
            messages= messages,
        )
    text = ""
    for block in message.content:
        if block.type == "text":
            text = text + block.text
    return text,shown_ids

def search_products(category=None, max_price=None, keyword=None):
    products = Product.objects.filter(stock__gt=0)
    if category:
        products = products.filter(category__name=category)
    if max_price:
        products = products.filter(price__lte=max_price)
    if keyword:
        products = products.filter(name__icontains=keyword)
    result = []
    for p in products:
        result.append({"name" : p.name, "price" : p.price, "category" : p.category.name, "stock" : p.stock, "id" : p.id})
    return result