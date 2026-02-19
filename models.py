from app import db, bcrypt

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.String(200))
    general_id = db.Column(db.String(200))
    content = db.Column(db.String(200), nullable=False)
    scheduled = db.Column(db.Integer)
    calendar_name = db.Column(db.String(200))
    completed = db.Column(db.Integer)
    time_length = db.Column(db.Integer)
    def __repr__(self):
        return '<Task %r>' % self.id

class Form_general(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    calendar_name = db.Column(db.String(200))
    date = db.Column(db.String(10))
    starting_time = db.Column(db.String(10))
    user_id = db.Column(db.Integer)
    def __repr__(self):
        return '<Task %r>' % self.id

class Form_tasks(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    general_id = db.Column(db.Integer)
    content = db.Column(db.String(200))
    time_length = db.Column(db.String(10))
    count_of_tasks = db.Column(db.String(10))
    def __repr__(self):
        return '<Task %r>' % self.id

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    email = db.Column(db.String, nullable=False)
    password = db.Column(db.String, nullable=False)

    def __init__(self, name, email, password):
        self.name = name
        self.email = email
        self.password = bcrypt.generate_password_hash(password).decode('utf-8')

    def is_authenticated(self):
        return True

    def is_active(self):
        return True

    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)

    def __repr__(self):
        return '<name {}'.format(self.name)