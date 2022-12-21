from crypt import methods
from flask import Flask, render_template, url_for, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta

import cal_setup as cs
import schedule as sc
import calendarlist_filter as cf

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_1.db'
db = SQLAlchemy(app)

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    scheduled = db.Column(db.Integer)
    event_id = db.Column(db.String(200))
    calendar_name = db.Column(db.String(200))

    def __repr__(self):
        return '<Task %r>' % self.id

@app.route('/', methods=["POST", "GET"])
def index():
    error = None
    if request.method == 'POST':
        db.create_all()
        form_content = request.form
        task_content = form_content['task1']
        new_task = Todo(content=task_content, scheduled = 0)

        db.session.add(new_task)
        db.session.commit()
        try:
            db.session.add(new_task)
            db.session.commit()
        except:
            return 'There was an issue adding unscheduled task to database.'
        tasks = Todo.query.all()

        service = cs.get_calendar_service()
        calendar_list = cf.all_calendars(service)
        primarycalendar = cf.primary_calendar(service)
        writablecalendars = cf.writer_owner_calendars(calendar_list)
        readercalendars = cf.reader_calendars(calendar_list)
        primary_and_writablecalendars = [primarycalendar] + [i for i in writablecalendars if i != primarycalendar]
        if form_content['calendar-name'] and form_content['starting-time'] \
            and form_content['time-length']:
            date = datetime.today()
            timezone = [calendar['timeZone'] for calendar in calendar_list if calendar['summary'] == form_content['calendar-name']][0]
            task = form_content['task1']
            event_id = sc.insert_event_helper(task, date, form_content['starting-time'], int(form_content['time-length']), service, form_content['calendar-name'],timezone)
            added_task = Todo.query.all()[-1]
            added_task.scheduled = 1
            added_task.calendar_name = form_content['calendar-name']
            added_task.event_id = event_id
            try:
                db.session.commit()
            except:
                return 'There was an issue updating your task'

            return render_template('index.html', primary_and_writablecalendars = primary_and_writablecalendars, readercalendars=readercalendars, added_task=added_task, error=error)
        elif form_content['starting-time'] =='' or form_content['time-length'] =='':
            added_task = Todo.query.all()[-1]
            error = {}
            if form_content['starting-time'] == '':
                error['starting-time'] = 'Please enter starting time.'
            if form_content['time-length'] =='':
                error['time-length'] = 'Please enter time length.'
            return render_template('index.html', primary_and_writablecalendars = primary_and_writablecalendars, readercalendars=readercalendars, added_task=added_task, error=error)
            #return redirect('/')
    else:
        db.create_all()
        service = cs.get_calendar_service()
        calendar_list = cf.all_calendars(service)
        primarycalendar = cf.primary_calendar(service)
        writablecalendars = cf.writer_owner_calendars(calendar_list)
        readercalendars = cf.reader_calendars(calendar_list)
        primary_and_writablecalendars = [primarycalendar] + [i for i in writablecalendars if i != primarycalendar]
        tasks = Todo.query.all()
        added_task = Todo.query.all()[-1]
        return render_template('index.html', primary_and_writablecalendars = primary_and_writablecalendars, readercalendars=readercalendars, added_task=added_task, error=error)
    """ 
    cal_list = ''
    for i in calendar_list['items']:
        cal_list += '<h1>' + i['summary'] + '</h1>'
    return cal_list
    
    for calendar_list_entry in calendar_list['items']:
        print (calendar_list_entry['summary'])
    """

@app.route('/unscheduletask', methods=["POST", "GET"])
def unschedule_task():
    print(request.method)
    last_task = Todo.query.all()[-1]
    event_id = last_task.event_id
    calendar_name = last_task.calendar_name
    # Delete the event
    service = cs.get_calendar_service()
    try:
        service.events().delete(
            calendarId=calendar_name,
            eventId=event_id,
        ).execute()
    except googleapiclient.errors.HttpError:
        return "Failed to unschedule task"

    last_task.scheduled = 0
    try:
        db.session.commit()
    except:
        return 'There was an issue updating your task in the database'
    #return 'task unscheduled ' + event_id
    return redirect('/')


if __name__ == "__main__":
    app.run(debug=True)