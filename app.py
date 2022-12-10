from crypt import methods
from flask import Flask, render_template, url_for, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta

import cal_setup as cs
import schedule as sc

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
db = SQLAlchemy(app)

@app.route('/', methods=["POST", "GET"])
def index():
    
    if request.method == 'POST':
        service = cs.get_calendar_service()
        form_content = request.form
        if form_content['calendar-name'] and form_content['starting-time'] \
            and form_content['time-length'] and form_content['task1']:
            date = datetime.today()
            timezone = "Africa/Nairobi"
            task = form_content['task1']
            sc.insert_event_helper(task, date, form_content['starting-time'], int(form_content['time-length']), service, form_content['calendar-name'],timezone)
            return 'Success Scheduling Task'
        else:
            return 'There was an error Scheduling your Task.'
            #return redirect('/')
    else:
        service = cs.get_calendar_service()
        calendar_list = service.calendarList().list(pageToken=None).execute()
        return render_template('index.html', calendar_list=calendar_list)
    """ 
    cal_list = ''
    for i in calendar_list['items']:
        cal_list += '<h1>' + i['summary'] + '</h1>'
    return cal_list
    
    for calendar_list_entry in calendar_list['items']:
        print (calendar_list_entry['summary'])
    """

    
    


if __name__ == "__main__":
    app.run(debug=True)