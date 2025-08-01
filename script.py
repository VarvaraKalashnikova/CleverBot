import telebot
from telebot import types

bot = telebot.TeleBot('7978502083:AAE3TVKyaBZD6YcT3LUgTdG1VSGPhaAdZ9A')

# Замените на chat_id другого чата
TARGET_CHAT_ID = '-4939636472'

# Словарь для хранения состояния и информации о пользователе
user_state = {}

@bot.message_handler(commands=['start'])
def main(message):
    bot.send_message(message.chat.id, f'Привет, {message.from_user.first_name}!')
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(text='летник', callback_data='летник'))
    markup.add(types.InlineKeyboardButton(text='в баре', callback_data='в баре'))
    bot.send_message(message.chat.id, 'Где сядешь?', reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    user_id = call.from_user.id
    if call.data in ['летник', 'в баре']:
        user_state[user_id] = {'choice': call.data, 'name': None, 'phone': None, 'count': None}  # Инициализируем состояние пользователя
        bot.send_message(call.message.chat.id, 'Имя')
        bot.answer_callback_query(call.id)

@bot.message_handler(func=lambda message: message.from_user.id in user_state)
def collect_info(message):
    user_id = message.from_user.id
    if user_id in user_state:
        state = user_state[user_id]

        # Первое сообщение - имя
        if state['name'] is None:
            state['name'] = message.text
            bot.send_message(message.chat.id, 'Номер ')
        # Второе сообщение - номер телефона
        elif state['phone'] is None:
            state['phone'] = message.text
            bot.send_message(message.chat.id, 'Сколько человек?')
        # Третье сообщение - количество человек
        else:
            state['count'] = message.text
            # Отправляем информацию в целевой чат, включая нажатую кнопку
            bot.send_message(
                TARGET_CHAT_ID,
                f"Место: {state['choice']}, Имя: {state['name']}, Номер телефона: {state['phone']}, Сколько человек: {state['count']}"
            )
            bot.send_message(message.chat.id, 'Спасибо! Ваша информация отправлена.')
            del user_state[user_id]  # Удаляем состояние пользователя после завершения

bot.polling(none_stop=True)
