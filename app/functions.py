"""
functions.py
Each function handles ONE CASE
"""

from google import genai
from google.genai import types

# Only run this block for Gemini Developer API
client = genai.Client(api_key='AIzaSyCs-BqgwlxQv0qATCPRnQfFi51-1-wjde0')

def detect_intent_urdu(user_response):
    #model = genai.GenerativeModel('gemini-1.5-flash')
    
    prompt = f"""Classify this Urdu response as 'yes' or 'no':
    "{user_response}"
    
    Reply only with: yes or no"""
    
    #response = model.generate_content(prompt)

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=types.Part.from_text(text=prompt),
        config=types.GenerateContentConfig(
            temperature=0,
            top_p=0.95,
            top_k=20,
        ),
    )

    result = response.text.strip().lower()
    
    return "yes" if "yes" in result else "no"

# Get free API key from: https://makersuite.google.com/app/apikey

def case_1_delivery_type(text, context):
    context["delivery_type"] = text
    print(f"Passed text to intent detection: {text}")
    text = text[::-1]
    print(f"Intent detected: {detect_intent_urdu(text)}")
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
    print(f"Passed text to intent detection: {text}")
    text = text[::-1]
    print(f"Intent detected: {detect_intent_urdu(text)}")
    print("\n✅ ORDER SUMMARY")
    for k, v in context.items():
        #display_rev = v[::-1]
        print(f"{k}: {v}")

    print("\n🤖 Shukriya! Aapka order complete ho gaya.")
    return None   # END CONVERSATION



#print(f"Intent detected: {detect_intent_urdu('نہیں شکریہ')}")