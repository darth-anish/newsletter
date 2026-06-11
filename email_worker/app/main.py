

from datetime import datetime, timedelta
import os
import json

from jinja2 import Environment, FileSystemLoader, select_autoescape
import boto3

from app.config import SQS_QUEUE_URL, AWS_REGION, SENDER_EMAIL, UNSUBSCRIBE_URL, SQS_ENDPOINT_URL, SES_ENDPOINT_URL

sqs = boto3.client(
    'sqs',
    region_name=AWS_REGION,
    endpoint_url=SQS_ENDPOINT_URL,
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "test"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "test"),
)

ses = boto3.client(
    'ses',
    region_name=AWS_REGION,
    endpoint_url=SES_ENDPOINT_URL,
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "test"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "test"),
)

emails = [
    SENDER_EMAIL,
    "anishm.sde@gmail.com",
]

for addr in emails:
    ses.verify_email_identity(EmailAddress=addr)



# Set up Jinja2 environment
TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")
env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape(['html', 'xml'])
)

def render_newsletter(content: str, unsubscribe_url: str) -> str:
    template = env.get_template("newsletter.html")
    html_body = template.render(
        content=content,
        unsubscribe_url=unsubscribe_url
    )
    return html_body

def prepare_email_content(email, content, unsubscribe_token):

    unsubscribe_url = UNSUBSCRIBE_URL + f"token={unsubscribe_token}"

    html_body = render_newsletter(
        content=content,
        unsubscribe_url=unsubscribe_url
    )

    return html_body

def send_email(message):
    send_to = message.get("email")
    content = message.get("content")
    unsubscribe_token = message.get("unsubscribe_token")
    print('send_email invoked --- ')

    if send_to and content and unsubscribe_token:
        html_body = prepare_email_content(send_to, content, unsubscribe_token)
        try:
            response = ses.send_email(
                Source=SENDER_EMAIL,
                Destination={
                    "ToAddresses": [send_to] if isinstance(send_to, str) else send_to
                },
                Message={
                    "Subject": {
                        "Data": "Your Weekly English Read",
                        "Charset": "UTF-8"
                    },
                    "Body": {
                        "Html": {
                            "Data": html_body,
                            "Charset": "UTF-8"
                        }
                    }
                }
            )
            message_id = response.get("MessageId")
            if message_id:
                print(f"Email sent successfully to {send_to}. MessageId: {message_id}")
                return True
            else:
                print(f"Email sending failed for {send_to}. No MessageId returned.")
                return False
        except Exception as e:
            print(f"Error sending email to {send_to}: {e}")
            return False

def run():
    while True:
        response = sqs.receive_message(
            QueueUrl=SQS_QUEUE_URL,
            MaxNumberOfMessages=10,
            WaitTimeSeconds=20,
        )

        messages = response.get("Messages", [])
        if not messages:
            break

        for msg in messages:
            try:
                # Parse the JSON body from the SQS message
                body = msg.get("Body")
                if body:
                    message_data = json.loads(body)
                else:
                    message_data = {}

                send_email(message_data)
                # print(f"message data = {message_data}")
                sqs.delete_message(
                    QueueUrl=SQS_QUEUE_URL,
                    ReceiptHandle=msg["ReceiptHandle"],
                )
            except Exception as e:
                print(f"Error processing message: {e}")


if __name__ == "__main__":
    run()
