function myFunction(element) {
var url = element.title;
navigator.clipboard.writeText(url).then(() => {
  Swal.fire({
      position: "t",
      icon: "success",
      title: "copy in clipboard",
      showConfirmButton: false,
      timer: 1500
    });
}).catch((error) => {
  console.error("Error copying URL: ", error);
});

}

function showPopup(newsId) {
    $.ajax({
        url: '/scraping/search_related_records/' + newsId + '/',
        method: 'GET',
        success: function(data) {
            $('#modal-body').append(data);
            $('#infoModal').show();
        },
        error: function(error) {
            alert("There was an error fetching the related records:", error);
        }
    });
}

// Close the modal when the user clicks on <span> (x)
$(document).on('click', '.close', function() {
    $('#infoModal').hide();
});

// Close the modal if the user clicks anywhere outside of it
$(window).on('click', function(event) {
    if (event.target === document.getElementById('infoModal')) {
        $('#infoModal').hide();
    }
});

function displayResponse(parentNode) {
    var id = parentNode.title
    showPopup(id)
}

$(document).ready(function() {
$('#column').change(function() {
    // Obtener el valor seleccionado en el <select>
    var selectedColumn = $(this).val();
    if (
        selectedColumn === 'id' -> then{

    }
    )
    // Realizar la solicitud AJAX para obtener los valores de la columna seleccionada
    $.ajax({
        url: '/get_column_values/', // Cambia esta URL por la URL real de tu endpoint
        method: 'GET',
        data: { column: selectedColumn },
        success: function(data) {
            // Vaciar el datalist antes de agregar nuevas opciones
            var datalist = $('#browsers');
            datalist.empty();

            // Asumir que `data` es un array de valores para la columna seleccionada
            data.forEach(function(item) {
                datalist.append('<option value="' + item + '">');
            });
        },
        error: function(error) {
            console.error("Error fetching column values:", error);
        }
    });
});

// Opcional: cargar opciones iniciales para la columna por defecto si es necesario
$('#column').trigger('change');
});
