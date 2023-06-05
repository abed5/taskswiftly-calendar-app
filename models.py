from app import db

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