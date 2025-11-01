from flask import abort
from flask_login import current_user
from functools import wraps
from flask_mail import Message
from flask import url_for
from extensions import mail
from models.newsletter import NewsletterSubscriber

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def send_new_post_notifications(post):
    subscribers = NewsletterSubscriber.query.all()
    if not subscribers:
        return
    try:
        # Use BCC to avoid exposing emails
        bcc_emails = [s.email for s in subscribers]
        link = url_for('posts.view_post', post_id=post.id, _external=True)
        msg = Message(
            subject=f"New post: {post.title}",
            recipients=[],
            bcc=bcc_emails,
            body=f"A new post has been published on BlogiVerse:\n\n{post.title}\n{link}\n\nSummary:\n{(post.summary or '')[:300]}"
        )
        mail.send(msg)
    except Exception:
        # Fail silently; in production, log this properly
        pass