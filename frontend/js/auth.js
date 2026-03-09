// Auth logic for login and register pages

document.addEventListener('DOMContentLoaded', () => {
  const loginForm = document.getElementById('loginForm');
  const registerForm = document.getElementById('registerForm');

  if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      hideError('loginError');
      showLoader('loginLoader');
      document.getElementById('loginText').style.display = 'none';

      const username = document.getElementById('username').value;
      const password = document.getElementById('password').value;

      try {
        const result = await api.login(username, password);
        api.setToken(result.access_token);
        
        // Fetch user profile to route to correct dashboard
        const user = await api.getCurrentUser();
        if (user.role === 'CITIZEN') {
          window.location.href = '/dashboard.html';
        } else if (user.role === 'POLICE') {
          window.location.href = '/police_dashboard.html';
        } else if (user.role === 'ADMIN') {
          window.location.href = '/admin_panel.html';
        }
      } catch (err) {
        showError('loginError', err.message);
      } finally {
        hideLoader('loginLoader');
        document.getElementById('loginText').style.display = 'inline';
      }
    });
  }

  if (registerForm) {
    registerForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      hideError('registerError');
      showLoader('registerLoader');
      document.getElementById('registerText').style.display = 'none';

      const userData = {
        name: document.getElementById('name').value,
        father_name: document.getElementById('fatherName').value,
        age: parseInt(document.getElementById('age').value),
        gender: document.getElementById('gender').value,
        phone_number: document.getElementById('phone').value,
        email: document.getElementById('email').value || null, // Ensure email is null if empty
        aadhaar_number: document.getElementById('aadhaar').value,
        password: document.getElementById('password').value
      };

      try {
        await api.register(userData);
        alert('Registration successful! Please login.');
        window.location.href = '/login.html';
      } catch (err) {
        showError('registerError', err.message);
      } finally {
        hideLoader('registerLoader');
        document.getElementById('registerText').style.display = 'inline';
      }
    });
  }
});
