def create_users(app, db, User):
    with app.app_context():
        db.create_all()
        #insert data
        db.session.add(User('michael', 'm@r.com', "i'll-nver-tell"))
        db.session.add(User('admin', 'ad@min.com', 'admin'))
        #db.session.add(User('michael', 'm@r.com', "i'll-nver-tell"))
        # commit the changes
        db.session.commit()

if __name__ == "__main__":
    from app import app, db
    from models import User
    
    create_users(app, db, User)