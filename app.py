from flask import Flask, render_template, redirect, url_for, request, flash, session, abort, Response
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import os

import store
from store import users, posts, comments, likes, bookmarks, categories, tags, subscribers, now, _next_id, obj

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'blogiverse-dev-secret-2025')

# ── Auth helpers ──────────────────────────────────────────────────────────────

def current_user():
    uid = session.get('user_id')
    return users.get(uid)

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user():
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        u = current_user()
        if not u or u.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated

# ── Template context ──────────────────────────────────────────────────────────

@app.context_processor
def inject_globals():
    return {
        'current_user': current_user(),
        'categories': list(categories.values()),
        'get_author': get_author,
        'get_replies': get_replies,
    }

# ── Security headers ──────────────────────────────────────────────────────────

@app.after_request
def security_headers(response):
    response.headers.setdefault('X-Frame-Options', 'SAMEORIGIN')
    response.headers.setdefault('X-Content-Type-Options', 'nosniff')
    response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
    return response

# ── Error handlers ────────────────────────────────────────────────────────────

@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', error='403 Forbidden', message='You do not have permission to access this page.'), 403

@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', error='404 Not Found', message='The page you are looking for does not exist.'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('error.html', error='500 Server Error', message='Something went wrong on our end.'), 500

# ── Helpers ───────────────────────────────────────────────────────────────────

def get_post_or_404(post_id):
    p = posts.get(post_id)
    if not p:
        abort(404)
    return p

def get_post_comments(post_id):
    return [c for c in comments.values() if c.post_id == post_id and c.parent_id is None]

def get_replies(comment_id):
    return [c for c in comments.values() if c.parent_id == comment_id]

def post_likes_count(post_id):
    return sum(1 for l in likes.values() if l.post_id == post_id)

def user_liked_post(user_id, post_id):
    return any(l for l in likes.values() if l.user_id == user_id and l.post_id == post_id)

def user_bookmarked_post(user_id, post_id):
    return any(b for b in bookmarks.values() if b.user_id == user_id and b.post_id == post_id)

def get_author(user_id):
    return users.get(user_id, obj(
        id=0, username='Unknown', avatar_url='', bio='', role='publisher',
        twitter_url='', github_url='', linkedin_url='', website_url=''
    ))

def published_posts():
    return [p for p in posts.values() if p.status == 'published']

# ── Index ─────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    pub = published_posts()
    latest   = sorted(pub, key=lambda p: p.created_at, reverse=True)[:6]
    featured = [p for p in pub if p.featured][:4]
    trending = sorted(pub, key=lambda p: p.views, reverse=True)[:5]
    return render_template('index.html',
        latest_posts=latest, featured_posts=featured,
        trending_posts=trending, categories=list(categories.values())[:10])

# ── Auth ──────────────────────────────────────────────────────────────────────

@app.route('/auth/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        if not username or not email or not password:
            flash('All fields are required.', 'danger')
        elif len(username) < 3:
            flash('Username must be at least 3 characters.', 'danger')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
        elif password != confirm:
            flash('Passwords do not match.', 'danger')
        elif any(u.email == email for u in users.values()):
            flash('Email already registered.', 'danger')
        elif any(u.username == username for u in users.values()):
            flash('Username already taken.', 'danger')
        else:
            uid = _next_id('user')
            users[uid] = obj(
                id=uid, username=username, email=email,
                password_hash=generate_password_hash(password),
                role='publisher', is_active=True,
                bio='', avatar_url='', website_url='',
                twitter_url='', linkedin_url='', github_url='',
                created_at=now(),
            )
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/auth/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = next((u for u in users.values() if u.email == email), None)
        if user and check_password_hash(user.password_hash, password) and user.is_active:
            session['user_id'] = user.id
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html')

@app.route('/auth/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

@app.route('/auth/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        flash('If that email exists, a reset link has been sent.', 'info')
        return redirect(url_for('login'))
    return render_template('forgot_password.html')

# ── Dashboard ─────────────────────────────────────────────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    u = current_user()
    user_posts = sorted(
        [p for p in posts.values() if p.author_id == u.id],
        key=lambda p: p.created_at, reverse=True
    )
    return render_template('dashboard.html', posts=user_posts)

# ── Admin ─────────────────────────────────────────────────────────────────────

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    all_users = list(users.values())
    all_posts = list(posts.values())
    top_authors = sorted(
        [{'username': u.username,
          'views': sum(p.views for p in posts.values() if p.author_id == u.id)}
         for u in all_users],
        key=lambda x: x['views'], reverse=True
    )[:5]
    return render_template('admin_dashboard.html',
        users=all_users, posts=all_posts,
        posts_by_day_labels=[], posts_by_day_counts=[],
        top_authors=top_authors)

# ── Posts ─────────────────────────────────────────────────────────────────────

@app.route('/posts/create', methods=['GET', 'POST'])
@login_required
def create_post():
    u = current_user()
    if request.method == 'POST':
        title   = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        if not title or not content:
            flash('Title and content are required.', 'danger')
        else:
            pid    = _next_id('post')
            cat_id = int(request.form.get('category_id', 0)) or None
            words  = len(content.split())
            posts[pid] = obj(
                id=pid, title=title,
                summary=request.form.get('summary', '').strip(),
                content=content,
                tags=request.form.get('tags', '').strip(),
                category_id=cat_id,
                cover_image=request.form.get('cover_image', '').strip() or None,
                featured=False,
                status=request.form.get('status', 'draft'),
                author_id=u.id,
                views=0,
                reading_time_minutes=max(1, words // 200),
                created_at=now(), updated_at=now(),
            )
            flash('Post created!', 'success')
            return redirect(url_for('view_post', post_id=pid))
    return render_template('create_post.html', categories=list(categories.values()))

@app.route('/posts/<int:post_id>')
def view_post(post_id):
    post = get_post_or_404(post_id)
    post.views += 1
    u = current_user()
    post_comments  = get_post_comments(post_id)
    lcount         = post_likes_count(post_id)
    user_liked     = user_liked_post(u.id, post_id) if u else False
    user_bookmarked = user_bookmarked_post(u.id, post_id) if u else False
    related = [p for p in published_posts()
               if p.id != post_id and p.category_id == post.category_id][:3]
    return render_template('post_detail.html',
        post=post, comments=post_comments, likes_count=lcount,
        user_liked=user_liked, user_bookmarked=user_bookmarked,
        related_posts=related, get_author=get_author,
        get_replies=get_replies, categories=list(categories.values()))

@app.route('/posts/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    post = get_post_or_404(post_id)
    u    = current_user()
    if post.author_id != u.id and u.role != 'admin':
        abort(403)
    if request.method == 'POST':
        post.title      = request.form.get('title', '').strip()
        post.content    = request.form.get('content', '').strip()
        post.summary    = request.form.get('summary', '').strip()
        post.tags       = request.form.get('tags', '').strip()
        post.status     = request.form.get('status', 'draft')
        post.cover_image = request.form.get('cover_image', '').strip() or None
        post.category_id = int(request.form.get('category_id', 0)) or None
        post.reading_time_minutes = max(1, len(post.content.split()) // 200)
        post.updated_at = now()
        flash('Post updated!', 'success')
        return redirect(url_for('view_post', post_id=post_id))
    return render_template('edit_post.html', post=post, categories=list(categories.values()))

@app.route('/posts/<int:post_id>/delete', methods=['POST'])
@login_required
def delete_post(post_id):
    post = get_post_or_404(post_id)
    u    = current_user()
    if post.author_id != u.id and u.role != 'admin':
        abort(403)
    posts.pop(post_id, None)
    flash('Post deleted.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/posts/all')
def all_posts():
    q       = request.args.get('q', '').strip().lower()
    tag     = request.args.get('tag', '').strip()
    sort    = request.args.get('sort', 'latest')
    page    = int(request.args.get('page', 1))
    per_page = 9

    result = published_posts()
    if q:
        result = [p for p in result if q in p.title.lower() or q in p.content.lower()]
    if tag:
        result = [p for p in result if tag.lower() in (p.tags or '').lower()]
    result.sort(key=lambda p: p.views if sort == 'popular' else p.created_at, reverse=True)

    total       = len(result)
    total_pages = max(1, (total + per_page - 1) // per_page)
    page        = max(1, min(page, total_pages))
    paginated   = result[(page - 1) * per_page: page * per_page]
    all_tags    = sorted({t.strip() for p in posts.values() for t in (p.tags or '').split(',') if t.strip()})

    class Pagination:
        def __init__(self):
            self.page     = page
            self.pages    = total_pages
            self.has_prev = page > 1
            self.has_next = page < total_pages
            self.prev_num = page - 1
            self.next_num = page + 1

    return render_template('posts/all_posts.html',
        posts=paginated, tags=all_tags, pagination=Pagination(),
        sort=sort, get_author=get_author, categories=list(categories.values()))

# ── Engagement ────────────────────────────────────────────────────────────────

@app.route('/engagement/comment', methods=['POST'])
@login_required
def add_comment():
    u       = current_user()
    post_id = int(request.form.get('post_id', 0))
    content = request.form.get('content', '').strip()
    raw_pid = request.form.get('parent_id')
    parent_id = int(raw_pid) if raw_pid else None
    if not content:
        flash('Comment cannot be empty.', 'danger')
    else:
        cid = _next_id('comment')
        comments[cid] = obj(
            id=cid, post_id=post_id, author_id=u.id,
            content=content, parent_id=parent_id, created_at=now(),
        )
        flash('Comment added.', 'success')
    return redirect(request.referrer or url_for('view_post', post_id=post_id))

@app.route('/engagement/like/post/<int:post_id>', methods=['POST'])
@login_required
def like_post(post_id):
    u = current_user()
    existing = next((k for k, l in likes.items() if l.user_id == u.id and l.post_id == post_id), None)
    if existing:
        likes.pop(existing)
    else:
        lid = _next_id('like')
        likes[lid] = obj(id=lid, user_id=u.id, post_id=post_id, created_at=now())
    return redirect(request.referrer or url_for('view_post', post_id=post_id))

@app.route('/engagement/bookmark/<int:post_id>', methods=['POST'])
@login_required
def toggle_bookmark(post_id):
    u = current_user()
    existing = next((k for k, b in bookmarks.items() if b.user_id == u.id and b.post_id == post_id), None)
    if existing:
        bookmarks.pop(existing)
    else:
        bid = _next_id('bookmark')
        bookmarks[bid] = obj(id=bid, user_id=u.id, post_id=post_id, created_at=now())
    return redirect(request.referrer or url_for('view_post', post_id=post_id))

@app.route('/engagement/bookmarks')
@login_required
def list_bookmarks():
    u         = current_user()
    saved_ids = [b.post_id for b in bookmarks.values() if b.user_id == u.id]
    saved     = [posts[pid] for pid in saved_ids if pid in posts]
    return render_template('bookmarks.html', posts=saved, get_author=get_author)

# ── Taxonomy ──────────────────────────────────────────────────────────────────

@app.route('/categories')
def list_categories():
    return render_template('categories.html', categories=list(categories.values()))

@app.route('/tags')
def list_tags():
    return render_template('tags.html', tags=list(tags.values()))

@app.route('/category/<slug>')
def category_page(slug):
    cat = next((c for c in categories.values() if c.slug == slug), None)
    if not cat:
        abort(404)
    cat_posts = sorted(
        [p for p in published_posts() if p.category_id == cat.id],
        key=lambda p: p.created_at, reverse=True
    )
    return render_template('category.html', category=cat, posts=cat_posts, get_author=get_author)

@app.route('/tag/<slug>')
def tag_page(slug):
    tag = next((t for t in tags.values() if t.slug == slug), None)
    if not tag:
        abort(404)
    tag_posts = sorted(
        [p for p in published_posts() if tag.name.lower() in (p.tags or '').lower()],
        key=lambda p: p.created_at, reverse=True
    )
    return render_template('tag.html', tag=tag, posts=tag_posts, get_author=get_author)

# ── Author ────────────────────────────────────────────────────────────────────

@app.route('/author/<username>')
def author_profile(username):
    author = next((u for u in users.values() if u.username == username), None)
    if not author:
        abort(404)
    author_posts = sorted(
        [p for p in published_posts() if p.author_id == author.id],
        key=lambda p: p.created_at, reverse=True
    )
    return render_template('author/profile.html', author=author, posts=author_posts, get_author=get_author)

@app.route('/author/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    u = current_user()
    if request.method == 'POST':
        u.bio          = request.form.get('bio', '').strip()
        u.avatar_url   = request.form.get('avatar_url', '').strip()
        u.website_url  = request.form.get('website_url', '').strip()
        u.twitter_url  = request.form.get('twitter_url', '').strip()
        u.linkedin_url = request.form.get('linkedin_url', '').strip()
        u.github_url   = request.form.get('github_url', '').strip()
        flash('Profile updated!', 'success')
        return redirect(url_for('author_profile', username=u.username))
    return render_template('author/edit_profile.html', author=u)

# ── Site pages ────────────────────────────────────────────────────────────────

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        flash('Your message has been sent. Thank you!', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html')

@app.route('/subscribe', methods=['POST'])
def subscribe():
    email = request.form.get('email', '').strip().lower()
    if email and email not in subscribers:
        subscribers.append(email)
        flash('Subscribed successfully!', 'success')
    elif email in subscribers:
        flash('You are already subscribed.', 'info')
    else:
        flash('Please provide a valid email.', 'danger')
    return redirect(request.referrer or url_for('index'))

@app.route('/robots.txt')
def robots_txt():
    return Response('User-agent: *\nDisallow:\nSitemap: /sitemap.xml\n', mimetype='text/plain')

@app.route('/sitemap.xml')
def sitemap_xml():
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in published_posts():
        lines.append(
            f'<url><loc>{request.host_url}posts/{p.id}</loc>'
            f'<lastmod>{p.updated_at.date().isoformat()}</lastmod></url>'
        )
    lines.append('</urlset>')
    return Response('\n'.join(lines), mimetype='application/xml')

@app.route('/rss.xml')
def rss_xml():
    pub = sorted(published_posts(), key=lambda p: p.created_at, reverse=True)[:20]
    items = ''.join(
        f'<item><title>{p.title}</title>'
        f'<link>{request.host_url}posts/{p.id}</link>'
        f'<description><![CDATA[{p.summary or ""}]]></description>'
        f'<pubDate>{p.created_at.strftime("%a, %d %b %Y %H:%M:%S +0000")}</pubDate></item>'
        for p in pub
    )
    rss = (f'<?xml version="1.0"?><rss version="2.0"><channel>'
           f'<title>BlogiVerse</title><link>{request.host_url}</link>'
           f'{items}</channel></rss>')
    return Response(rss, mimetype='application/rss+xml')

# ── Run ───────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, port=5000)
