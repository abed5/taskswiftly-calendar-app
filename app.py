from crypt import methods
from flask import Flask, render_template, url_for, request, redirect, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

from sqlalchemy.exc import IntegrityError

from flask_login import LoginManager, login_user, login_required, logout_user, current_user

from form import LoginForm, RegisterForm

from datetime import datetime, timedelta
from functools import wraps

import os

import googleapiclient, json

import cal_setup as cs
import schedule as sc
import calendarlist_filter as cf


# create the application object
app = Flask(__name__)
bcrypt = Bcrypt(app)

# create an instance of LoginManager
login_manager = LoginManager()
# registering login_manager with app
login_manager.init_app(app)

# config
app.config.from_object(os.environ['APP_SETTINGS'])

db = SQLAlchemy(app)

import models

#defining a login view that handles out user authentication
login_manager.login_view = "login"

# this decorator registers the load function with flask login
# after a user logs in, we grab user info from postgres based on user id and then we store data in session cookie
# i.e th function loads user from the database and stores the info in the session
@login_manager.user_loader
def load(user_id):
    return db.session.query(models.User).filter(models.User.id == int(user_id)).first()


# use decorators to link the function to the url
@app.route('/', methods=["POST", "GET"])
@login_required
def home():
    error = None
    form_general = None
    form_tasks = None
    db.create_all()
    if request.method == 'POST':
        form_content = request.form

        #storing general form data in Form_general table
        new_form_general = models.Form_general(calendar_name=form_content['calendarname'],\
                        date=form_content['date'],\
                        starting_time=form_content['startingTime'],
                        user_id = current_user.get_id()
            )
        try:
            db.session.add(new_form_general)
        except:
            return 'There was an issue adding form data to database.'
        try:
                db.session.commit()
        except:
            return 'There was an issue commiting tasks to database'
        
        general_id = db.session.query(models.Form_general).all()[-1].id
        
        #iterating through tasks in request.form and storing id in all_task_ids if it has any entry and task_ids if timeLength is available
        all_task_ids =[]
        task_ids = []
        for i in range(50):
            try:
                if form_content['task'+str(i)] or form_content['timeLength'+str(i)] or form_content['countoftask'+str(i)]:
                    all_task_ids.append(str(i))
                    if form_content['timeLength'+str(i)]:
                        task_ids.append(str(i))
            except:
                pass

        #storing tasks form data in Form_tasks data
        for i in all_task_ids:
            new_form_tasks = models.Form_tasks(
                general_id = general_id, \
                content = form_content['task'+i], \
                time_length = form_content['timeLength'+i], \
                count_of_tasks = form_content['countoftask'+i]
            )
            try:
                db.session.add(new_form_tasks)
            except:
                return 'There was an issue adding form data to database.'

        #commiting changes to database
        try:
                db.session.commit()
        except:
            return 'There was an issue commiting tasks to database'

        service = cs.get_calendar_service()
        calendar_list = cf.all_calendars(service)
        primarycalendar = cf.primary_calendar(service)
        writablecalendars = cf.writer_owner_calendars(calendar_list)
        readercalendars = cf.reader_calendars(calendar_list)
        primary_and_writablecalendars = [primarycalendar] + [i for i in writablecalendars if i != primarycalendar]
        
        if form_content['calendarname'] and form_content['date'] and form_content['startingTime'] and task_ids != []:
            date = form_content['date']
            calendar_name = [i['id'] for i in calendar_list if i['summary'] == form_content['calendarname']][0]
            timezone = [calendar['timeZone'] for calendar in calendar_list if calendar['summary'] == form_content['calendarname']][0]
            tasks = []

            for i in task_ids:
                #massaging countoftask<id> and timeLength<id>
                count_of_task = ''
                if form_content['countoftask'+i] != '':
                    try:
                        count_of_task = int(form_content['countoftask'+i])
                        if count_of_task > 0:
                            pass
                        else:
                            count_of_task = 1
                    except:
                        pass
                else:
                    count_of_task = 1
                
                time_length = ''
                if form_content['timeLength'+i] != '':
                    try:
                        time_length = int(form_content['timeLength'+i])
                        if time_length > 0:
                            pass
                        else:
                            time_length = 15
                    except:
                        pass
                else:
                    time_length = 15

                tasks.append([form_content['task'+i], time_length, count_of_task])
            
            event_ids = sc.create_events(service, calendar_name, tasks, form_content['startingTime'], date, timezone)

            counter = 0
            for i in tasks:
                for j in range(i[2]):
                    content = i[0]
                    if content == '':
                        content = 'untitled'
                    new_task = models.Todo(event_id = event_ids[counter], general_id = general_id, content = content, scheduled = 1, calendar_name = calendar_name, completed = 0, time_length=i[1])
                    try:
                        db.session.add(new_task)
                    except:
                        return 'There was an issue adding unscheduled task to database.'
                    counter+=1
            
            try:
                db.session.commit()
            except:
                return 'There was an issue updating your task'
            
            session['success_flag'] = 1
            
            return redirect('/')
        elif form_content['date'] == '' or form_content['startingTime'] =='' or task_ids == []:
            error = {}
            if form_content['startingTime'] == '':
                error['starting-time'] = 'Please enter starting time.'
            if task_ids == []:
                error['length-of-task'] = 'Please enter length of task in minutes'
            if form_content['date'] == '':
                error['date'] = 'Please enter a date'
            all_tasks = db.session.query(models.Todo).all()[::-1]
            return render_template('index.html', primary_and_writablecalendars = primary_and_writablecalendars, readercalendars=readercalendars, tasks=all_tasks, selected_calendar = form_content['calendarname'], error=error)

    else:
        success_flag = session.get('success_flag', None)
        session['success_flag'] = None
        service = cs.get_calendar_service()
        calendar_list = cf.all_calendars(service)
        primarycalendar = cf.primary_calendar(service)
        writablecalendars = cf.writer_owner_calendars(calendar_list)
        readercalendars = cf.reader_calendars(calendar_list)
        primary_and_writablecalendars = [primarycalendar] + [i for i in writablecalendars if i != primarycalendar]
        try:
            form_general = db.session.query(models.Form_general).filter_by(user_id = current_user.get_id()).all()[-1]
            form_tasks = db.session.query(models.Form_tasks).filter(models.Form_tasks.general_id == form_general.id)
        except:
            pass
        return render_template('index.html', primary_and_writablecalendars = primary_and_writablecalendars, readercalendars=readercalendars, form_general=form_general, form_tasks=form_tasks, success_flag=success_flag, error=error)

@app.route('/unscheduletasks')
@login_required
def unschedule_tasks():
    db.create_all()
    try:
        last_task = db.session.query(models.Todo).filter(models.Todo.scheduled==1)[-1]
        group_id = last_task.general_id
        tasks = db.session.query(models.Todo).filter(models.Todo.general_id==group_id)
        service = cs.get_calendar_service()
        calendar_list = cf.all_calendars(service)
        #[print(task.completed) for task in tasks]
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
                except googleapiclient.errors.HttpError:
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
@login_required
def complete_task(id):
    task = db.session.query(models.Todo).get_or_404(id)
    task.completed = 1
    try:
        db.session.commit()
    except:
        return 'There was an issue updating your task in the database'
    return redirect('/tasks')

@app.route('/tasks')
@login_required
def tasks():
    all_tasks = db.session.query(models.Todo).all()[::-1]
    return render_template('tasks.html', tasks=all_tasks)

@app.route('/archive')
@login_required
def archive():
    completed_tasks = db.session.query(models.Todo).filter(models.Todo.completed==1)[::-1]
    count = len(list(completed_tasks))
    return render_template('archive.html', tasks=completed_tasks, count=count)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    form = LoginForm(request.form)
    if request.method == 'POST':
        if form.validate_on_submit():
            user = db.session.query(models.User).filter_by(name=request.form['username']).first()
            if user is not None and bcrypt.check_password_hash(
                user.password, request.form['password']
                ):
                login_user(user)
                flash('You were just logged in')
                return redirect(url_for('home'))
            else:
                error = 'Invalid Credentials. Please try again.'
                return render_template('login.html', form=form, error=error)
        else:
            return 'invalidate on submit'
    return render_template('login.html', form=form, error=error)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You were just logged out')
    return redirect(url_for('welcome'))

@app.route('/welcome')
def welcome():
    return render_template('welcome.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm(models, app=app)
    if form.validate_on_submit():
        user = models.User(
            name=form.username.data,
            email=form.email.data,
            password=form.password.data
        )
        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            #print(e.__class__.__name__)
            return 'Username already exists. Please choose a different one.'
        except:
            return 'There was an error with your registration.'
        login_user(user)
        return redirect(url_for('home'))
    return render_template('register.html', form=form)
if __name__ == "__main__":
    app.run()