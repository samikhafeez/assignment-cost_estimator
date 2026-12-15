
const tabButtons = document.querySelectorAll(".tab-button");
const tabContents = document.querySelectorAll(".tab-content");

tabButtons.forEach(function (button) {

    button.addEventListener("click", function () {

        const targetId = button.dataset.target;

        tabContents.forEach(function (content) {
            content.hidden = true;
        });

        tabButtons.forEach(function (tab) {
            tab.classList.remove("active");
            tab.setAttribute("aria-pressed", "false");
        });

        const selectedContent = document.getElementById(targetId);

        selectedContent.hidden = false;

        button.classList.add("active");
        button.setAttribute("aria-pressed", "true");

    });

});
