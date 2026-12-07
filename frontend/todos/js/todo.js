// Remove credential query parameters left by a previous native form submission.
if (new URLSearchParams(window.location.search).has("password")) {
    window.history.replaceState(null, "", window.location.pathname);
}

// Store the backend API address, excluding the resource path.
const API_BASE_URL = "http://127.0.0.1:8002";
// Find the account form shown before login.
const authForm = document.getElementById("authForm");
// Find the account username input.
const authUsername = document.getElementById("authUsername");
// Find the account password input.
const authPassword = document.getElementById("authPassword");
// Find the account form submit button.
const authSubmitButton = document.getElementById("authSubmitButton");
// Find the button that switches between login and registration.
const authModeButton = document.getElementById("authModeButton");
// Find the message area for account errors and success messages.
const authMessage = document.getElementById("authMessage");
// Find the account panel shown while signed out.
const authPanel = document.getElementById("authPanel");
// Find the application panel shown while signed in.
const todoApp = document.getElementById("todoApp");
// Find the account label shown beside the logout button.
const signedInAs = document.getElementById("signedInAs");
// Find the button that logs out the current account.
const logoutButton = document.getElementById("logoutButton");
// Find the form containing the task input and action buttons.
const todoForm = document.getElementById("todoForm");
// Find the text field used to enter or edit a task.
const todoInput = document.getElementById("todoInput");
// Find the button used to submit a new task.
const addButton = document.getElementById("addButton");
// Find the button shown while editing a task.
const updateButton = document.getElementById("updateButton");
// Find the button used to cancel editing.
const cancelEditButton = document.getElementById("cancelEditButton");
// Find the task success and error message area.
const messageArea = document.getElementById("messageArea");
// Find the list where task rows are displayed.
const todoList = document.getElementById("todoList");

// Keep the current login token in memory and session storage for this browser tab.
let accessToken = sessionStorage.getItem("todoAccessToken");
// Remember the account currently signed in.
let signedInUser = null;
// Track whether the account form is registering or logging in.
let authMode = "login";
// Keep the latest task objects so edit and delete actions can find them.
let currentTodos = [];
// Store the id of the task being edited, or null while adding a new one.
let editingTodoId = null;

// Display account feedback with its success or error color.
function showAuthMessage(message, messageType = "error") {
    authMessage.textContent = message;
    authMessage.className = `message message--${messageType}`;
}

// Display task feedback with its success or error color.
function showMessage(message, messageType) {
    messageArea.textContent = message;
    messageArea.className = `message message--${messageType}`;
}

// Read a useful error message from a FastAPI response when possible.
async function responseError(response, fallback) {
    const body = await response.json().catch(() => ({}));
    if (Array.isArray(body.detail)) {
        return body.detail.map((item) => item.msg).join(" ");
    }
    return body.detail || `${fallback} (HTTP ${response.status}).`;
}

// Show either the account panel or the private task application.
function setSignedInUser(user, token = null) {
    signedInUser = user;
    if (token) {
        accessToken = token;
        sessionStorage.setItem("todoAccessToken", token);
    }
    authPanel.hidden = Boolean(user);
    todoApp.hidden = !user;
    signedInAs.textContent = user ? `Signed in as ${user.username}` : "";
    if (!user) {
        accessToken = null;
        sessionStorage.removeItem("todoAccessToken");
        currentTodos = [];
        todoList.replaceChildren();
        resetEditMode();
    }
}

// Send an API request and attach the active bearer token when one exists.
async function apiRequest(path, options = {}) {
    const headers = new Headers(options.headers || {});
    if (accessToken) {
        headers.set("Authorization", `Bearer ${accessToken}`);
    }
    const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
    if (response.status === 401 && accessToken) {
        setSignedInUser(null);
        showAuthMessage("Your session expired. Please log in again.");
    }
    return response;
}

// Change the account form labels and browser autocomplete for the selected mode.
function updateAuthMode() {
    const registering = authMode === "register";
    authSubmitButton.textContent = registering ? "Create account" : "Log in";
    authModeButton.textContent = registering ? "I already have an account" : "Create an account";
    document.getElementById("authTitle").textContent = registering ? "Create your account" : "Welcome to To-Do";
    document.getElementById("authDescription").textContent = registering
        ? "Choose a username and password to keep your tasks private."
        : "Log in to manage your tasks, or create an account.";
    authPassword.minLength = registering ? 8 : 1;
    authPassword.autocomplete = registering ? "new-password" : "current-password";
    authMessage.textContent = "";
}

// Register an account or log in, then open that account's task list.
async function submitAuthForm(event) {
    event.preventDefault();
    const endpoint = authMode === "register" ? "/auth/register" : "/auth/login";
    const credentials = {
        username: authUsername.value.trim(),
        password: authPassword.value,
    };
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(credentials),
        });
        if (!response.ok) {
            throw new Error(await responseError(response, "Could not authenticate"));
        }
        const result = await response.json();
        setSignedInUser(result.user, result.access_token);
        authForm.reset();
        showMessage(`Welcome, ${result.user.username}.`, "success");
        await loadTodos();
    } catch (error) {
        showAuthMessage(error.message);
    }
}

// Revoke the backend session and clear this browser tab's login state.
async function logout() {
    let revoked = false;
    try {
        const response = await apiRequest("/auth/logout", { method: "POST" });
        if (!response.ok) {
            throw new Error(await responseError(response, "Could not revoke the session"));
        }
        revoked = true;
    } catch (error) {
        showAuthMessage(`Signed out here, but the server could not confirm logout: ${error.message}`);
    }
    setSignedInUser(null);
    if (revoked) {
        showAuthMessage("You have been logged out.", "success");
    }
}

// Create task buttons with safe text and the task id needed by click handling.
function createTaskButton(label, action, todoId, buttonClass) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `button ${buttonClass}`;
    button.dataset.action = action;
    button.dataset.todoId = String(todoId);
    button.textContent = label;
    return button;
}

// Rebuild the visible task list from the current task objects.
function renderTodos(todos) {
    currentTodos = todos;
    todoList.replaceChildren();
    todos.forEach((todo) => {
        const listItem = document.createElement("li");
        listItem.className = "todo-item";
        const title = document.createElement("span");
        title.className = "todo-title";
        title.textContent = todo.title;
        const actions = document.createElement("div");
        actions.className = "todo-actions";
        actions.appendChild(createTaskButton("Edit", "edit", todo.id, "button--secondary"));
        actions.appendChild(createTaskButton("Delete", "delete", todo.id, "button--danger"));
        listItem.appendChild(title);
        listItem.appendChild(actions);
        todoList.appendChild(listItem);
    });
}

// Load tasks belonging to the signed-in account.
async function loadTodos() {
    try {
        const response = await apiRequest("/todos/");
        if (!response.ok) {
            throw new Error(await responseError(response, "Unable to load tasks"));
        }
        renderTodos(await response.json());
    } catch (error) {
        showMessage(`Could not load tasks. ${error.message}`, "error");
    }
}

// Create a new task for the signed-in account.
async function addTodo() {
    const title = todoInput.value.trim();
    if (!title) {
        showMessage("Enter a task title before adding it.", "error");
        return;
    }
    try {
        const response = await apiRequest("/todos/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title }),
        });
        if (!response.ok) {
            throw new Error(await responseError(response, "Unable to add the task"));
        }
        currentTodos.push(await response.json());
        renderTodos(currentTodos);
        todoInput.value = "";
        showMessage("To-Do added successfully.", "success");
    } catch (error) {
        showMessage(`Could not add the task. ${error.message}`, "error");
    }
}

// Put the selected task into the form and switch to edit mode.
function startEditing(todoId) {
    const todo = currentTodos.find((item) => item.id === Number(todoId));
    if (!todo) {
        showMessage("That task is no longer available. Refresh the task list.", "error");
        return;
    }
    editingTodoId = todo.id;
    todoInput.value = todo.title;
    addButton.hidden = true;
    updateButton.hidden = false;
    cancelEditButton.hidden = false;
    todoInput.focus();
    showMessage(`Editing: ${todo.title}`, "success");
}

// Clear the edit id and restore the form's add-task state.
function resetEditMode() {
    editingTodoId = null;
    todoInput.value = "";
    addButton.hidden = false;
    updateButton.hidden = true;
    cancelEditButton.hidden = true;
}

// Cancel editing without sending a request to the backend.
function cancelEditing() {
    resetEditMode();
    showMessage("Editing canceled.", "success");
}

// Save the edited title for the selected task.
async function updateTodo() {
    if (editingTodoId === null) {
        showMessage("Choose a task to edit before updating.", "error");
        return;
    }
    const title = todoInput.value.trim();
    if (!title) {
        showMessage("A task title cannot be empty.", "error");
        return;
    }
    try {
        const response = await apiRequest(`/todos/${editingTodoId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title }),
        });
        if (!response.ok) {
            throw new Error(await responseError(response, "Unable to update the task"));
        }
        const updatedTodo = await response.json();
        currentTodos = currentTodos.map((todo) => todo.id === updatedTodo.id ? updatedTodo : todo);
        renderTodos(currentTodos);
        resetEditMode();
        showMessage("To-Do updated successfully.", "success");
    } catch (error) {
        showMessage(`Could not update the task. ${error.message}`, "error");
    }
}

// Confirm and delete the selected task.
async function deleteTodo(todoId) {
    const todo = currentTodos.find((item) => item.id === Number(todoId));
    if (!todo) {
        showMessage("That task is no longer available. Refresh the task list.", "error");
        return;
    }
    if (!window.confirm(`Delete "${todo.title}"?`)) {
        return;
    }
    try {
        const response = await apiRequest(`/todos/${todoId}`, { method: "DELETE" });
        if (!response.ok) {
            throw new Error(await responseError(response, "Unable to delete the task"));
        }
        currentTodos = currentTodos.filter((item) => item.id !== Number(todoId));
        renderTodos(currentTodos);
        if (editingTodoId === Number(todoId)) {
            resetEditMode();
        }
        showMessage("To-Do deleted successfully.", "success");
    } catch (error) {
        showMessage(`Could not delete the task. ${error.message}`, "error");
    }
}

// Route a task-list button click to its Edit or Delete operation.
function handleTodoListClick(event) {
    const clickedButton = event.target.closest("button[data-action]");
    if (!clickedButton) {
        return;
    }
    const { action, todoId } = clickedButton.dataset;
    if (action === "edit") {
        startEditing(todoId);
        return;
    }
    if (action === "delete") {
        deleteTodo(todoId);
    }
}

// Restore a valid saved login or leave the visitor at the account form.
async function initializeApplication() {
    updateAuthMode();
    if (!accessToken) {
        setSignedInUser(null);
        return;
    }
    try {
        const response = await apiRequest("/auth/me");
        if (!response.ok) {
            setSignedInUser(null);
            showAuthMessage("Your saved session is no longer valid. Please log in.");
            return;
        }
        setSignedInUser(await response.json());
        await loadTodos();
    } catch (error) {
        setSignedInUser(null);
        showAuthMessage(`Could not restore your session. ${error.message}`);
    }
}

// Switch between registration and login modes when the account-mode button is clicked.
authModeButton.addEventListener("click", () => {
    authMode = authMode === "login" ? "register" : "login";
    updateAuthMode();
});

// Submit account credentials to registration or login.
authForm.addEventListener("submit", submitAuthForm);

// Revoke the current account session when the user logs out.
logoutButton.addEventListener("click", logout);

// Prevent normal page navigation and select add or update behavior.
todoForm.addEventListener("submit", (event) => {
    event.preventDefault();
    if (editingTodoId !== null) {
        updateTodo();
        return;
    }
    addTodo();
});

// Connect the Update button to the task update function.
updateButton.addEventListener("click", updateTodo);

// Connect the Cancel button to the cancel-edit function.
cancelEditButton.addEventListener("click", cancelEditing);

// Handle dynamically created Edit and Delete buttons through their shared list.
todoList.addEventListener("click", handleTodoListClick);

// Restore the account session after the browser has parsed the HTML.
document.addEventListener("DOMContentLoaded", initializeApplication);
