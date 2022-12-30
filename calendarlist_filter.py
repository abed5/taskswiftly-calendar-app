def primary_calendar(service):
    calendar = service.calendars().get(calendarId='primary').execute()
    return calendar['summary']

def all_calendars(service):
    calendars = service.calendarList().list().execute()
    return calendars['items']

def writer_owner_calendars(calendars):
    calendars = [i['summary'] for i in calendars if i['accessRole']=='owner' or i['accessRole']=='writer']
    return calendars

def reader_calendars(calendars):
    calendars = [i['summary'] for i in calendars if i['accessRole']=='reader']
    return calendars

