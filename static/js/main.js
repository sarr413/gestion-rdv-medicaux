// Main JavaScript file for RV App

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Sidebar toggle for mobile
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebar = document.querySelector('.sidebar');
    
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('show');
        });
    }

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Search functionality
    const searchInput = document.querySelector('.search-bar input');
    if (searchInput) {
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch(this.value);
            }
        });
    }

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });

    // Form validation enhancements
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Date picker enhancements
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(function(input) {
        // Set min date to today for future appointments
        if (input.name.includes('date_rdv') || input.name.includes('appointment')) {
            const today = new Date().toISOString().split('T')[0];
            input.min = today;
        }
    });

    // Time picker enhancements
    const timeInputs = document.querySelectorAll('input[type="time"]');
    timeInputs.forEach(function(input) {
        // Set default working hours
        if (!input.value) {
            input.value = '09:00';
        }
    });

    // Appointment status color updates
    updateAppointmentStatusColors();

    // Real-time notifications (placeholder for future WebSocket implementation)
    initializeNotifications();
});

function performSearch(query) {
    if (query.trim() === '') return;
    
    // This would typically make an AJAX request to search
    console.log('Searching for:', query);
    
    // For now, we'll just redirect to the appropriate list page with search parameter
    const currentPath = window.location.pathname;
    if (currentPath.includes('patients')) {
        window.location.href = `/patients/?search=${encodeURIComponent(query)}`;
    } else if (currentPath.includes('appointments')) {
        window.location.href = `/appointments/?search=${encodeURIComponent(query)}`;
    } else {
        // Default to appointments search
        window.location.href = `/appointments/?search=${encodeURIComponent(query)}`;
    }
}

function updateAppointmentStatusColors() {
    const statusBadges = document.querySelectorAll('.appointment-status .badge');
    statusBadges.forEach(function(badge) {
        const status = badge.textContent.toLowerCase().trim();
        
        // Remove existing color classes
        badge.classList.remove('bg-primary', 'bg-success', 'bg-warning', 'bg-danger', 'bg-info', 'bg-secondary');
        
        // Add appropriate color based on status
        switch(status) {
            case 'planifié':
                badge.classList.add('bg-primary');
                break;
            case 'confirmé':
                badge.classList.add('bg-info');
                break;
            case 'en cours':
                badge.classList.add('bg-warning');
                break;
            case 'terminé':
                badge.classList.add('bg-success');
                break;
            case 'annulé':
                badge.classList.add('bg-danger');
                break;
            case 'reporté':
                badge.classList.add('bg-secondary');
                break;
            default:
                badge.classList.add('bg-primary');
        }
    });
}

function initializeNotifications() {
    // Placeholder for notification system
    // This would typically connect to a WebSocket or polling system
    
    const notificationIcon = document.querySelector('.notification-icon');
    if (notificationIcon) {
        notificationIcon.addEventListener('click', function() {
            // Mark notifications as read
            const badge = this.querySelector('.badge');
            if (badge) {
                setTimeout(() => {
                    badge.style.display = 'none';
                }, 1000);
            }
        });
    }
}

// Utility functions
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function formatTime(timeString) {
    return timeString.substring(0, 5); // HH:MM format
}

function showToast(message, type = 'info') {
    // Create toast element
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');
    
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    // Add to toast container or create one
    let toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.className = 'toast-container position-fixed bottom-0 end-0 p-3';
        document.body.appendChild(toastContainer);
    }
    
    toastContainer.appendChild(toast);
    
    // Show toast
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Remove from DOM after hiding
    toast.addEventListener('hidden.bs.toast', function() {
        toast.remove();
    });
}

// Export functions for use in other scripts
window.RVApp = {
    showToast,
    formatDate,
    formatTime,
    performSearch
};
