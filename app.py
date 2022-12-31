from crypt import methods
from flask import Flask, render_template, url_for, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta

import googleapiclient, json

import cal_setup as cs
import schedule as sc
import calendarlist_filter as cf

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_7.db'
db = SQLAlchemy(app)

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.String(200))
    task_content_group_id = db.Column(db.String(200))
    content = db.Column(db.String(200), nullable=False)
    scheduled = db.Column(db.Integer)
    calendar_name = db.Column(db.String(200))
    completed = db.Column(db.Integer)
    def __repr__(self):
        return '<Task %r>' % self.id

class Form(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    calendar_name = db.Column(db.String(200))
    date = db.Column(db.String(10))
    starting_time = db.Column(db.String(10))
    time_length = db.Column(db.String(10))
    content = db.Column(db.String(200))
    count_of_tasks = db.Column(db.String(10))
    def __repr__(self):
        return '<Task %r>' % self.id

@app.route('/', methods=["POST", "GET"])
def home():
    error = None
    db.create_all()
    if request.method == 'POST':
        form_content = request.form
        #storing form data in form table
        new_form = Form(calendar_name=form_content['calendarname'],\
                        date=form_content['date'],\
                        starting_time=form_content['startingTime'],\
                        time_length=form_content['timeLength'],\
                        content=form_content['task1'],\
                        count_of_tasks=form_content['numberoftask1']\
            )
        try:
            db.session.add(new_form)
        except:
            return 'There was an issue adding form data to database.'


        service = cs.get_calendar_service()
        calendar_list = cf.all_calendars(service)
        primarycalendar = cf.primary_calendar(service)
        writablecalendars = cf.writer_owner_calendars(calendar_list)
        readercalendars = cf.reader_calendars(calendar_list)
        primary_and_writablecalendars = [primarycalendar] + [i for i in writablecalendars if i != primarycalendar]
        
        number_of_tasks = ''
        if form_content['numberoftask1'] != '':
            try:
                number_of_tasks = int(form_content['numberoftask1'])
                if number_of_tasks > 0:
                    pass
                else:
                    number_of_tasks = ''
            except:
                pass
        else:
            number_of_tasks = 1

        time_length = form_content['timeLength']
        if time_length == '':
            time_length = 15
        else:
            time_length = int(time_length)
        
        if form_content['calendarname'] and form_content['startingTime'] and number_of_tasks and form_content['date']:
            date = form_content['date']
            calendar_name = [i['id'] for i in calendar_list if i['summary'] == form_content['calendarname']][0]
            timezone = [calendar['timeZone'] for calendar in calendar_list if calendar['summary'] == form_content['calendarname']][0]
            tasks = [form_content['task1']]*number_of_tasks
            event_ids = sc.create_events(service, calendar_name, tasks, time_length, form_content['startingTime'], \
                date, timezone)
            task_name = form_content['task1']
            if task_name == '':
                task_name = 'untitled'
            for i in event_ids:    
                new_task = Todo(event_id = i, task_content_group_id = event_ids[0], content = task_name, scheduled = 1, calendar_name = calendar_name, completed = 0)
                try:
                    db.session.add(new_task)
                except:
                    return 'There was an issue adding unscheduled task to database.'
            
            try:
                db.session.commit()
            except:
                return 'There was an issue updating your task'

            all_tasks = Todo.query.all()[::-1]

            return render_template('index.html', primary_and_writablecalendars = primary_and_writablecalendars, readercalendars=readercalendars, tasks = all_tasks, success_flag=1, group_id = event_ids[0], selected_calendar = form_content['calendarname'], error=error)
        elif form_content['startingTime'] =='' or number_of_tasks == '' or form_content['date'] == '':
            error = {}
            if form_content['startingTime'] == '':
                error['starting-time'] = 'Please enter starting time.'
            if number_of_tasks == '':
                error['number-of-tasks'] = 'Please enter a positive number of tasks'
            if form_content['date'] == '':
                error['date'] = 'Please enter a date'
            all_tasks = Todo.query.all()[::-1]
            return render_template('index.html', primary_and_writablecalendars = primary_and_writablecalendars, readercalendars=readercalendars, tasks=all_tasks, error=error)

    else:
        service = cs.get_calendar_service()
        calendar_list = cf.all_calendars(service)
        primarycalendar = cf.primary_calendar(service)
        writablecalendars = cf.writer_owner_calendars(calendar_list)
        readercalendars = cf.reader_calendars(calendar_list)
        primary_and_writablecalendars = [primarycalendar] + [i for i in writablecalendars if i != primarycalendar]
        all_tasks = Todo.query.all()[::-1]
        try:
            form_data = Form.query.all()[-1]
        except:
            form_data = None
        return render_template('index.html', primary_and_writablecalendars = primary_and_writablecalendars, readercalendars=readercalendars, tasks=all_tasks, form_data=form_data, error=error)

@app.route('/unscheduletasks')
def unschedule_tasks():
    db.create_all()
    try:
        last_task = Todo.query.filter(Todo.scheduled==1)[-1]
        print('last task content' + last_task.content)
        group_id = last_task.task_content_group_id
        tasks = Todo.query.filter(Todo.task_content_group_id==group_id)
        [print(task.content) for task in tasks]
        service = cs.get_calendar_service()

        for task in tasks:
            if task.completed == 0:
                event_id = task.event_id
                calendar_name = task.calendar_name
                # Delete the event
                try:
                    service.events().delete(
                        calendarId=calendar_name,
                        eventId=event_id,
                    ).execute()
                except googleapiclient.errors.HttpError as err:
                    #if err.resp.get('content-type', '').startswith('application/json'):
                    #    reason = json.loads(err.content).get('error').get('errors')[0].get('reason')
                    #return reason
                    return 'failed to unschedule task on calendar'
                task.scheduled = 0

        try:
            db.session.commit()
        except:
            return 'There was an issue updating your task in the database'
    except:
        return redirect('/')
    return redirect('/')

@app.route('/completetask/<int:id>')
def complete_task(id):
    task = Todo.query.get_or_404(id)
    task.completed = 1
    try:
        db.session.commit()
    except:
        return 'There was an issue updating your task in the database'
    return redirect('/tasks')

@app.route('/tasks')
def tasks():
    all_tasks = Todo.query.all()[::-1]
    return render_template('tasks.html', tasks=all_tasks)

@app.route('/archive')
def archive():
    completed_tasks = Todo.query.filter(Todo.completed==1)[::-1]
    count = len(list(completed_tasks))
    return render_template('archive.html', tasks=completed_tasks, count=count)

if __name__ == "__main__":
    app.run(debug=True)