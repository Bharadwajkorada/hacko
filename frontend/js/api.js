const API_BASE_URL = 'http://localhost:8000';

class ApiService {
  constructor() {
    this.token = localStorage.getItem('access_token');
  }

  setToken(token) {
    this.token = token;
    localStorage.setItem('access_token', token);
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem('access_token');
  }

  getHeaders(requireAuth = true) {
    const headers = {
      'Content-Type': 'application/json',
    };
    if (requireAuth && this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }
    return headers;
  }

  async request(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const requireAuth = options.requireAuth !== false;
    
    try {
      const response = await fetch(url, {
        ...options,
        headers: {
          ...this.getHeaders(requireAuth),
          ...options.headers
        }
      });

      const data = await response.json().catch(() => null);

      if (!response.ok) {
        if (response.status === 401 && requireAuth) {
          this.clearToken();
          window.location.href = '/login.html';
        }
        throw new Error(data?.detail || data?.message || 'An error occurred');
      }

      return data;
    } catch (error) {
      console.error(`API Error (${endpoint}):`, error);
      throw error;
    }
  }

  // Auth
  login(username, password) {
    return this.request('/auth/login', {
      method: 'POST',
      requireAuth: false,
      body: JSON.stringify({ username, password })
    });
  }

  register(userData) {
    return this.request('/auth/register', {
      method: 'POST',
      requireAuth: false,
      body: JSON.stringify(userData)
    });
  }

  getCurrentUser() {
    return this.request('/auth/me');
  }

  // Incident
  analyzeIncident(description) {
    return this.request('/incident/analyze', {
      method: 'POST',
      body: JSON.stringify({ description })
    });
  }

  // FIR
  startFir(firData) {
    return this.request('/fir/start', {
      method: 'POST',
      body: JSON.stringify(firData)
    });
  }

  editFir(firId, editData) {
    return this.request(`/fir/${firId}/edit`, {
      method: 'PUT',
      body: JSON.stringify(editData)
    });
  }

  submitFir(firId) {
    return this.request(`/fir/${firId}/submit`, {
      method: 'POST'
    });
  }

  getFir(firId) {
    return this.request(`/fir/${firId}`);
  }

  getMyFirs() {
    return this.request('/fir/my-firs');
  }

  // Police
  getPoliceFirs() {
    return this.request('/police/firs');
  }

  updateFirStatus(firId, status) {
    return this.request(`/police/firs/${firId}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status })
    });
  }

  // Admin
  createPolice(policeData) {
    return this.request('/admin/create-police', {
      method: 'POST',
      body: JSON.stringify(policeData)
    });
  }
}

const api = new ApiService();

// Common UI functions
function showError(elementId, message) {
  const el = document.getElementById(elementId);
  if (el) {
    el.textContent = message;
    el.style.display = 'block';
  }
}

function hideError(elementId) {
  const el = document.getElementById(elementId);
  if (el) {
    el.style.display = 'none';
  }
}

function showSuccess(elementId, message) {
  const el = document.getElementById(elementId);
  if (el) {
    el.textContent = message;
    el.style.display = 'block';
  }
}

function showLoader(elementId) {
  const el = document.getElementById(elementId);
  if (el) el.style.display = 'inline-block';
}

function hideLoader(elementId) {
  const el = document.getElementById(elementId);
  if (el) el.style.display = 'none';
}

function checkAuthAndRedirect() {
  if (!api.token) {
    window.location.href = '/login.html';
  }
}

function logout() {
  api.clearToken();
  window.location.href = '/login.html';
}

// Ensure fonts are loaded
const link = document.createElement('link');
link.href = 'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap';
link.rel = 'stylesheet';
document.head.appendChild(link);
