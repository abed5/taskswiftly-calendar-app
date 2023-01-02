from datetime import datetime, timedelta
def insert_event(task, startTime, endTime,serv, cal_ID, timeZone, description = ''):
    event_result = serv.events().insert(calendarId=cal_ID,
           body={
               "summary": task,
               "description": description,
               "start": {"dateTime": startTime, "timeZone": timeZone},
               "end": {"dateTime": endTime, "timeZone": timeZone},
               #"colorId": "11",
           }
        ).execute()
    return event_result['id']
    #print("created event")
    #print("summary: ", event_result['summary'])

def insert_event_helper(task, date, starting_time, length_of_task, service, calendar, timezone, description = ''):
    hour = int(starting_time[0:2])
    minute = int(starting_time[3:5])
    date_time = datetime(date.year, date.month, date.day, hour, minute)
    event_id = insert_event(task, date_time.isoformat(), (date_time + timedelta(minutes = length_of_task)).isoformat(), \
            service, calendar, timezone, description='')
    return event_id

def create_events(service, calendar, list_of_tasks, starting_time, date, timezone):
    hour = int(starting_time[0:2])
    minute = int(starting_time[3:5])
    date_yyyy_mm_dd = [int(i) for i in date.split('-')]
    date_time = datetime(date_yyyy_mm_dd[0], date_yyyy_mm_dd[1], date_yyyy_mm_dd[2], hour, minute)
    event_ids = []
    print(list_of_tasks)
    for task in list_of_tasks:
        for i in range(task[2]):
            event_ids.append(insert_event(task, date_time.isoformat(), (date_time + timedelta(minutes = task[1])).isoformat(), \
                service, calendar, timezone, description=''))
            date_time = date_time + timedelta(minutes = task[1])
    return event_ids