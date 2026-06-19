/* Page Specific JavaScript */

// Task dragging placeholder
const initDragAndDrop = () => {
    const containers = document.querySelectorAll('.tasks-container');
    if (!containers.length) return;

    containers.forEach(container => {
        new Sortable(container, {
            group: 'tasks',
            animation: 150,
            ghostClass: 'sortable-ghost',
            onEnd: (evt) => {
                const taskId = evt.item.getAttribute('data-id');
                const newStatus = evt.to.getAttribute('data-status');
                const oldStatus = evt.from.getAttribute('data-status');

                if (newStatus !== oldStatus) {
                    fetch(`/tasks/move/${taskId}/${newStatus}`)
                        .then(res => {
                            if (!res.ok || res.redirected && res.url.includes('tasks')) {
                                // If sequential check fails, it will redirect with flash message
                                // We might want to reload to show the flash and revert UI
                                window.location.reload();
                            }
                        })
                        .catch(err => {
                            console.error('Move failed:', err);
                            window.location.reload();
                        });
                }
            }
        });
    });
    console.log('Kanban drag and drop initialized');
};

// Modal handlers
window.openModal = (modalId) => {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('hidden');
        document.body.style.overflow = 'hidden';
    }
};

window.closeModal = (modalId) => {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('hidden');
        document.body.style.overflow = 'auto';
    }
};

// Dropdown handlers
window.toggleDropdown = (id) => {
    const dropdown = document.getElementById(id);
    if (dropdown) {
        dropdown.classList.toggle('hidden');
    }
    // Close other dropdowns
    document.querySelectorAll('.dropdown-content, .task-menu').forEach(el => {
        if (el.id !== id) el.classList.add('hidden');
    });
};

// Task action handlers
window.viewTask = (id) => {
    fetch(`/tasks/api/${id}`)
        .then(res => res.json())
        .then(data => {
            document.getElementById('modal-title').innerText = 'View Task';
            document.getElementById('edit-title').value = data.title;
            document.getElementById('edit-title').disabled = true;
            document.getElementById('edit-description').value = data.description;
            document.getElementById('edit-description').disabled = true;
            document.getElementById('edit-priority').value = data.priority;
            document.getElementById('edit-priority').disabled = true;
            document.getElementById('edit-status').value = data.status;
            document.getElementById('edit-status').disabled = true;
            document.getElementById('save-btn').classList.add('hidden');
            openModal('edit-task-modal');
        });
};

window.editTask = (id) => {
    fetch(`/tasks/api/${id}`)
        .then(res => res.json())
        .then(data => {
            document.getElementById('modal-title').innerText = 'Edit Task';
            document.getElementById('edit-title').value = data.title;
            document.getElementById('edit-title').disabled = false;
            document.getElementById('edit-description').value = data.description;
            document.getElementById('edit-description').disabled = false;
            document.getElementById('edit-priority').value = data.priority;
            document.getElementById('edit-priority').disabled = false;
            document.getElementById('edit-status').value = data.status;
            document.getElementById('edit-status').disabled = false;
            document.getElementById('save-btn').classList.remove('hidden');
            document.getElementById('edit-task-form').action = `/tasks/edit/${id}`;
            openModal('edit-task-modal');
        });
};

// Event Listeners for closing modals and dropdowns
document.addEventListener('DOMContentLoaded', () => {
    // Close on ESC key
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            const activeModals = document.querySelectorAll('.modal-overlay:not(.hidden)');
            activeModals.forEach(modal => closeModal(modal.id));
        }
    });

    // Close on overlay click or outside dropdown
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal-overlay')) {
            closeModal(e.target.id);
        }
        if (!e.target.closest('.task-actions') && !e.target.closest('[onclick^="toggleDropdown"]')) {
            document.querySelectorAll('.dropdown-content, .task-menu').forEach(el => el.classList.add('hidden'));
        }
    });
});

// Team page helpers
window.copyToClipboard = (text) => {
    navigator.clipboard.writeText(text).then(() => {
        alert('Team code copied to clipboard!');
    }).catch(err => {
        console.error('Failed to copy: ', err);
    });
};

window.generateInviteLink = (code) => {
    const link = `${window.location.origin}/register?action=join&code=${code}`;
    navigator.clipboard.writeText(link).then(() => {
        alert('Invite link generated and copied to clipboard!\n' + link);
    }).catch(err => {
        console.error('Failed to copy link: ', err);
    });
};

// Conflict page helpers
if (window.location.pathname === '/tasks') {
    initDragAndDrop();
}
