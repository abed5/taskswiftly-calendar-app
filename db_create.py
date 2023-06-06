from app import app, db
from models import Form_general, Form_tasks, Todo

with app.app_context():
    #create the database and the db tables
    db.create_all()

    #insert

    #commit the changes
    db.session.commit()