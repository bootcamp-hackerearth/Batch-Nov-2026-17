
import { Task } from "./task.js";

const taskForm = document.getElementById("taskForm");
const taskInput = document.getElementById("taskInput");
const taskList = document.getElementById("taskList");
const emptyMessage = document.getElementById("emptyMessage");

const tasks = [];
let nextId = 1;

function renderTasks() {
    taskList.innerHTML = "";

    emptyMessage.hidden = tasks.length > 0;

    tasks.forEach(task => {
        const listItem = document.createElement("li");

        listItem.dataset.id = task.id;

        const taskText = document.createElement("span");

        taskText.textContent = task.title;

        if (task.completed) {
            taskText.classList.add("completed");
        }
        taskText.style.textDecoration = task.completed
            ? "line-through"
            : "none";

        const toggleButton = document.createElement("button");

        toggleButton.textContent = task.completed
            ? "Undo"
            : "Complete";

        toggleButton.dataset.action = "toggle";

        const deleteButton = document.createElement("button");

        deleteButton.textContent = "Delete";

        deleteButton.dataset.action = "delete";

        listItem.appendChild(taskText);
        listItem.appendChild(toggleButton);
        listItem.appendChild(deleteButton);

        taskList.appendChild(listItem);
    });
}

taskForm.addEventListener("submit", function (event) {
    event.preventDefault();

    const title = taskInput.value.trim();

    if (title === "") {
        return;
    }

    const newTask = new Task(nextId, title);

    tasks.push(newTask);

    nextId++;

    taskInput.value = "";

    renderTasks();
});

taskList.addEventListener("click", function (event) {
    const button = event.target.closest("button");

    if (!button || !taskList.contains(button)) {
        return;
    }

    const listItem = button.closest("li");

    const taskId = Number(listItem.dataset.id);

    const task = tasks.find(item => item.id === taskId);

    if (!task) {
        return;
    }

    const action = button.dataset.action;

    if (action === "toggle") {
        task.toggleCompleted();
    }

    if (action === "delete") {
        const index = tasks.findIndex(
            item => item.id === taskId
        );

        tasks.splice(index, 1);
    }

    renderTasks();
});

renderTasks();
