
from src.owner.owner_queries import (
    get_all_products,
    get_low_stock_products,
    get_total_sales,
    get_total_products,
    get_review_analytics
)


def answer_owner_question(question):
    question = question.lower().strip()
    question = " ".join(question.split())

    # 1. Customer Review Analytics
    review_keywords = [
        "customer review",
        "customer reviews",
        "total reviews",
        "reviews analyzed",
        "review analytics",
        "sentiment analysis",
        "positive reviews",
        "negative reviews",
        "neutral reviews",
        "কাস্টমার রিভিউ",
        "customer review কয়টি",
        "মোট রিভিউ",
        "রিভিউ বিশ্লেষণ",
        "পজিটিভ রিভিউ",
        "নেগেটিভ রিভিউ",
        "নিউট্রাল রিভিউ",
        "positive, negative",
        "positive negative neutral"
    ]

    if any(word in question for word in review_keywords):
        stats = get_review_analytics()

        return (
            "Customer Review Analytics:\n\n"
            f"Total Reviews Analyzed: {stats['total']}\n"
            f"Positive Reviews: {stats['positive']}\n"
            f"Negative Reviews: {stats['negative']}\n"
            f"Neutral Reviews: {stats['neutral']}"
        )

    # 2. Product count
    product_count_keywords = [
        "how many products",
        "total products",
        "number of products",
        "কয়টি পণ্য",
        "কতগুলো পণ্য",
        "মোট পণ্য",
        "মোট কয়টি পণ্য"
    ]

    if any(word in question for word in product_count_keywords):
        total = get_total_products()
        return f"দোকানে বর্তমানে মোট {total}টি পণ্য রয়েছে।"

    # 3. Low stock
    low_stock_keywords = [
        "low stock",
        "low in stock",
        "stock running low",
        "stock is low",
        "which products are low",
        "কম স্টক",
        "স্টক কম",
        "stock কম",
        "কম stock",
        "স্টক শেষ",
        "শেষের দিকে",
        "minimum stock"
    ]

    if any(word in question for word in low_stock_keywords):
        products = get_low_stock_products()

        if not products:
            return "বর্তমানে কোনো পণ্যের stock কম নেই।"

        answer = "নিচের পণ্যগুলোর stock কম:\n"

        for product in products:
            answer += (
                f"- {product['product_name']}: "
                f"বর্তমান stock {product['stock_quantity']} units "
                f"(Minimum stock: {product['min_stock_level']})\n"
            )

        return answer

    # 4. Total sales
    sales_keywords = [
        "total sales",
        "total revenue",
        "মোট বিক্রি",
        "মোট সেল",
        "মোট আয়",
        "বিক্রির পরিমাণ"
    ]

    if any(word in question for word in sales_keywords):
        total = get_total_sales()
        return f"মোট বিক্রির পরিমাণ: ৳{total:,.2f}"

    # 5. Product list and stock
    product_keywords = [
        "product list",
        "all products",
        "show products",
        "list of products",
        "পণ্যের তালিকা",
        "সব পণ্য",
        "পণ্যের দাম",
        "স্টক কত",
        "বর্তমান স্টক"
    ]

    if any(word in question for word in product_keywords):
        products = get_all_products()

        if not products:
            return "দোকানে বর্তমানে কোনো পণ্য নেই।"

        answer = "দোকানের পণ্য ও বর্তমান stock:\n"

        for product in products:
            answer += (
                f"- {product['product_name']} | "
                f"Price: ৳{product['price']} | "
                f"Stock: {product['stock_quantity']}\n"
            )

        return answer

    # 6. Unsupported questions
    return (
        "দুঃখিত, প্রশ্নটি বুঝতে পারিনি। "
        "পণ্যের তালিকা, দাম, stock, low stock, "
        "total sales অথবা customer reviews সম্পর্কে প্রশ্ন করুন।"
    )
