"""
In-memory data store — replaces the database entirely.
All data lives in Python dicts/lists. Resets on server restart.
"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from types import SimpleNamespace

# ── counters ──────────────────────────────────────────────────────────────────
_counters = {'user': 1, 'post': 1, 'comment': 1, 'like': 1, 'bookmark': 1,
             'category': 1, 'tag': 1}

def _next_id(kind):
    _id = _counters[kind]
    _counters[kind] += 1
    return _id

# ── storage (dicts of SimpleNamespace objects) ────────────────────────────────
users      = {}
posts      = {}
comments   = {}
likes      = {}
bookmarks  = {}
categories = {}
tags       = {}
subscribers = []

# ── helpers ───────────────────────────────────────────────────────────────────

def slugify(text):
    import re
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def now():
    return datetime.utcnow()

def obj(**kwargs):
    """Create a SimpleNamespace so templates can use dot notation."""
    return SimpleNamespace(**kwargs)

# ── seed data ─────────────────────────────────────────────────────────────────

def seed():
    # Categories
    for name, desc in [
        ('Technology', 'Posts about tech, code, and software'),
        ('Design', 'UI/UX, graphics, and creative work'),
        ('Business', 'Entrepreneurship, startups, and strategy'),
        ('Science', 'Research, discoveries, and innovation'),
        ('Lifestyle', 'Health, travel, and personal growth'),
    ]:
        cid = _next_id('category')
        categories[cid] = obj(id=cid, name=name, slug=slugify(name), description=desc)

    # Tags
    for name in ['Python', 'Flask', 'JavaScript', 'React', 'DevOps', 'AI', 'Design', 'Career']:
        tid = _next_id('tag')
        tags[tid] = obj(id=tid, name=name, slug=slugify(name))

    # Admin user
    uid = _next_id('user')
    users[uid] = obj(
        id=uid, username='admin', email='admin@blog.com',
        password_hash=generate_password_hash('admin123'),
        role='admin', is_active=True,
        bio='Platform administrator and lead writer.',
        avatar_url='', website_url='', twitter_url='',
        linkedin_url='', github_url='',
        created_at=now(),
    )

    # Sample author
    uid2 = _next_id('user')
    users[uid2] = obj(
        id=uid2, username='jane_doe', email='jane@example.com',
        password_hash=generate_password_hash('password123'),
        role='publisher', is_active=True,
        bio='Full-stack developer and technical writer.',
        avatar_url='https://i.pravatar.cc/150?img=47',
        website_url='https://janedoe.dev', twitter_url='',
        linkedin_url='', github_url='https://github.com/janedoe',
        created_at=now(),
    )

    # Sample posts
    sample_posts = [
        {
            'title': 'Getting Started with Flask in 2025',
            'summary': 'A complete beginner guide to building web apps with Flask, covering routing, templates, and deployment.',
            'content': '<h2>Introduction</h2><p>Flask is a lightweight and powerful web framework for Python. In this guide, we cover everything you need to get started building real web applications.</p><h2>Installation</h2><pre><code>pip install flask</code></pre><p>Once installed, create your first app in just a few lines of code.</p><h2>Your First Route</h2><pre><code>from flask import Flask\napp = Flask(__name__)\n\n@app.route("/")\ndef index():\n    return "Hello, World!"</code></pre><p>Flask makes it incredibly easy to get a web server running. From here you can add templates, databases, authentication, and more.</p>',
            'tags': 'Python, Flask',
            'category_id': 1,
            'cover_image': 'https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=800&q=80',
            'featured': True, 'author_id': 1,
        },
        {
            'title': 'The Future of AI in Web Development',
            'summary': 'How artificial intelligence is reshaping the way we build, test, and deploy web applications.',
            'content': '<h2>AI is Changing Everything</h2><p>From code completion to automated testing, AI tools are becoming an essential part of the modern developer workflow.</p><h2>Key Tools to Watch</h2><p>GitHub Copilot, ChatGPT, and Claude are already being used by millions of developers to write better code faster.</p><p>The question is no longer <em>if</em> AI will change development — it\'s <em>how fast</em>.</p>',
            'tags': 'AI, Technology',
            'category_id': 1,
            'cover_image': 'https://images.unsplash.com/photo-1677442135703-1787eea5ce01?w=800&q=80',
            'featured': True, 'author_id': 2,
        },
        {
            'title': 'Design Systems That Scale',
            'summary': 'Building a consistent, reusable design system for large teams and complex products.',
            'content': '<h2>What is a Design System?</h2><p>A design system is a collection of reusable components, guided by clear standards, that can be assembled to build any number of applications.</p><p>Companies like Airbnb, Google, and IBM have invested heavily in design systems — and for good reason.</p><h2>Core Components</h2><ul><li>Color palette and typography</li><li>Spacing and layout grid</li><li>Component library</li><li>Documentation</li></ul>',
            'tags': 'Design',
            'category_id': 2,
            'cover_image': 'https://images.unsplash.com/photo-1561070791-2526d30994b5?w=800&q=80',
            'featured': False, 'author_id': 2,
        },
        {
            'title': 'Building a Career in Tech: A Practical Guide',
            'summary': 'Actionable advice for breaking into the tech industry, growing your skills, and landing your dream job.',
            'content': '<h2>Start with the Fundamentals</h2><p>Before chasing the latest framework, make sure you have a solid grasp of core computer science concepts: data structures, algorithms, and system design.</p><h2>Build in Public</h2><p>Share your projects on GitHub, write about what you learn, and engage with the community. Visibility matters.</p>',
            'tags': 'Career',
            'category_id': 3,
            'cover_image': 'https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=800&q=80',
            'featured': False, 'author_id': 1,
        },
        {
            'title': 'JavaScript Tips Every Developer Should Know',
            'summary': 'Practical JavaScript patterns and tricks that will make your code cleaner and more efficient.',
            'content': '<h2>Destructuring</h2><pre><code>const { name, age } = user;</code></pre><h2>Optional Chaining</h2><pre><code>const city = user?.address?.city;</code></pre><h2>Nullish Coalescing</h2><pre><code>const name = user.name ?? "Anonymous";</code></pre><p>These modern JavaScript features dramatically reduce boilerplate and make your code more readable.</p>',
            'tags': 'JavaScript',
            'category_id': 1,
            'cover_image': 'https://images.unsplash.com/photo-1579468118864-1b9ea3c0db4a?w=800&q=80',
            'featured': False, 'author_id': 2,
        },
        {
            'title': 'Mindfulness for Developers',
            'summary': 'How mindfulness practices can reduce burnout, improve focus, and make you a better programmer.',
            'content': '<h2>The Developer Burnout Problem</h2><p>Software development is mentally demanding. Long hours, complex problems, and constant context-switching take a toll.</p><h2>Simple Practices</h2><ul><li>Take regular breaks (Pomodoro technique)</li><li>5-minute breathing exercises between tasks</li><li>Daily journaling to process thoughts</li><li>Physical exercise — even a short walk helps</li></ul>',
            'tags': 'Lifestyle',
            'category_id': 5,
            'cover_image': 'https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=800&q=80',
            'featured': False, 'author_id': 1,
        },
    ]

    for p in sample_posts:
        pid = _next_id('post')
        words = len(p['content'].split())
        posts[pid] = obj(
            id=pid, title=p['title'], summary=p['summary'],
            content=p['content'], tags=p['tags'],
            category_id=p['category_id'], cover_image=p['cover_image'],
            featured=p['featured'], status='published',
            author_id=p['author_id'], views=0,
            reading_time_minutes=max(1, words // 200),
            created_at=now(), updated_at=now(),
        )

    # Sample comments
    for post_id in [1, 2]:
        cid = _next_id('comment')
        comments[cid] = obj(
            id=cid, post_id=post_id, author_id=2,
            content='Great article! Really helpful and well written.',
            parent_id=None, created_at=now(),
        )

# Run seed on import
seed()
