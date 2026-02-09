# from EmailClient.EmailClient import EmailClient, EmailMessage
from .supermail import EmailClient, EmailMessage


# Инициализация клиента электронной почты
gmail = EmailClient("daniilgeterlo0@gmail.com", "jfwyebvtuoyicirz")

# Функция для отправки сообщений
def send_email(to, subject, message, attachments=None):
    try:
        gmail.send(to, subject, message, attachments=attachments)
        print("Email sent successfully!")
    except Exception as e:
        print("Failed to send email:", e)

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

# Использование в проекте чата
# Отправить сообщение из чата
send_email("recipient@example.com", "Hello from Chat", "This is a test message", )

# Получить письма и обработать их в чате
get_unread_emails()
