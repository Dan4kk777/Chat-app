from flask import Flask, render_template, url_for, request, redirect
from flask_socketio import SocketIO, emit, join_room, leave_room
import datetime
# from EmailClient.EmailClient import EmailClient, EmailMessage
from supermail import EmailClient, EmailMessage
import threading


app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret'
socketio = SocketIO(app)


def now_datetime():
    return datetime.datetime.now().strftime('%Y-%m-%d, %H:%M:%S')


rooms = {
    'main': [
        { 'username': 'User', 'message': 'Hi, there! from MAIN room', 'room': 'main', 'date': now_datetime() },
    ],
    'room1': [
        { 'username': 'User', 'message': 'Hi, there! from ROOM1 room', 'room': 'room1', 'date': now_datetime() },
    ],
}

# Инициализация клиента электронной почты
gmail = EmailClient("daniilgeterlo0@gmail.com", "jfwyebvtuoyicirz")


def determine_room(email_subject):
    if not email_subject:
        return 'main'
    for room in rooms.keys():
        if room in email_subject.lower():
            return room
    return 'main'




def set_as_read(self, message_id):
    """
    Пометить письмо как прочитанное.
    """
    self.mail.store(message_id, '+FLAGS', '\\Seen')



# Пример получения новых сообщений
def get_unread_emails():
    try:
        messages = gmail.read(filter=['UNSEEN'])  # Только непрочитанные
        for msg in messages:
            print(f"From: {msg.sender()}")
            print(f"Subject: {msg.subject()}")
            print(f"Message: {msg.message()}")
    except Exception as e:
        print("Failed to fetch emails:", e)

# --- Обработка входящих писем ---
def process_incoming_emails():
    try:
        messages = gmail.read(filter=['UNSEEN'])
       
        for msg in messages:
            print(f"ID: {msg.id}, Subject: {msg.subject}, Room: {msg.room}")

        for msg in messages:
            sender = msg.sender()[0][0]
            subject = msg.subject  # Используем свойство subject
            body = msg.message()
            msg.room = determine_room(subject)  # Устанавливаем room
            room = msg.room

            chat_message = {
                'id': msg.id,  # Используем свойство id
                'username': f"Email ({sender})",
                'message': body,
                'room': room,
                'date': now_datetime(),
            }

            if room not in rooms:
                rooms[room] = []
            rooms[room].append(chat_message)
            socketio.emit('message', chat_message, room=room)

            msg.set_as_read()
    except Exception as e:
        print(f"Error processing emails: {e}")
    finally:
        threading.Timer(60, process_incoming_emails).start()











@app.route('/')
def home():
    page_title = 'Home'
    return render_template('pages/home.html', page_title=page_title, rooms=rooms)


@app.route('/create-room', methods=['GET', 'POST'])
def create_new_room():
    page_title = 'Create new chat room'

    if request.method == 'POST':
        room_name = request.form.get('room_name')
        rooms[room_name] = []
        return redirect(url_for('home'))

    return render_template('pages/create-room.html', page_title=page_title)


# @socketio.on('connect')
# def handle_connect():
#     print('Connected!')


@socketio.on('join')
def handle_join(data):
    print('handle_join', data)
    room = data['room']
    join_room(room)

    msg = {'message': f'{now_datetime()}: {data["username"]} has entered the room {room}'}
    emit('status', {**msg}, room=room)

    # emit('previous_messages', rooms[room], broadcast=True) # if add broadcast=True, all messages will appear in all rooms
    emit('previous_messages', rooms[room])


@socketio.on('leave')
def handle_leave(data):
    print('handle_leave', data)
    room = data['room']
    leave_room(room)
    emit('status', {'message': f'{now_datetime()}: {data["username"]} has left room {room}'}, room=room)


@socketio.on('message', namespace='/')
def handle_message(data):
    print('handle_message', data)
    room = data['room']
    data['date'] = now_datetime()
    emit('message', {**data}, room=room)

    # if room not exist, create it
    if room not in rooms:
        rooms[room] = []

    # add messages to rooms
    rooms[room].append(data)






@socketio.on('forward_email')
def forward_email(data):
    try:
        recipient = data['email']
        subject = f"Message from chat room: {data['room']}, from username: {data['username']}"
        message = f"{data['username']} wrote:\n\n{data['message']}"
        send_email(recipient, subject, message)
        #gmail.read()
        emit('status', {'message': 'Message successfully sent to email.'}, room=data['room'])
    except Exception as e:
        emit('status', {'message': f"Error sending email: {str(e)}"}, room=data['room'])


# Функция для отправки сообщений
def send_email(to, subject, message, attachments=None):
    try:
        gmail.send(to, subject, message, attachments=attachments)
        print("Email sent successfully!")
    except Exception as e:
        print("Failed to send email:", e)









# Использование в проекте чата
# Отправить сообщение из чата
#send_email("recipient@example.com", "Hello from Chat", "This is a test message", )

# Получить письма и обработать их в чате
#get_unread_emails()



if __name__ == '__main__':
    # Запуск фоновой обработки почты
    threading.Thread(target=process_incoming_emails, daemon=True).start()

    socketio.run(app, debug=True)