import telebot
import gspread
import sqlite3
from telebot import types
from datetime import datetime

import os
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
from collections import defaultdict

load_dotenv()
BOT_TOKEN = os.getenv("Telegram_token")

GOOGLE_JSON = "credentials.json"

bot = telebot.TeleBot(BOT_TOKEN)

#BD
db = sqlite3.connect('users.db', check_same_thread=False)
cursor = db.cursor() 


cursor.execute("""CREATE TABLE IF NOT EXISTS users(
    
   user_id integer,
   spreadsheet_id text,
   currency TEXT DEFAULT 'RUB',
   UNIQUE(user_id, spreadsheet_id)
    
)""")

def text2_2(id_user):
    cursor.execute(f"SELECT currency FROM users WHERE user_id = {id_user}")
    user = cursor.fetchone()
    CURRENCY = user[0]


    # ID уже подключённой Google-таблицы

    text2 = (f"""
Команды:
            
<b>[сумма], затем выберите категорию своей покупки из предложенного списка, и я это запишу.</b>
<b>Пример:</b>
<blockquote> 12000 здоровье и красота </blockquote>
            
Если перед суммой добавить знак +, она запишется как доход:
<b>[сумма] и выбор категории твоего заработка из предложенного списка </b>
<b>Пример:</b>
<blockquote>+100000 зарплата</blockquote>

Чтобы посмотреть статистику своих доходов и расходов напишите
<code>/stats</code>

Изменить базовую валюту можно командой
<code>/changecurrency</code>

Посмотреть список команд можно командой
<code>/help</code>

В качестве базовой валюты была установлена: {CURRENCY}   
    """)
    
    return text2



text1 = ("""
Привет! Я бот ФинМониторинг!👋
    
Давайте создадим таблицу📑 и привяжем к ней бота 💬
    
1.Для создания таблицы перейдите по ссылке <a href='https://shets.new'>shets.new</a>
    
2.Добавьте <code>finmonitoring@schoolproject-505115.iam.gserviceaccount.com</code> в качестве пользователя-редактора
    
3.Пришлите мне ссылку на новую созданную таблицу(просто скопируйте и отправьте мне), остальное я сделаю сам
    
Жду ссылку!
""")

def expense_keyboard():
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn = types.InlineKeyboardButton("🍔 Еда вне дома",
            callback_data="expense:Еда вне дома")
    btn1 = types.InlineKeyboardButton("🛒 Продукты",
            callback_data="expense:Продукты")
    markup.row(btn,btn1)
    btn2 = types.InlineKeyboardButton("🏠 Быт",
            callback_data="expense:Быт")
    btn3 = types.InlineKeyboardButton( "👕 Одежда и обувь",
            callback_data="expense:Одежда и обувь")
    markup.row(btn2,btn3)
    btn4 = types.InlineKeyboardButton("💊 Здоровье и красота",
            callback_data="expense:Здоровье и красота"
        )
    btn5 = types.InlineKeyboardButton("🚕 Транспорт",
            callback_data="expense:Транспорт"
        )
    markup.row(btn4,btn5)
    btn6 = types.InlineKeyboardButton("📱 Связь и интернет",
            callback_data="expense:Связь и интернет"
        )
    btn7 = types.InlineKeyboardButton("🏠 Жильё и коммунальные услуги",
            callback_data="expense:Жилье и коммунальные услуги"
        )
    markup.row(btn6,btn7)
    btn8 = types.InlineKeyboardButton("🎮 Развлечения",
            callback_data="expense:Развлечения"
        )
    btn9 = types.InlineKeyboardButton("📦 Другое",
            callback_data="expense:Другое"
        )
    markup.row(btn8,btn9)
    
    return markup


def income_keyboard():

    markup = types.InlineKeyboardMarkup(row_width=2)

    btn1 = types.InlineKeyboardButton(
        "💼 Зарплата",
        callback_data="income:Зарплата"
    )

    btn2 = types.InlineKeyboardButton(
        "💵 Аванс",
        callback_data="income:Аванс"
    )

    btn3 = types.InlineKeyboardButton(
        "🏆 Премия",
        callback_data="income:Премия"
    )

    btn4 = types.InlineKeyboardButton(
        "📦 Другое",
        callback_data="income:Другое"
    )

    markup.row(btn1, btn2)
    markup.row(btn3, btn4)

    return markup
    

def setup_google_table(spreadsheet_id, telegram_user):
    
    credentials = Credentials.from_service_account_file(
    GOOGLE_JSON,
    scopes=[
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    )
    
    gc = gspread.authorize(credentials)

    spreadsheet = gc.open_by_key(spreadsheet_id)



    expense_categories = [
        "Еда вне дома",
        "Продукты",
        "Быт",
        "Одежда и обувь",
        "Здоровье и красота",
        "Транспорт",
        "Связь и интернет",
        "Жилье и коммунальные услуги",
        "Развлечения",
        "Другое"
    ]

    income_categories = [
        "Зарплата",
        "Аванс",
        "Премия",
        "Другое"
    ]



    try:
        categories_sheet = spreadsheet.worksheet("Категории")
    except gspread.WorksheetNotFound:

        categories_sheet = spreadsheet.add_worksheet(
            title="Категории",
            rows=20,
            cols=2
        )

    # Заголовки
    categories_sheet.update(
        "A1:B1",
        [["Расходы", "Доходы"]]
    )

    categories_sheet.update(
        "A2:A11",
        [[category] for category in expense_categories]
    )

    categories_sheet.update(
        "B2:B5",
        [[category] for category in income_categories]
    )



    try:
        users_sheet = spreadsheet.worksheet("Пользователи")

    except gspread.WorksheetNotFound:

        
        users_sheet = spreadsheet.add_worksheet(
            title="Пользователи",
            rows=100,
            cols=1
        )

        
        users_sheet.append_row([
            "Username"
        ])


    user_name = telegram_user.first_name or "Без имени"


    existing_users = users_sheet.col_values(1)


    existing_users = existing_users[1:]

    if user_name not in existing_users:


        users_sheet.append_row([
            user_name
        ])


    try:
        expenses_sheet = spreadsheet.worksheet("Расходы")
    except gspread.WorksheetNotFound:

        expenses_sheet = spreadsheet.add_worksheet(
            title="Расходы",
            rows=1000,
            cols=6
        )

        expenses_sheet.append_row([
            "Дата",
            "Пользователь",
            "Категория",
            "Сумма",
            "Валюта",
            "Комментарий"
        ])



    try:
        income_sheet = spreadsheet.worksheet("Доходы")
    except gspread.WorksheetNotFound:

        income_sheet = spreadsheet.add_worksheet(
            title="Доходы",
            rows=1000,
            cols=6
        )

        income_sheet.append_row([
            "Дата",
            "Пользователь",
            "Категория",
            "Сумма",
            "Валюта",
            "Комментарий"
        ])

    return spreadsheet   

def currency():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn1 = types.InlineKeyboardButton("EUR", 
            callback_data="C:EUR")
    btn2 = types.InlineKeyboardButton("RUB",
            callback_data="C:RUB")
    markup.row(btn1, btn2)
    btn4 = types.InlineKeyboardButton("UAH",
            callback_data="C:UAH")
    btn5 = types.InlineKeyboardButton("AED",
            callback_data="C:AED")
    markup.row(btn4, btn5)
    return markup

    
    
@bot.message_handler(commands=['help'])
def help(message):
    cursor.execute(f"SELECT user_id FROM users WHERE user_id = {message.from_user.id}")
    user = cursor.fetchone()
    if user:
        text2 = text2_2(id_user=message.from_user.id)
        bot.send_message(message.chat.id, text=text2, parse_mode='HTML')
    else:
        bot.reply_to(message, "Для начала необходимо привязать бота к вашей Google таблице.")

@bot.message_handler(commands=['changecurrency'])
def changecurrency(message):
    bot.reply_to(message, "В какой валюте вы хотитие делать записи ?",reply_markup=currency())    
    
    
@bot.message_handler(commands=["start"])
def start(message): 
        cursor.execute(f"SELECT user_id,spreadsheet_id,currency FROM users WHERE user_id = {message.from_user.id}")
        user = cursor.fetchone()
        
        
        if user:
            spreadsheet_id = user[1]
            currency1 = user[2]
            bot.send_message(
                message.chat.id, 
                "Привет! Рад тебя видеть!\n\n"
                "📂Твоя таблица:\n"
                f"<a href ='https://docs.google.com/spreadsheets/d/{spreadsheet_id}'>https://docs.google.com/spreadsheets/d/{spreadsheet_id}\n\n</a>"
                f"Базовая валюта: {currency1}\n"
                "Чтобы изменить базовую валюту, напишите <b><code>/changecurrency</code></b>",
                parse_mode='HTML'
            )
            db.commit()

        else:
            bot.send_message(message.chat.id, text=text1, parse_mode='HTML')
   
   
@bot.callback_query_handler(
    func = lambda callback:
        callback.data.startswith("C:")       
)   
def curr(callback):
    currency_new = callback.data.split(":", 1)[1]
    cursor.execute(f"SELECT currency FROM users WHERE user_id = {callback.from_user.id}")
    user = cursor.fetchone()
    
    if user:
        cursor.execute(
        "UPDATE users SET currency = ? WHERE user_id = ?",
        (currency_new, callback.from_user.id)
        )
        db.commit()
        bot.edit_message_text(f"Ваша записываемая валюта была изменена на : {currency_new}", callback.message.chat.id, callback.message.message_id)
    else:
        bot.reply_to(
            
            callback.message,
            "❌ Ошибка.\n\n"
            
            "Для начала работы, вам нужно выполнить эти три пункта:\n\n"
            
            "1.Для создания таблицы перейдите по ссылке <a href='https://shets.new'>shets.new</a>\n\n"
            
            "2.Добавьте <code>finmonitoring@schoolproject-505115.iam.gserviceaccount.com</code> в качестве пользователя-редактора\n\n"
    
            "3.Пришлите мне ссылку на новую созданную таблицу(просто скопируйте и отправьте мне), остальное я сделаю сам\n\n"
                
            "Жду ссылку!",
                        
        
            parse_mode="HTML"
        )
    
@bot.message_handler(
    func=lambda message:
        message.text 
        and "https://docs.google.com/spreadsheets/d/" in message.text
)
def add_google_table(message):
    
    text_message = message.text.strip()
        
    if "https://docs.google.com/spreadsheets/d/" in text_message:
        try:
            id_users = message.from_user.id
            url = text_message
            spreadsheets_id = url.split("/d/")[1].split("/edit")[0]   
            cursor.execute(f"SELECT user_id FROM users WHERE user_id = {message.from_user.id}")        
            user = cursor.fetchone()
            if not user:
                bot.reply_to(message,'Ссылка принята! Настраиваю таблицу, это займет около 10 сек...')
                setup_google_table(
                        spreadsheets_id,
                        message.from_user
                                    )   
                cursor.execute(f"INSERT INTO users(user_id, spreadsheet_id) VALUES({id_users}, '{spreadsheets_id}')")
                db.commit()
                bot.reply_to(message,'✅ Таблица успешно настроена и подключена!')
                text2 = text2_2(id_user=id_users)
                bot.send_message(message.chat.id,text=text2, parse_mode='HTML')
            else:
                bot.reply_to(message, '⚠️ Твоя таблица уже была добавлена и готова к использованию.')
            
        except Exception as e:
            print(f"Ошибка: {e}")
            bot.reply_to(message,
                "❌ Не удалось подключить таблицу.\n"
                "Пожалуйста, убедитесь в том, что вы добавили бота в вашу Google таблицу и скинули корректную ссылку!"
            )    
    
pending_operation = {}  
      
@bot.message_handler(
    func=lambda message:
        message.text
        and not message.text.startswith("/") 
)

def add_expenses_income(message):
    
    text_message = message.text.strip()
    try:
        
        if text_message.startswith("+"):
            operation_type = "income"
            amount = text_message[1:].strip()
        else:
            operation_type = "expense"
            amount = text_message
        
        amount = float(amount)
        
        if amount <= 0:
            raise ValueError
        
        pending_operation[message.from_user.id] = {
            
            "amount" : amount,
            "type" : operation_type
            
        }
        
        cursor.execute(f"SELECT user_id,currency FROM users WHERE user_id = {message.from_user.id}")
        user = cursor.fetchone()
        CURRENCY = user[1]
        
        if operation_type == "expense":

            bot.send_message(
                message.chat.id,
                f"💸 Трата: <b>{amount:g} {CURRENCY}</b>\n\n"
                "Выберите категорию траты:",
                parse_mode="HTML",
                reply_markup=expense_keyboard()
            )

        else:

            bot.send_message(
                message.chat.id,
                f"💰 Заработок: <b>+{amount:g} {CURRENCY}</b>\n\n"
                "Выберите категорию заработка:",
                parse_mode="HTML",
                reply_markup=income_keyboard()
            )

    except (ValueError, TypeError, UnboundLocalError) as e:
        if "'NoneType' object is not subscriptable" in str(e):
            bot.reply_to(
                    message,
                    "❌ Ошибка.\n\n"
                    
                    "Для начала работы, вам нужно выполнить эти три пункта:\n\n"
                    
                    "1.Для создания таблицы перейдите по ссылке <a href='https://shets.new'>shets.new</a>\n\n"
                    
                    "2.Добавьте <code>finmonitoring@schoolproject-505115.iam.gserviceaccount.com</code> в качестве пользователя-редактора\n\n"
            
                    "3.Пришлите мне ссылку на новую созданную таблицу(просто скопируйте и отправьте мне), остальное я сделаю сам\n\n"
                        
                    "Жду ссылку!",
                                
                
                    parse_mode="HTML"
                )
        else:    
            bot.reply_to(
                message,
                "❌ Неверный формат.\n\n"
                
                "Напиши в нужном формате.\n"
                "<b>[сумма без комментария], затем выберите категорию</b>\n"
                "Пример:\n"
                "<code>200</code>\n"
                "<code>150</code>",
                parse_mode="HTML"
                
            )


@bot.callback_query_handler(
    func=lambda call:
        call.data.startswith("expense:")
        or call.data.startswith("income:")
)
def category_callback(call):

    user_id = call.from_user.id

    if user_id not in pending_operation:

        bot.answer_callback_query(
            call.id,
            "❌ Операция устарела. Введите сумму ещё раз."
        )

        return
    
    operation = pending_operation[user_id]

    amount = operation["amount"]
    
    operation_type = operation["type"]

    category = call.data.split(":", 1)[1]


    if operation_type == "expense":

        if not call.data.startswith("expense:"):
            bot.answer_callback_query(
                call.id,
                "❌ Ошибка категории."
            )
            return

    else:

        if not call.data.startswith("income:"):
            bot.answer_callback_query(
                call.id,
                "❌ Ошибка категории."
            )
            return



    try:

        cursor.execute(f" SELECT spreadsheet_id,currency FROM users WHERE user_id = {user_id}")

        user = cursor.fetchone()
        
        spreadsheet_id = user[0]
        CURRENCY = user[1]
        
        credentials = Credentials.from_service_account_file(
            GOOGLE_JSON,
            scopes=[
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive",
            ]
            )
            
        gc = gspread.authorize(credentials)
        
        
        spreadsheet = gc.open_by_key(spreadsheet_id)

        # Выбираем нужный лист
        if operation_type == "expense":

            sheet = spreadsheet.worksheet("Расходы")

            signed_amount = -amount

        else:

            sheet = spreadsheet.worksheet("Доходы")

            signed_amount = amount

        # Имя Telegram пользователя
        user_name = call.from_user.first_name or "Без имени"


        sheet.append_row([
            datetime.now().strftime("%d.%m.%Y %H:%M"),
            user_name,
            category,
            signed_amount,
            CURRENCY
        ])

        # Удаляем временную операцию
        del pending_operation[user_id]

        # Убираем "часики" с кнопки
        bot.answer_callback_query(
            call.id,
            "✅ Записано!"
        )

        # Изменяем сообщение
        if operation_type == "expense":

            bot.edit_message_text(
                f"✅ Трата записана\n\n"
                f"👤 <b>{user_name}</b>\n"
                f"📁 {category}\n"
                f"💸 <b>-{amount:g} {CURRENCY}</b>",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="HTML"
            )

        else:

            bot.edit_message_text(
                f"✅ Заработок записан\n\n"
                f"👤 <b>{user_name}</b>\n"
                f"📁 {category}\n"
                f"💰 <b>+{amount:g} {CURRENCY}</b>",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="HTML"
            )

    except Exception as e:

        print("Ошибка записи:", e)

        bot.answer_callback_query(
            call.id,
            "❌ Ошибка при записи."
        )
        
now = datetime.now()

current_month = now.month
current_year = now.year

@bot.message_handler(commands=['changecurrency'])
def changecurrency(message):
    bot.reply_to(message, "В какой валюте вы хотитие делать записи ?",reply_markup=currency()) 

@bot.callback_query_handler(
    func = lambda callback:
        callback.data.startswith("C:")       
)   
def curr(callback):
    currency_new = callback.data.split(":", 1)[1]
    cursor.execute(f"SELECT currency FROM users WHERE user_id = {callback.from_user.id}")
    user = cursor.fetchone()
    
    if user:
        cursor.execute(
        "UPDATE users SET currency = ? WHERE user_id = ?",
        (currency_new, callback.from_user.id)
        )
        db.commit()
        bot.edit_message_text(f"Ваша записываемая валюта была изменена на : {currency_new}", callback.message.chat.id, callback.message.message_id)
    
    else:
        pass
        bot.reply_to(
            
            callback.message,
            "❌ Ошибка.\n\n"
            
            "Для начала работы, вам нужно выполнить эти три пункта:\n\n"
            
            "1.Для создания таблицы перейдите по ссылке <a href='https://shets.new'>shets.new</a>\n\n"
            
            "2.Добавьте <code>finmonitoring@schoolproject-505115.iam.gserviceaccount.com</code> в качестве пользователя-редактора\n\n"
    
            "3.Пришлите мне ссылку на новую созданную таблицу(просто скопируйте и отправьте мне), остальное я сделаю сам\n\n"
                
            "Жду ссылку!",
                        
        
            parse_mode="HTML"
        )
        
def get_expenses_by_category(expenses):

    result = defaultdict(float)

    for row in expenses:

        try:
            date = datetime.strptime(
                row["Дата"],
                "%d.%m.%Y %H:%M"
            )

            if date.month != current_month or date.year != current_year:
                continue

            category = row["Категория"]

            # В таблице расходы отрицательные
            amount = abs(float(row["Сумма"]))

            result[category] += amount

        except (ValueError, TypeError, KeyError):
            continue

    return dict(result)


def get_expenses_by_user(expenses):

    result = defaultdict(float)

    for row in expenses:

        try:
            date = datetime.strptime(
                row["Дата"],
                "%d.%m.%Y %H:%M"
            )

            if date.month != current_month or date.year != current_year:
                continue

            user = row["Пользователь"]

            amount = abs(float(row["Сумма"]))

            result[user] += amount

        except (ValueError, TypeError, KeyError):
            continue

    return dict(result)

def get_income_by_category(incomes):

    result = defaultdict(float)

    for row in incomes:

        try:
            date = datetime.strptime(
                row["Дата"],
                "%d.%m.%Y %H:%M"
            )

            if date.month != current_month or date.year != current_year:
                continue

            category = row["Категория"]

            amount = float(row["Сумма"])

            result[category] += amount

        except (ValueError, TypeError, KeyError):
            continue

    return dict(result)

def get_income_by_user(incomes):

    result = defaultdict(float)

    for row in incomes:

        try:
            date = datetime.strptime(
                row["Дата"],
                "%d.%m.%Y %H:%M"
            )

            if date.month != current_month or date.year != current_year:
                continue

            user = row["Пользователь"]

            amount = float(row["Сумма"])

            result[user] += amount

        except (ValueError, TypeError, KeyError):
            continue

    return dict(result)

def format_stats(expenses, incomes, currency):

    month_names = {
        1: "январь",
        2: "февраль",
        3: "март",
        4: "апрель",
        5: "май",
        6: "июнь",
        7: "июль",
        8: "август",
        9: "сентябрь",
        10: "октябрь",
        11: "ноябрь",
        12: "декабрь"
    }

    month = month_names[datetime.now().month]


    expense_categories = get_expenses_by_category(expenses)
    expense_users = get_expenses_by_user(expenses)

    total_expenses = sum(expense_categories.values())



    income_categories = get_income_by_category(incomes)
    income_users = get_income_by_user(incomes)

    total_income = sum(income_categories.values())



    text = (
        f"📊 <b>Статистика за текущий месяц ({month}) в {currency}</b>\n\n"
    )


    text += "➖ <b>Расходы</b>\n\n"

    text += "<b>Категории</b>\n"

    if expense_categories:

        for category, amount in sorted(
            expense_categories.items(),
            key=lambda x: x[1],
            reverse=True
        ):

            percent = (
                amount / total_expenses * 100
                if total_expenses
                else 0
            )

            text += (
                f"▫️ {category} — "
                f"<b>{amount:,.2f}</b> "
                f"({percent:.0f}%)\n"
            )

    text += "\n<b>Пользователи</b>\n"

    if expense_users:

        for user, amount in sorted(
            expense_users.items(),
            key=lambda x: x[1],
            reverse=True
        ):

            percent = (
                amount / total_expenses * 100
                if total_expenses
                else 0
            )

            text += (
                f"👤 {user} — "
                f"<b>{amount:,.2f}</b> "
                f"({percent:.0f}%)\n"
            )

    text += (
        f"\n<b>Итого: {total_expenses:,.2f} {currency}</b>\n\n"
    )


    text += "➕ <b>Доходы</b>\n\n"

    text += "<b>Категории</b>\n"

    if income_categories:

        for category, amount in sorted(
            income_categories.items(),
            key=lambda x: x[1],
            reverse=True
        ):

            percent = (
                amount / total_income * 100
                if total_income
                else 0
            )

            text += (
                f"▫️ {category} — "
                f"<b>{amount:,.2f}</b> "
                f"({percent:.0f}%)\n"
            )

    text += "\n<b>Пользователи</b>\n"

    if income_users:

        for user, amount in sorted(
            income_users.items(),
            key=lambda x: x[1],
            reverse=True
        ):

            percent = (
                amount / total_income * 100
                if total_income
                else 0
            )

            text += (
                f"👤 {user} — "
                f"<b>{amount:,.2f}</b> "
                f"({percent:.0f}%)\n"
            )

    text += (
        f"\n<b>Итого: {total_income:,.2f} {currency}</b>\n\n"
    )

    # =================================================
    # ОБЩИЙ ИТОГ
    # =================================================

    balance = total_income - total_expenses

    text += (
        f"💰 <b>Итого: {balance:,.2f} {currency}</b>"
    )

    return text

@bot.message_handler(commands=["stats"])
def statistics(message):

    user_id = message.from_user.id

    cursor.execute(
        f"""
        SELECT spreadsheet_id, currency
        FROM users
        WHERE user_id = {user_id}
        """
    )

    user = cursor.fetchone()

    if not user:
        bot.reply_to(
            message,
            "❌ Сначала подключите Google Таблицу."
        )
        return

    spreadsheet_id = user[0]
    currency = user[1]

    credentials = Credentials.from_service_account_file(
        GOOGLE_JSON,
        scopes=[
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
    )

    gc = gspread.authorize(credentials)

    spreadsheet = gc.open_by_key(spreadsheet_id)

    expenses_sheet = spreadsheet.worksheet("Расходы")
    income_sheet = spreadsheet.worksheet("Доходы")

    expenses = expenses_sheet.get_all_records()
    incomes = income_sheet.get_all_records()
    

    text = format_stats(
        expenses,
        incomes,
        currency
    )

    bot.send_message(
        message.chat.id,
        text,
        parse_mode="HTML"
    )

    



bot.infinity_polling()