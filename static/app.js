function datePickerToday(){
    date = new Date();
    document.getElementById('date').valueAsDate = date;
}

div_content = document.getElementById('indexContent')
if (div_content != null){
    div_content.addEventListener('load', datePickerToday());
}