function datePickerToday(){
    date = new Date();
    document.getElementById('date').valueAsDate = date;
}

function startingTimePickerNow(){
    date = new Date();
    var hour = date.getHours(), min  = date.getMinutes();

    hour = (hour < 10 ? "0" : "") + hour;
    min = (min < 10 ? "0" : "") + min;

    var displayTime = hour + ":" + min; 

    document.getElementById('starting-time').value = displayTime;
}