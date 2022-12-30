function datePickerToday(){
    date = new Date();
    document.getElementById('date').valueAsDate = date;
}

div_content = document.getElementById('indexContent')
if (div_content != null){
    div_content.addEventListener('load', datePickerToday());
    div_content.addEventListener('load', startingTimePickerNow());
}

function startingTimePickerNow(){
    date = new Date();
    var hour = date.getHours(), min  = date.getMinutes();

    hour = (hour < 10 ? "0" : "") + hour;
    min = (min < 10 ? "0" : "") + min;

    var displayTime = hour + ":" + min; 

    document.getElementById('starting-time').value = displayTime;
}