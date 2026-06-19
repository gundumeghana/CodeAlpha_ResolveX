document.addEventListener('DOMContentLoaded', () => {
    console.log('ResolveX Initialized');
    
    // Sidebar Toggle for Mobile
    const sidebar = document.querySelector('.sidebar');
    const toggleBtn = document.querySelector('.sidebar-toggle');
    
    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener('click', () => {
            sidebar.classList.toggle('active');
        });
    }

    // Set active menu item based on current path
    const currentPath = window.location.pathname;
    const menuItems = document.querySelectorAll('.menu-item');
    
    menuItems.forEach(item => {
        if (item.getAttribute('href') === currentPath) {
            item.classList.add('active');
        } else {
            item.classList.remove('active');
        }
    });
});

const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text).then(() => {
        alert('Team Code copied to clipboard!');
    }).catch(err => {
        console.error('Failed to copy: ', err);
    });
};
