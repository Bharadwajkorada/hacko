// Admin logic for creating police officers

document.addEventListener('DOMContentLoaded', async () => {
    checkAuthAndRedirect();
    
    try {
        const user = await api.getCurrentUser();
        if(user.role !== 'ADMIN') {
            window.location.href = '/login.html';
            return;
        }
        document.getElementById('adminName').textContent = `Admin: ${user.name}`;
    } catch (err) { }

    const adminForm = document.getElementById('adminForm');
    if (adminForm) {
        adminForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            hideError('adminError');
            hideError('adminSuccess');
            showLoader('adminLoader');
            document.getElementById('adminText').style.display = 'none';

            const policeData = {
                name: document.getElementById('aName').value,
                phone_number: document.getElementById('aPhone').value,
                email: document.getElementById('aEmail').value,
                password: document.getElementById('aPass').value,
                station_assigned: document.getElementById('aStation').value,
                badge_number: document.getElementById('aBadge').value
            };

            try {
                await api.createPolice(policeData);
                showSuccess('adminSuccess', `Officer ${policeData.name} (${policeData.badge_number}) created successfully!`);
                adminForm.reset();
            } catch (err) {
                showError('adminError', err.message);
            } finally {
                hideLoader('adminLoader');
                document.getElementById('adminText').style.display = 'inline';
            }
        });
    }
});
