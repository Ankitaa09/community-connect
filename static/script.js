// Register Volunteer
function registerVolunteer() {
    const name = document.getElementById("name").value;
    const email = document.getElementById("email").value;
    const skills = document.getElementById("skills").value;
    const location = document.getElementById("location").value;

    fetch("/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, skills, location })
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message);
        loadVolunteersDropdown();
    });
}

// Add Project
function addProject() {
    const title = document.getElementById("projectTitle").value;
    const description = document.getElementById("projectDescription").value;
    const location = document.getElementById("projectLocation").value;
    const required_skills = document.getElementById("projectSkills").value;

    fetch("/add_project", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, description, location, required_skills })
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message);
        loadProjectsDropdown();
    });
}

// Apply
function applyToProject() {
    const volunteer_id = document.getElementById("volunteerSelect").value;
    const project_id = document.getElementById("projectSelect").value;

    fetch("/apply", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ volunteer_id, project_id })
    })
    .then(res => res.json())
    .then(data => alert(data.message));
}

// Load Volunteers List
function loadVolunteers() {
    fetch("/volunteers")
    .then(res => res.json())
    .then(data => {
        const list = document.getElementById("volunteerList");
        list.innerHTML = "";
        data.forEach(v => {
            const li = document.createElement("li");
            li.innerText = v.name + " | " + v.skills + " | " + v.location;
            list.appendChild(li);
        });
    });
}

// Load Projects List
function loadProjects() {
    fetch("/projects")
    .then(res => res.json())
    .then(data => {
        const list = document.getElementById("projectList");
        list.innerHTML = "";
        data.forEach(p => {
            const li = document.createElement("li");
            li.innerText = p.title + " | " + p.location + " | " + p.required_skills;
            list.appendChild(li);
        });
    });
}

// Load Applications
function loadApplications() {
    fetch("/applications")
    .then(res => res.json())
    .then(data => {
        const list = document.getElementById("applicationList");
        list.innerHTML = "";
        data.forEach(a => {
            const li = document.createElement("li");
            li.innerText = a.volunteer_name + " applied to " + a.project_title;
            list.appendChild(li);
        });
    });
}

// Populate Dropdowns
function loadVolunteersDropdown() {
    fetch("/volunteers")
    .then(res => res.json())
    .then(data => {
        const select = document.getElementById("volunteerSelect");
        select.innerHTML = "";
        data.forEach(v => {
            const option = document.createElement("option");
            option.value = v.id;
            option.text = v.name;
            select.appendChild(option);
        });
    });
}

function loadProjectsDropdown() {
    fetch("/projects")
    .then(res => res.json())
    .then(data => {
        const select = document.getElementById("projectSelect");
        select.innerHTML = "";
        data.forEach(p => {
            const option = document.createElement("option");
            option.value = p.id;
            option.text = p.title;
            select.appendChild(option);
        });
    });
}

// Auto load dropdowns on page load
window.onload = function() {
    loadVolunteersDropdown();
    loadProjectsDropdown();
};