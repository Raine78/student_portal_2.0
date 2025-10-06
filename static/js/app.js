
if (document.getElementById("loginForm")) {
  document.getElementById("loginForm").addEventListener("submit", function(e) {
    e.preventDefault();

    let email = document.getElementById("email").value;
    let password = document.getElementById("password").value;

   
    let users = JSON.parse(localStorage.getItem("users")) || [
      { name: "John Doe", email: "student@mail.com", password: "1234", role: "student" },
      { name: "Jane Smith", email: "lecturer@mail.com", password: "1234", role: "lecturer" },
      { name: "Admin", email: "admin@mail.com", password: "1234", role: "admin" }
    ];

    let user = users.find(u => u.email === email && u.password === password);

    if (user) {
      localStorage.setItem("currentUser", JSON.stringify(user)); // Save session
      if (user.role === "student") {
        window.location.href = "student.html";
      } else if (user.role === "lecturer") {
        window.location.href = "lecturer.html";
      } else if (user.role === "admin") {
        window.location.href = "admin.html";
      }
    } else {
      document.getElementById("errorMsg").textContent = "Invalid email or password!";
    }
  });
}


if (window.location.pathname.includes("admin.html")) {
  let userForm = document.querySelector("form");
  let userTable = document.querySelector("table");
  let users = JSON.parse(localStorage.getItem("users")) || [];

  function renderUsers() {
    let rows = users.map((u, index) =>
      `<tr>
        <td>${u.name}</td>
        <td>${u.email}</td>
        <td>${u.role}</td>
        <td><button onclick="deleteUser(${index})">Remove</button></td>
      </tr>`
    ).join("");
    userTable.innerHTML = `
      <tr><th>Name</th><th>Email</th><th>Role</th><th>Action</th></tr>
      ${rows}`;
  }

  window.deleteUser = function(index) {
    users.splice(index, 1);
    localStorage.setItem("users", JSON.stringify(users));
    renderUsers();
  };

  userForm.addEventListener("submit", function(e) {
    e.preventDefault();
    let name = userForm.querySelector("input[type=text]").value;
    let email = userForm.querySelector("input[type=email]").value;
    let role = userForm.querySelector("select").value;
    users.push({ name, email, password: "1234", role });
    localStorage.setItem("users", JSON.stringify(users));
    renderUsers();
    userForm.reset();
  });

  renderUsers();
}

if (window.location.pathname.includes("lecturer.html")) {
  let markForm = document.querySelector("form");
  let marksTable = document.querySelector("table");
  let marks = JSON.parse(localStorage.getItem("marks")) || [];

  function renderMarks() {
    let rows = marks.map((m, index) =>
      `<tr>
        <td>${m.studentId}</td>
        <td>${m.course}</td>
        <td>${m.coursework}</td>
        <td>${m.final}</td>
        <td>
          <button onclick="editMark(${index})">Edit</button>
          <button onclick="deleteMark(${index})">Delete</button>
        </td>
      </tr>`
    ).join("");
    marksTable.innerHTML = `
      <tr><th>Student ID</th><th>Course</th><th>Coursework</th><th>Final</th><th>Actions</th></tr>
      ${rows}`;
  }

  window.deleteMark = function(index) {
    marks.splice(index, 1);
    localStorage.setItem("marks", JSON.stringify(marks));
    renderMarks();
  };

  window.editMark = function(index) {
    let m = marks[index];
    markForm.querySelector("input[placeholder='Student ID']").value = m.studentId;
    markForm.querySelector("input[placeholder='Course Code']").value = m.course;
    markForm.querySelector("input[placeholder='Coursework']").value = m.coursework;
    markForm.querySelector("input[placeholder='Final']").value = m.final;
    marks.splice(index, 1); 
  };

  markForm.addEventListener("submit", function(e) {
    e.preventDefault();
    let studentId = markForm.querySelector("input[placeholder='Student ID']").value;
    let course = markForm.querySelector("input[placeholder='Course Code']").value;
    let coursework = markForm.querySelector("input[placeholder='Coursework']").value;
    let final = markForm.querySelector("input[placeholder='Final']").value;
    marks.push({ studentId, course, coursework, final });
    localStorage.setItem("marks", JSON.stringify(marks));
    renderMarks();
    markForm.reset();
  });

  renderMarks();
}


if (window.location.pathname.includes("student.html")) {
  let marksTable = document.querySelector("table");
  let marks = JSON.parse(localStorage.getItem("marks")) || [];
  let currentUser = JSON.parse(localStorage.getItem("currentUser")) || {};

  function renderStudentMarks() {
    let rows = marks.filter(m => m.studentId === currentUser.email)
      .map(m =>
        `<tr>
          <td>${m.course}</td>
          <td>${m.coursework}</td>
          <td>${m.final}</td>
        </tr>`
      ).join("");

    if (!rows) rows = <tr><td colspan="3">No marks found.</td></tr>;

    marksTable.innerHTML = `
      <tr><th>Course</th><th>Coursework</th><th>Final</th></tr>
      ${rows}`;
  }

  renderStudentMarks();
}