document.addEventListener("visibilitychange", function () {

    if (document.hidden) {

        console.log("Tab switched");

        // Future:
        // fetch("/api/proctor/tab_switch", ...)

    }

});