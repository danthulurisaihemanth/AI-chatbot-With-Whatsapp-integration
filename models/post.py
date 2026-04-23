from extensions import db
from datetime import datetime

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    summary = db.Column(db.String(300))
    status = db.Column(db.String(20), default='draft')  # draft, published
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tags = db.Column(db.String(200))  # Simple comma-separated tags (deprecated by Tag model but kept for compatibility)
    views = db.Column(db.Integer, default=0)
    featured = db.Column(db.Boolean, default=False)
    reading_time_minutes = db.Column(db.Integer)
    cover_image = db.Column(db.String(500))

    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))

    category = db.relationship('Category', backref=db.backref('posts', lazy='dynamic'))
    comments = db.relationship('Comment', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    likes = db.relationship('Like', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    bookmarks = db.relationship('Bookmark', backref='post', lazy='dynamic', cascade='all, delete-orphan')

    post_tags = db.relationship('PostTag', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    related_posts = db.relationship('RelatedPost',
                                    foreign_keys='RelatedPost.post_id',
                                    backref='source_post', lazy='dynamic', cascade='all, delete-orphan')
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'summary': self.summary,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'author': self.author.username,
            'author_id': self.author_id,
            'tags': self.tags.split(',') if self.tags else [pt.tag.name for pt in self.post_tags],
            'views': self.views,
            'featured': self.featured,
            'reading_time_minutes': self.reading_time_minutes,
            'cover_image': self.cover_image,
            'category': self.category.name if self.category else None
        }
    
    def __repr__(self):
        return f'<Post {self.title}>'