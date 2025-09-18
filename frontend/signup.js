document.getElementById("signupForm").addEventListener("submit", (e) => {
  e.preventDefault();

  const username = document.getElementById("signupUsername").value;
  const password = document.getElementById("signupPassword").value;

  if (localStorage.getItem(username)) {
    alert("User already exists. Please login.");
    return;
  }

  localStorage.setItem(username, password);
  alert("Signup successful! Please login.");
  window.location.href = "login.html";
});
