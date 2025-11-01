from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_mail import Message
from extensions import mail, db
from forms.site_forms import ContactForm
from models.newsletter import NewsletterSubscriber


site_bp = Blueprint('site', __name__)


@site_bp.route('/about')
def about():
    return render_template('about.html')


@site_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        msg = Message(
            subject=f"Contact Form: {form.name.data}",
            recipients=[mail.app.config.get('MAIL_DEFAULT_SENDER')[1]],
            body=f"From: {form.name.data} <{form.email.data}>\n\n{form.message.data}"
        )
        mail.send(msg)
        flash('Your message has been sent. Thank you!', 'success')
        return redirect(url_for('site.contact'))
    return render_template('contact.html', form=form)


@site_bp.route('/subscribe', methods=['POST'])
def subscribe():
    email = request.form.get('email', '').strip().lower()
    if not email:
        flash('Please provide a valid email.', 'danger')
        return redirect(request.referrer or url_for('index'))
    if NewsletterSubscriber.query.filter_by(email=email).first():
        flash('You are already subscribed.', 'info')
        return redirect(request.referrer or url_for('index'))
    db.session.add(NewsletterSubscriber(email=email))
    db.session.commit()
    flash('Subscribed successfully!', 'success')
    return redirect(request.referrer or url_for('index'))


