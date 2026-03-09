// Logic for Incident Analyzer

document.addEventListener('DOMContentLoaded', () => {
  checkAuthAndRedirect();

  const incidentForm = document.getElementById('incidentForm');

  if (incidentForm) {
    incidentForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        hideError('incidentError');
        showLoader('analyzeLoader');
        document.getElementById('analyzeText').style.display = 'none';
        
        const description = document.getElementById('description').value;
  
        try {
          const result = await api.analyzeIncident(description);
          
          document.getElementById('resType').textContent = result.incident_type;
          
          const stepsList = document.getElementById('resSteps');
          stepsList.innerHTML = '';
          result.immediate_steps.forEach(step => {
            const li = document.createElement('li');
            li.textContent = step;
            stepsList.appendChild(li);
          });
          
          document.getElementById('resGuidance').textContent = result.safety_guidance;
          
          const firNeededText = document.getElementById('resFirNeeded');
          const draftBtn = document.getElementById('btnDraftFir');
          
          if (result.requires_fir) {
            firNeededText.textContent = "Based on this analysis, you SHOULD file an FIR.";
            draftBtn.classList.remove('hidden');
          } else {
            firNeededText.textContent = "Based on this analysis, a formal FIR may not be necessary.";
            draftBtn.classList.add('hidden');
          }
          
          document.getElementById('resultCard').classList.remove('hidden');
          
          // Store description in localStorage so FIR Gen can auto-fill
          localStorage.setItem('draft_incident_description', description);
          localStorage.setItem('draft_incident_type', result.incident_type);
          
        } catch (err) {
          showError('incidentError', err.message);
        } finally {
          hideLoader('analyzeLoader');
          document.getElementById('analyzeText').style.display = 'inline';
        }
    });
  }
});
