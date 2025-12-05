import logging
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler

# লগিং সেটআপ
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# কনভারসেশন স্টেটস
WAITING_PHONE, WAITING_AMOUNT = range(2)

# API URL
API_URL = "https://bj-x-coder.top/bo_m_ber.php"

# /start কমান্ড
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    welcome_msg = f"""
👋 Hello {user.first_name}!

📞 **Phone & Amount Checker Bot**

👉 **Please send your phone number:**
Example: 01757167648

Type /cancel anytime to stop.
"""
    
    await update.message.reply_text(welcome_msg)
    return WAITING_PHONE

# ফোন নাম্বার রিসিভ
async def receive_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text.strip()
    
    # ভ্যালিডেশন
    if not phone.isdigit() or len(phone) < 10:
        await update.message.reply_text(
            "❌ Invalid phone number!\n"
            "Please send a valid phone number (digits only, min 10 digits):"
        )
        return WAITING_PHONE
    
    # ফোন সেভ করি
    context.user_data['phone'] = phone
    
    await update.message.reply_text(
        f"✅ Phone received: {phone}\n\n"
        "💰 **Now send the amount:**\n"
        "Example: 50"
    )
    return WAITING_AMOUNT

# অ্যামাউন্ট রিসিভ
async def receive_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    amount = update.message.text.strip()
    
    # ভ্যালিডেশন
    if not amount.replace('.', '', 1).isdigit():
        await update.message.reply_text(
            "❌ Invalid amount!\n"
            "Please send a valid amount (numbers only):\n"
            "Example: 50"
        )
        return WAITING_AMOUNT
    
    phone = context.user_data.get('phone')
    
    # API কল প্রসেসিং মেসেজ
    processing_msg = await update.message.reply_text("⏳ Processing... Please wait")
    
    try:
        # API কল
        url = f"{API_URL}?phone={phone}&amount={amount}"
        response = requests.get(url, timeout=10)
        
        # রেজাল্ট পাঠানো
        if response.status_code == 200:
            result = response.text
            
            # যদি রেসপন্স খুব বড় হয়
            if len(result) > 3000:
                result = result[:3000] + "\n\n⚠️ Result was too long, showing first part only."
            
            await update.message.reply_text(
                f"✅ **Processing Complete!**\n\n"
                f"📱 **Phone:** `{phone}`\n"
                f"💰 **Amount:** `{amount}`\n\n"
                f"📄 **Result:**\n"
                f"```\n{result}\n```",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                f"❌ **API Error!**\n\n"
                f"Status Code: {response.status_code}\n"
                f"Error: {response.text}"
            )
    
    except Exception as e:
        await update.message.reply_text(f"❌ **Error:** {str(e)}")
    
    finally:
        # কনভারসেশন শেষ
        await processing_msg.delete()
        context.user_data.clear()
        return ConversationHandler.END

# ক্যান্সেল কমান্ড
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Operation cancelled. Type /start to begin again.")
    context.user_data.clear()
    return ConversationHandler.END

# মেইন ফাংশন
def main():
    # আপনার বট টোকেন
    TOKEN = "8533342038:AAFH405729czZYrMOIiAI_iSInL1wiLZ-fk"
    
    # অ্যাপ্লিকেশন তৈরি
    application = Application.builder().token(TOKEN).build()
    
    # কনভারসেশন হ্যান্ডলার
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            WAITING_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_phone)],
            WAITING_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_amount)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    
    # হ্যান্ডলার যোগ
    application.add_handler(conv_handler)
    
    # বট শুরু
    print("🤖 Bot is starting...")
    print("📱 Go to Telegram and start your bot!")
    print("🛑 Press Ctrl+C to stop")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
