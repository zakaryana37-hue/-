
import telebot
import random
import json
import re
import difflib
import time
import os

# =====================================
# ԿԱՐԳԱՎՈՐՈՒՄՆԵՐ
# =====================================

BOT_TOKEN = "9051646607:AAHl_aXeDO4m4QCz1wJ8edLfxZOkskNXOnY"
OWNER = "Armohh"

bot = telebot.TeleBot(BOT_TOKEN)

GROUPS_FILE = "groups.json"
enabled_groups = set()
games = {}

# =====================================
# ՀՐԱՄԱՆՆԵՐԻ ՄԵՆՅՈՒ
# =====================================

def setup_commands():
    commands = [
        telebot.types.BotCommand("start", "Սկսել խաղը"),
        telebot.types.BotCommand("stop", "Ավարտել խաղը"),
        telebot.types.BotCommand("skip", "Բաց թողնել հանելուկը")
    ]

    bot.set_my_commands(
        commands,
        scope=telebot.types.BotCommandScopeAllGroupChats()
    )

# =====================================
# ԽՄԲԵՐԻ ԹՈՒՅԼՏՎՈՒԹՅՈՒՆ
# =====================================

def load_groups():
    try:
        with open(GROUPS_FILE, "r", encoding="utf-8") as f:
            return set(int(x) for x in json.load(f))
    except:
        return set()

def save_groups():
    with open(GROUPS_FILE, "w", encoding="utf-8") as f:
        json.dump(list(enabled_groups), f)

enabled_groups = load_groups()

# =====================================
# ՍԵՓԱԿԱՆԱՏԻՐՈՋ ՍՏՈՒԳՈՒՄ
# =====================================

def is_owner(user):
    return (
        user.username is not None
        and user.username.lower() == OWNER.lower()
    )

def is_bot_admin(chat_id):
    try:
        member = bot.get_chat_member(
            chat_id,
            bot.get_me().id
        )
        return member.status in ("administrator", "creator")
    except:
        return False

# =====================================
# ՀԱՆԵԼՈՒԿՆԵՐ
# =====================================

RIDDLES = [
    ("Ի՞նչն է միշտ գալիս, բայց երբեք չի հասնում։",
     ["վաղը", "հաջորդ օրը"]),

    ("Որքան շատ է չորացնում, այնքան ավելի է թրջվում։ Ի՞նչ է։",
     ["սրբիչ"]),

    ("Ունի քաղաքներ, բայց չունի տներ, ունի գետեր, բայց չունի ջուր։",
     ["քարտեզ"]),

    ("Ո՞ր ամիսն ունի առնվազն քսանութ օր։",
     ["բոլոր ամիսները"]),

    ("Ինչքան շատ ես վերցնում ինձանից, այնքան մեծանում եմ։",
     ["փոս"]),

    ("Բերան չունեմ, բայց խոսում եմ։ Ի՞նչ եմ։",
     ["արձագանք"]),

    ("Ունի աչքեր, բայց չի տեսնում։",
     ["կարտոֆիլ"]),

    ("Պատկանում է քեզ, բայց ուրիշներն ավելի շատ են օգտագործում։",
     ["անուն", "քո անունը"]),

    ("Ի՞նչն է կոտրվում առանց դիպչելու։",
     ["խոստում"]),

    ("Ի՞նչն է բարձրանում, բայց երբեք չի իջնում։",
     ["տարիքը", "տարիք"]),

    ("Ունի շատ ստեղներ, բայց ոչ մի դուռ չի բացում։",
     ["դաշնամուր"]),

    ("Միշտ քո դիմաց է, բայց չես կարող տեսնել։",
     ["ապագա", "ապագան"]),

    ("Գիշերը գալիս է, առավոտյան անհետանում։",
     ["երազ", "երազը"]),

    ("Լույս է տալիս, բայց ինքն աստիճանաբար փոքրանում է։",
     ["մոմ"]),

    ("Ունի պարանոց, բայց գլուխ չունի։",
     ["շիշ"]),

    ("Վազում է, բայց ոտքեր չունի։",
     ["գետ", "ջուր"]),

    ("Լիքը անցքեր ունի, բայց կարող է ջուր պահել։",
     ["սպունգ"]),

    ("Առանց թևերի թռչում է, առանց աչքերի լաց լինում։",
     ["ամպ"]),

    ("Ունի մեկ աչք, բայց չի տեսնում։",
     ["ասեղ"]),

    ("Օգտագործելիս կարճանում է։",
     ["մատիտ"]),

    ("Լուռ է, բայց հազարավոր պատմություններ է պատմում։",
     ["գիրք"]),

    ("Ունի ձեռք, բայց չի կարող ծափ տալ։",
     ["ժամացույց"]),

    ("Ի՞նչը կարող ես պահել միայն այն ժամանակ, երբ տալիս ես։",
     ["խոստում"]),

    ("Ունի ատամներ, բայց չի կծում։",
     ["սանր"]),

    ("Ի՞նչն է ջրի մեջ ընկնում, բայց չի թրջվում։",
     ["ստվեր"]),

    ("Ունի գլուխ և պոչ, բայց մարմին չունի։",
     ["մետաղադրամ"]),

    ("Ինչն է ձմռանը գալիս սպիտակ, իսկ գարնանը անհետանում։",
     ["ձյուն"]),

    ("Ի՞նչն է բարձրանում երկինք, բայց թռչուն չէ։",
     ["ծուխ"]),

    ("Ունի ոտքեր, բայց չի քայլում։",
     ["սեղան", "աթոռ"]),

    ("Ի՞նչն է միշտ քո հետևից գալիս, բայց մթության մեջ անհետանում։",
     ["ստվեր"]),

    ("Ունի էջեր, բայց ծառ չէ։",
     ["գիրք"]),

    ("Ի՞նչն է առանց ոտքերի ճանապարհ անցնում։",
     ["նամակ"]),

    ("Ունի ատամներ, բայց չի ուտում։",
     ["սանր"]),

    ("Ի՞նչն է ամբողջ օրը պտտվում, բայց տեղից չի շարժվում։",
     ["ժամացույց"]),

    ("Ի՞նչն ունի թևեր, բայց թռչուն չէ։",
     ["ինքնաթիռ"]),

    ("Ինչքան շատ է լինում, այնքան քիչ ես տեսնում։",
     ["մթություն", "խավար"])
]

# =====================================
# ՀԱՅԱՏԱՌ ՍՏՈՒԳՈՒՄ
# =====================================

def armenian_only(text):

    if not re.search(r"[Ա-Ֆա-ֆև]", text):
        return False

    if re.search(r"[A-Za-zА-Яа-яЁё]", text):
        return False

    return True

# =====================================
# ՊԱՏԱՍԽԱՆԻ ՄԱՔՐՈՒՄ
# =====================================

def normalize(text):
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# =====================================
# ՊԱՏԱՍԽԱՆԻ ՍՏՈՒԳՈՒՄ
# =====================================

def check_answer(text, answers):

    text = normalize(text)

    for answer in answers:

        answer = normalize(answer)

        if text == answer:
            return "correct"

        if len(text) >= 4 and len(answer) >= 4:

            ratio = difflib.SequenceMatcher(
                None,
                text,
                answer
            ).ratio()

            if ratio >= 0.82:
                return "close"

    return "wrong"

# =====================================
# INLINE ԿՈՃԱԿՆԵՐ
# =====================================

def approval_keyboard(chat_id):

    markup = telebot.types.InlineKeyboardMarkup()

    markup.add(
        telebot.types.InlineKeyboardButton(
            "👑 Թույլատրել @Armohh",
            callback_data=f"approve:{chat_id}"
        )
    )

    return markup

def game_keyboard(chat_id, round_id):

    markup = telebot.types.InlineKeyboardMarkup()

    markup.add(
        telebot.types.InlineKeyboardButton(
            "⏭ Բաց թողնել հանելուկը",
            callback_data=f"skip:{chat_id}:{round_id}"
        )
    )

    return markup

def next_keyboard(chat_id, round_id):

    markup = telebot.types.InlineKeyboardMarkup()

    markup.add(
        telebot.types.InlineKeyboardButton(
            "🧩 Հաջորդ հանելուկը",
            callback_data=f"next:{chat_id}:{round_id}"
        )
    )

    return markup

# =====================================
# ԹՈՒՅԼՏՎՈՒԹՅԱՆ ՀԱՅՑ
# =====================================

def request_approval(chat_id):

    if not is_bot_admin(chat_id):
        return

    bot.send_message(
        chat_id,
        "🇦🇲 Բարև։ Ես հայկական հանելուկների բոտն եմ։\n\n"
        "Սպասում եմ @Armohh-ի թույլտվությանը։ 👑",
        reply_markup=approval_keyboard(chat_id)
    )

# =====================================
# ԲՈՏԻ ԱԴՄԻՆ ԴԱՌՆԱԼԸ
# =====================================

@bot.my_chat_member_handler()
def bot_status(update):

    chat_id = update.chat.id
    status = update.new_chat_member.status

    if status == "administrator":

        request_approval(chat_id)

    elif status in ("left", "kicked", "member"):

        enabled_groups.discard(chat_id)
        save_groups()

        games.pop(chat_id, None)

# =====================================
# ԹՈՒՅԼՏՎՈՒԹՅՈՒՆ
# =====================================

@bot.callback_query_handler(
    func=lambda c: c.data.startswith("approve:")
)
def approve(call):

    if not is_owner(call.from_user):

        bot.answer_callback_query(
            call.id,
            "Միայն @Armohh-ը կարող է թույլատրել։",
            show_alert=True
        )
        return

    chat_id = int(call.data.split(":")[1])

    if call.message.chat.id != chat_id:

        bot.answer_callback_query(
            call.id,
            "Սխալ խումբ։"
        )
        return

    if not is_bot_admin(chat_id):

        bot.answer_callback_query(
            call.id,
            "Բոտը պետք է ադմին լինի։",
            show_alert=True
        )
        return

    enabled_groups.add(chat_id)
    save_groups()

    bot.answer_callback_query(
        call.id,
        "Թույլտվությունը հաստատված է։"
    )

    bot.send_message(
        chat_id,
        "👑 @Armohh-ը թույլատրեց աշխատանքն այս խմբում։\n\n"
        "Բոլորդ կարող եք օգտագործել /start, /stop, /skip։"
    )

# =====================================
# START
# =====================================

@bot.message_handler(commands=["start"])
def start(message):

    if message.chat.type not in ("group", "supergroup"):
        return

    chat_id = message.chat.id

    if not is_bot_admin(chat_id):

        bot.reply_to(
            message,
            "Բոտը պետք է ադմին լինի։"
        )
        return

    if chat_id not in enabled_groups:

        request_approval(chat_id)
        return

    if chat_id in games and not games[chat_id]["solved"]:

        bot.reply_to(
            message,
            "Խաղն արդեն ընթացքի մեջ է։ 🧐"
        )
        return

    send_riddle(chat_id)

# =====================================
# STOP
# =====================================

@bot.message_handler(commands=["stop"])
def stop(message):

    if message.chat.type not in ("group", "supergroup"):
        return

    chat_id = message.chat.id

    if chat_id not in enabled_groups:
        return

    games.pop(chat_id, None)

    bot.reply_to(
        message,
        "🛑 Խաղն ավարտված է։\n"
        "Նոր խաղի համար գրիր /start։"
    )

# =====================================
# SKIP
# =====================================

@bot.message_handler(commands=["skip"])
def skip_command(message):

    if message.chat.type not in ("group", "supergroup"):
        return

    chat_id = message.chat.id

    if chat_id not in enabled_groups:
        return

    if chat_id not in games:
        return

    send_riddle(chat_id)

# =====================================
# ՆՈՐ ՀԱՆԵԼՈՒԿ
# =====================================

def send_riddle(chat_id):

    if chat_id not in enabled_groups:
        return

    old = games.get(chat_id, {})

    used = old.get("used", [])

    available = [
        i for i in range(len(RIDDLES))
        if i not in used
    ]

    if not available:

        used = []
        available = list(range(len(RIDDLES)))

    index = random.choice(available)
    used.append(index)

    round_id = old.get("round", 0) + 1

    games[chat_id] = {
        "index": index,
        "used": used,
        "round": round_id,
        "solved": False,
        "message_id": None
    }

    sent = bot.send_message(
        chat_id,
        "🇦🇲 ՆՈՐ ՀԱՆԵԼՈՒԿ\n\n"
        + RIDDLES[index][0]
        + "\n\n🧐 Պատասխանիր հենց այս հաղորդագրությանը Reply անելով։",
        reply_markup=game_keyboard(
            chat_id,
            round_id
        )
    )

    games[chat_id]["message_id"] = sent.message_id

# =====================================
# INLINE ԿՈՃԱԿՆԵՐ
# =====================================

@bot.callback_query_handler(
    func=lambda c: c.data.startswith(("skip:", "next:"))
)
def game_buttons(call):

    action, chat, round_id = call.data.split(":")

    chat_id = int(chat)
    round_id = int(round_id)

    if call.message.chat.id != chat_id:

        bot.answer_callback_query(
            call.id,
            "Սխալ խումբ։"
        )
        return

    if chat_id not in enabled_groups:

        bot.answer_callback_query(
            call.id,
            "Խաղն ակտիվ չէ։"
        )
        return

    game = games.get(chat_id)

    if not game or game["round"] != round_id:

        bot.answer_callback_query(
            call.id,
            "Այս հանելուկն արդեն ավարտվել է։"
        )
        return

    if action == "next" and not game["solved"]:

        bot.answer_callback_query(
            call.id,
            "Նախ ճիշտ պատասխանիր։ 🧐"
        )
        return

    bot.answer_callback_query(
        call.id,
        "Նոր հանելուկ։ 🧩"
    )

    send_riddle(chat_id)

# =====================================
# ՊԱՏԱՍԽԱՆՆԵՐ
# =====================================

@bot.message_handler(
    content_types=["text"],
    func=lambda m: not m.text.startswith("/")
)
def handle_message(message):

    if message.chat.type not in ("group", "supergroup"):
        return

    chat_id = message.chat.id

    if chat_id not in enabled_groups:
        return

    game = games.get(chat_id)

    if not game or game["solved"]:
        return

    # Միայն հանելուկի Reply-ը

    reply = message.reply_to_message

    if not reply:
        return

    if reply.message_id != game["message_id"]:
        return

    # Միայն հայատառ պատասխան

    if not armenian_only(message.text):

        bot.reply_to(
            message,
            "🇦🇲 Միայն հայատառ պատասխաններ են ընդունվում։\n"
            "Խնդրում եմ գրիր հայերեն։"
        )
        return

    answers = RIDDLES[game["index"]][1]

    result = check_answer(
        message.text,
        answers
    )

    if result == "correct":

        game["solved"] = True

        bot.reply_to(
            message,
            "🎉 ԱՊՐԵ՛Ս։ ՃԻՇՏ Է։ 👑\n\n"
            "Դու լուծեցիր հանելուկը։",
            reply_markup=next_keyboard(
                chat_id,
                game["round"]
            )
        )

    elif result == "close":

        bot.reply_to(
            message,
            "🧐 Շատ մոտ ես... Մի փոքր էլ մտածիր։"
        )

    else:

        bot.reply_to(
            message,
            "😏 Դեռ ճիշտ չէ։ Փորձիր ևս մեկ անգամ։"
        )

# =====================================
# ԳՈՐԾԱՐԿՈՒՄ
# =====================================

print("🇦🇲 ՀԱՆԵԼՈՒԿՆԵՐԻ ԲՈՏԸ ԳՈՐԾԱՐԿՎԱԾ Է")

while True:

    try:

        bot.delete_webhook()

        setup_commands()

        print("Բոտը պատրաստ է։")

        bot.infinity_polling(
            skip_pending=True,
            timeout=30,
            long_polling_timeout=30,
            allowed_updates=[
                "message",
                "callback_query",
                "my_chat_member"
            ]
        )

    except Exception as error:

        print("ՍԽԱԼ:", error)
        time.sleep(5)
