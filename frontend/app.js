const API_URL = 'http://localhost:5000/tasks'; // Thay bằng URL API Gateway khi lên Cloud
const USER_ID = 'USER_123';

document.getElementById('taskForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const title = document.getElementById('title').value;
    const description = document.getElementById('description').value;
    const priority = document.getElementById('priority').value;
    const dueDate = document.getElementById('dueDate').value;

    const res = await fetch(API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ userId: USER_ID, title, description, priority, dueDate })
    });

    if(res.ok) {
        document.getElementById('taskForm').reset();
        fetchTasks();
    } else {
        alert("Lỗi tạo Task! Hãy kiểm tra input.");
    }
});

async function fetchTasks() {
    const res = await fetch(`${API_URL}?userId=${USER_ID}`);
    let tasks = await res.json();
    
    // Xử lý Filter Priority
    const filterPri = document.getElementById('filterPriority').value;
    if (filterPri !== 'All') {
        tasks = tasks.filter(t => t.priority === filterPri);
    }

    // FIX: Xử lý Filter Due Date
    const filterDate = document.getElementById('filterDate').value;
    if (filterDate) {
        tasks = tasks.filter(t => t.dueDate === filterDate);
    }

    const list = document.getElementById('taskList');
    list.innerHTML = '';
    
    tasks.forEach(task => {
        const div = document.createElement('div');
        div.className = `task-item ${task.status === 'Completed' ? 'completed' : ''}`;
        div.innerHTML = `
            <div>
                <strong>${task.title}</strong> [${task.priority}]<br>
                <small>${task.dueDate ? 'Hạn: ' + task.dueDate : ''}</small>
            </div>
            <div class="task-actions">
                ${task.status !== 'Completed' ? `<button class="btn-done" onclick="completeTask('${task.taskId}')">Xong</button>` : ''}
                <button class="btn-del" onclick="deleteTask('${task.taskId}')">Xóa</button>
            </div>
        `;
        list.appendChild(div);
    });
}

async function completeTask(id) {
    await fetch(`${API_URL}/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: 'Completed' })
    });
    fetchTasks();
}

async function deleteTask(id) {
    if(confirm('Bạn có chắc muốn xóa?')) {
        await fetch(`${API_URL}/${id}`, { method: 'DELETE' });
        fetchTasks();
    }
}

const modeCheckbox = document.getElementById("modeCheckbox");

// 1. Load mode đã lưu lúc khởi động
if (localStorage.getItem("mode") === "cyberpunk") {
    document.body.classList.add("cyberpunk");
    modeCheckbox.checked = true;
} else {
    document.body.classList.remove("cyberpunk");
    modeCheckbox.checked = false;
}

// 2. Xử lý sự kiện khi gạt nút (Toggle)
modeCheckbox.addEventListener("change", () => {
    if (modeCheckbox.checked) {
        // Bật Cyberpunk
        document.body.classList.add("cyberpunk");
        localStorage.setItem("mode", "cyberpunk");
        
        // Kích hoạt hiệu ứng hack-flash (nháy màn hình)
        document.body.classList.add("hack-flash");
        setTimeout(() => document.body.classList.remove("hack-flash"), 400);
    } else {
        // Về Normal
        document.body.classList.remove("cyberpunk");
        localStorage.setItem("mode", "normal");
    }
});

// Load data lúc khởi động
fetchTasks();