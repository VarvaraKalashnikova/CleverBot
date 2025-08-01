import telebot
from telebot import types

import telebot
from telebot import types

bot = telebot.TeleBot('7978502083:AAE3TVKyaBZD6YcT3LUgTdG1VSGPhaAdZ9A')  # Замените 'YOUR_BOT_TOKEN' на ваш токен

# Замените на chat_id другого чата
TARGET_CHAT_ID = '-4939636472'

# Словарь для хранения состояния и информации о пользователе
user_state = {}


@bot.message_handler(commands=['start'])
def main(message):
    welcome_message = (
        f"Привет, {message.from_user.first_name} 🍀 Рад тебя видеть!\n"
        "Я помогу тебе забронировать столик в Clever Pub. Пожалуйста, следуй инструкциям.\n"
    )
    bot.send_message(message.chat.id, welcome_message)

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(text='На летнике', callback_data='летник'))
    markup.add(types.InlineKeyboardButton(text='В баре', callback_data='в баре'))
    bot.send_message(message.chat.id, 'Где ты предпочитаешь сесть?\n\n\n' '🔸Летник это простораня веранда защищённая тентами от ветра и дождя, она сохраняет уют в любую погоду. '
                                      'Когда вечер становится прохладным, мы включаем мощные тепловые пушки, так что холодно точно не будет. '
                                      'Именно здесь проходят наши музыкальные вечера — большой танцпол позволяет танцевать под любимые песни до самого рассвета.\n\n\n''🔸Внутри бара атмосфера более спокойная.'
                                      ' Здесь ты можешь посмотреть лёгкий фильм, задушевно побеседовать с барменом или ознакомиться с нашей коллекцией премиального виски, '
                                      'иногда мы собираемся здесь чтобы вместе поболеть за любимые футбольные или хоккейные команды.', reply_markup=markup)


@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    user_id = call.from_user.id
    if call.data in ['летник', 'в баре']:
        user_state[user_id] = {'choice': call.data, 'name': None, 'phone': None, 'count': None,
                               'comment': None}  # Инициализируем состояние пользователя
        bot.send_message(call.message.chat.id, 'Пожалуйста, напиши своё имя.')
        bot.answer_callback_query(call.id)


@bot.message_handler(func=lambda message: message.from_user.id in user_state)
def collect_info(message):
    user_id = message.from_user.id
    if user_id in user_state:
        state = user_state[user_id]

        # Первое сообщение - имя
        if state['name'] is None:
            state['name'] = message.text
            bot.send_message(message.chat.id, 'Спасибо! Теперь напиши, пожалуйста, свой номер телефона.')
        # Второе сообщение - номер телефона
        elif state['phone'] is None:
            state['phone'] = message.text
            bot.send_message(message.chat.id, 'Отлично! Сколько человек будет?')
        # Третье сообщение - количество человек
        elif state['count'] is None:
            state['count'] = message.text
            bot.send_message(message.chat.id,
                             'Хорошо! Можешь оставить комментарий, если есть дополнительные пожелания. Если нет — поставь прочерк.')
        # Четвёртое сообщение - комментарий
        else:
            state['comment'] = message.text
            # Отправляем информацию в целевой чат, включая нажатую кнопку
            bot.send_message(
                TARGET_CHAT_ID,
                f"Место: {state['choice']}, Имя: {state['name']}, Номер телефона: {state['phone']}, Сколько человек: {state['count']}, Комментарий: {state['comment']}"
            )
            bot.send_message(message.chat.id,
                             'Спасибо, информация успешно отправлена! Уже ждём тебя!')
            del user_state[user_id]  # Удаляем состояние пользователя после завершения


# Чтобы отправить приветственное сообщение при первом взаимодействии
@bot.message_handler(func=lambda message: True)
def welcome_message(message):
    if message.from_user.id not in user_state:
        main(message)


bot.polling(none_stop=True)
