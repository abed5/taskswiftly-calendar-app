def create_records(app, db, Form_general, Form_tasks, Todo):
    with app.app_context():
        #create the database and the db tables
        
        db.create_all()

        new_record = Form_general(
            calendar_name = 'test_1', 
            date = '2023-01-04', 
            starting_time = '11:00',
            user_id = 1
            )

        #insert into form_general
        db.session.add(new_record)
        
        #commit the changes
        db.session.commit()

        new_record_id_1 = new_record.id

        new_record = Form_general(
            calendar_name = 'test_2', 
            date = '2023-02-07', 
            starting_time = '10:00',
            user_id = 2
            )

        #insert into form_general
        db.session.add(new_record)
        
        #commit the changes
        db.session.commit()

        new_record_id_2 = new_record.id

        #insert into form_tasks for user 1
        db.session.add(Form_tasks(
            general_id = new_record_id_1, 
            content = 'task 1', 
            time_length = '15', 
            count_of_tasks = '2')
            )

        db.session.add(Form_tasks(
            general_id = new_record_id_1, 
            content = '', 
            time_length = '5', 
            count_of_tasks = '1')
            )
        
        db.session.add(Form_tasks(
            general_id = new_record_id_1, 
            content = 'task 3', 
            time_length = '10', 
            count_of_tasks = '')
            )

        db.session.add(Form_tasks(
            general_id = new_record_id_1, 
            content = '', 
            time_length = '10', 
            count_of_tasks = '')
            )

        #insert into form_tasks for user 2
        db.session.add(Form_tasks(
            general_id = new_record_id_2, 
            content = 'task_ 1', 
            time_length = '15', 
            count_of_tasks = '2')
            )

        db.session.add(Form_tasks(
            general_id = new_record_id_2, 
            content = '', 
            time_length = '5', 
            count_of_tasks = '1')
            )
        
        db.session.add(Form_tasks(
            general_id = new_record_id_2, 
            content = 'task_ 3', 
            time_length = '10', 
            count_of_tasks = '')
            )

        db.session.add(Form_tasks(
            general_id = new_record_id_2, 
            content = '', 
            time_length = '10', 
            count_of_tasks = '')
            )
        #commit the changes
        db.session.commit()

if __name__ == "__main__":
    from app import app, db
    from models import Form_general, Form_tasks, Todo

    create_records(app, db, Form_general, Form_tasks, Todo)