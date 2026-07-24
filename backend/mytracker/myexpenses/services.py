import re
from decimal import Decimal, InvalidOperation
from .models import UserProfile, Category, InboundMessage, Transaction

def parse_and_log_message(whatsapp_number, raw_text):
    # 1. Fetch or create UserProfile
    user, _ = UserProfile.objects.get_or_create(whatsapp_number=whatsapp_number)
    
    # 2. Log InboundMessage as pending
    msg = InboundMessage.objects.create(
        user=user, 
        raw_text=raw_text, 
        status='pending'
    )

    try:
        # Step A: Identify Amount via Regex (matches decimals, e.g., 150, 150.50, .99)
        # We look for the first structural numeric digits.
        amount_match = re.search(r'\b\d+(?:\.\d{1,2})?\b', raw_text)
        if not amount_match:
            raise ValueError("Could not detect a valid monetary amount.")
        amount = Decimal(amount_match.group(0))

        # Step B: Tokenize and Scan for Category
        text_lower = raw_text.lower()
        words = text_lower.split()
        
        matched_category = None
        category_match_word = ""
        
        categories = Category.objects.all()
        for cat in categories:
            if isinstance(cat.keywords, list):
                for keyword in cat.keywords:
                    if keyword.lower() in words:
                        matched_category = cat
                        category_match_word = keyword.lower()
                        break
            if matched_category:
                break
                
        # Default fallback
        if not matched_category:
            matched_category, _ = Category.objects.get_or_create(
                name="Uncategorized", 
                defaults={'keywords': []}
            )

        # Step C: Clean up for Merchant Name
        # Remove the detected amount
        cleaned_text = re.sub(r'\b' + re.escape(amount_match.group(0)) + r'\b', '', raw_text, count=1)
        
        # Remove the matched category keyword (case-insensitive)
        if category_match_word:
            pattern = re.compile(re.escape(category_match_word), re.IGNORECASE)
            cleaned_text = pattern.sub('', cleaned_text, count=1)
            
        # Strip transitional words & stray punctuation
        stop_words = {'at', 'from', 'for', 'spent', 'paid', 'rs', 'inr', 'rupees', '$', 'on'}
        final_words = []
        for word in cleaned_text.split():
            clean_word = re.sub(r'[^\w\s]', '', word) # Strip basic punctuation
            if clean_word.lower() not in stop_words and clean_word.strip():
                final_words.append(word)
                
        merchant_name = " ".join(final_words).strip() or "Unknown"

        # 3. Save Transaction & update message status
        Transaction.objects.create(
            user=user,
            message=msg,
            category=matched_category,
            amount=amount,
            merchant_name=merchant_name
        )

        msg.status = 'success'
        msg.save(update_fields=['status'])
        
        return f"✅ Success! Logged ${amount} at {merchant_name} ({matched_category.name})."

    except (ValueError, InvalidOperation, Exception) as e:
        msg.status = 'failed'
        msg.save(update_fields=['status'])
        return f"❌ Failed to parse expense. Error: {str(e)}"