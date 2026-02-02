"""
functions.py
Each function handles ONE CASE
"""

def case_1_delivery_type(text, context):
    context["delivery_type"] = text
    print("🤖 Aap kya order karna chahte hain?")
    return 2


def case_2_order_item(text, context):
    context["order_item"] = text
    print("🤖 Quantity bataein")
    return 3


def case_3_quantity(text, context):
    context["quantity"] = text
    print("🤖 Kya kuch aur chahiye?")
    return 4


def case_4_extra(text, context):
    context["extra"] = text

    print("\n✅ ORDER SUMMARY")
    for k, v in context.items():
        display_rev = v[::-1]
        print(f"{k}: {display_rev}")

    print("\n🤖 Shukriya! Aapka order complete ho gaya.")
    return None   # END CONVERSATION
