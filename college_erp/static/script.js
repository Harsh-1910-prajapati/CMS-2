// small helpers for the college ERP pages

document.addEventListener("DOMContentLoaded", function () {

    // ask before deleting anything
    var deleteLinks = document.querySelectorAll(".delete-link");
    for (var i = 0; i < deleteLinks.length; i++) {
        deleteLinks[i].addEventListener("click", function (event) {
            var ok = confirm("Are you sure you want to delete this record?");
            if (!ok) {
                event.preventDefault();
            }
        });
    }

    // simple search box that filters a table
    var searchBoxes = document.querySelectorAll(".table-search");
    for (var j = 0; j < searchBoxes.length; j++) {
        searchBoxes[j].addEventListener("keyup", function () {
            var table = document.getElementById(this.getAttribute("data-table"));
            var text = this.value.toLowerCase();
            if (!table) {
                return;
            }
            var rows = table.querySelectorAll("tbody tr");
            for (var k = 0; k < rows.length; k++) {
                if (rows[k].innerText.toLowerCase().indexOf(text) > -1) {
                    rows[k].style.display = "";
                } else {
                    rows[k].style.display = "none";
                }
            }
        });
    }

});
