from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
from flask_mail import Message
from extensions import mail, db
from forms.site_forms import ContactForm
from models.newsletter import NewsletterSubscriber
from models.post import Post
from datetime import datetime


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


# Professional: robots.txt
@site_bp.route('/robots.txt')
def robots_txt():
    lines = [
        'User-agent: *',
        'Disallow:',
        f'Sitemap: {url_for("site.sitemap_xml", _external=True)}'
    ]
    return Response("\n".join(lines), mimetype='text/plain')


# Professional: sitemap.xml
@site_bp.route('/sitemap.xml')
def sitemap_xml():
    pages = []
    # Static pages
    static_urls = [
        ('index', None),
        ('site.about', None),
        ('site.contact', None),
        ('posts.all_posts', None),
        ('taxonomy.list_categories', None),
        ('taxonomy.list_tags', None),
    ]
    now = datetime.utcnow().date().isoformat()
    for endpoint, _ in static_urls:
        pages.append({
            'loc': url_for(endpoint, _external=True),
            'lastmod': now,
            'changefreq': 'weekly',
            'priority': '0.6'
        })

    # Dynamic: published posts
    for post in Post.query.filter_by(status='published').order_by(Post.updated_at.desc()).all():
        pages.append({
            'loc': url_for('posts.view_post', post_id=post.id, _external=True),
            'lastmod': (post.updated_at or post.created_at).date().isoformat(),
            'changefreq': 'monthly',
            'priority': '0.8'
        })

    xml_parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    ]
    for p in pages:
        xml_parts.append('<url>')
        xml_parts.append(f'  <loc>{p["loc"]}</loc>')
        xml_parts.append(f'  <lastmod>{p["lastmod"]}</lastmod>')
        xml_parts.append(f'  <changefreq>{p["changefreq"]}</changefreq>')
        xml_parts.append(f'  <priority>{p["priority"]}</priority>')
        xml_parts.append('</url>')
    xml_parts.append('</urlset>')
    return Response("\n".join(xml_parts), mimetype='application/xml')


# Professional: RSS feed
@site_bp.route('/rss.xml')
def rss_xml():
    site_title = 'BlogiVerse'
    site_url = url_for('index', _external=True)
    posts = Post.query.filter_by(status='published').order_by(Post.created_at.desc()).limit(20).all()
    items = []
    for post in posts:
        link = url_for('posts.view_post', post_id=post.id, _external=True)
        description = (post.summary or post.content[:200])
        pub_date = post.created_at.strftime('%a, %d %b %Y %H:%M:%S +0000')
        items.append(f'''<item>
  <title>{post.title}</title>
  <link>{link}</link>
  <guid>{link}</guid>
  <pubDate>{pub_date}</pubDate>
  <description><![CDATA[{description}]]></description>
</item>''')
    items_xml = "\n".join(items)
    rss = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        '<channel>\n'
        f'  <title>{site_title}</title>\n'
        f'  <link>{site_url}</link>\n'
        f'  <description>Latest posts from {site_title}</description>\n'
        f'  {items_xml}\n'
        '</channel>\n'
        '</rss>'
    )
    return Response(rss, mimetype='application/rss+xml')

