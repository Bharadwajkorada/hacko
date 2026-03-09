// FIR Generation and Management Logic

document.addEventListener('DOMContentLoaded', () => {
    checkAuthAndRedirect();
  
    // --- CREATE FIR DRAFT ---
    const generateForm = document.getElementById('firGenerateForm');
    if (generateForm) {
      generateForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        hideError('firError');
        showLoader('generateLoader');
        document.getElementById('generateText').style.display = 'none';
        
        const firData = {
          incident_type: document.getElementById('incidentType').value,
          location: document.getElementById('location').value,
          incident_time: new Date(document.getElementById('incidentTime').value).toISOString(),
          description: document.getElementById('description').value,
          suspect_details: document.getElementById('suspectDetails').value || null,
          witness_details: document.getElementById('witnessDetails').value || null
        };
  
        try {
          // Calls '/fir/start' which creates the draft & generates AI narrative
          const result = await api.startFir(firData);
          
          // Clear incident reporting local storage
          localStorage.removeItem('draft_incident_description');
          localStorage.removeItem('draft_incident_type');
          
          // Store editing ID in sessionStorage to pass to next page securely
          sessionStorage.setItem('active_fir_id', result.id);
          window.location.href = '/fir_edit.html';
  
        } catch (err) {
          showError('firError', err.message);
        } finally {
          hideLoader('generateLoader');
          document.getElementById('generateText').style.display = 'inline';
        }
      });
    }
  
    // --- EDIT & SUBMIT FIR ---
    const editForm = document.getElementById('firEditForm');
    if (editForm) {
      const activeId = sessionStorage.getItem('active_fir_id');
      if (!activeId) {
        window.location.href = '/dashboard.html';
        return;
      }
  
      // Load current DRAFT FIR data
      api.getFir(activeId).then(fir => {
          document.getElementById('displayType').textContent = fir.incident_type;
          document.getElementById('displayTime').textContent = new Date(fir.incident_time).toLocaleString();
          document.getElementById('displayLoc').textContent = fir.location;
          
          document.getElementById('editNarrative').value = fir.generated_narrative || '';
          document.getElementById('editSuspects').value = fir.suspect_details || '';
          document.getElementById('editWitnesses').value = fir.witness_details || '';
      }).catch(err => {
          showError('editError', "Failed to load draft details. Try again.");
      });
  
      document.getElementById('btnSaveDraft').addEventListener('click', async () => {
         hideError('editError');
         hideError('editSuccess');
         showLoader('saveLoader');
         document.getElementById('saveText').style.display = 'none';
         
         const editData = {
             generated_narrative: document.getElementById('editNarrative').value,
             suspect_details: document.getElementById('editSuspects').value,
             witness_details: document.getElementById('editWitnesses').value
         };
         
         try {
             await api.editFir(activeId, editData);
             showSuccess('editSuccess', 'Draft saved successfully.');
         } catch(err) {
             showError('editError', err.message);
         } finally {
             hideLoader('saveLoader');
             document.getElementById('saveText').style.display = 'inline';
         }
      });
  
      document.getElementById('btnSubmitFinal').addEventListener('click', async () => {
         hideError('editError');
         hideError('editSuccess');
         showLoader('submitLoader');
         document.getElementById('submitText').style.display = 'none';
         
         const editData = {
             generated_narrative: document.getElementById('editNarrative').value,
             suspect_details: document.getElementById('editSuspects').value,
             witness_details: document.getElementById('editWitnesses').value
         };
         
         try {
             // Save edits first
             await api.editFir(activeId, editData);
             // Then submit
             await api.submitFir(activeId);
             
             document.getElementById('modalFirId').textContent = activeId;
             document.getElementById('successModal').classList.remove('hidden');
             
         } catch(err) {
             showError('editError', err.message);
         } finally {
             hideLoader('submitLoader');
             document.getElementById('submitText').style.display = 'inline';
         }
      });
  
      document.getElementById('btnCancel').addEventListener('click', () => {
          if (confirm("Discard this draft? You cannot retrieve it easily without the FIR ID.")) {
              sessionStorage.removeItem('active_fir_id');
              window.location.href = '/dashboard.html';
          }
      });
    }
  
    // --- FIR STATUS PAGE (LIST VIEW) ---
    const tableContainer = document.getElementById('tableContainer');
    if (tableContainer) {
        showLoader('statusLoader');
        
        api.getMyFirs().then(firs => {
            hideLoader('statusLoader');
            
            if (firs.length === 0) {
                document.getElementById('noFirsMsg').classList.remove('hidden');
                return;
            }
            
            tableContainer.style.display = 'block';
            const tbody = document.getElementById('firsBody');
            
            firs.forEach(fir => {
                const tr = document.createElement('tr');
                
                // Format Status for badge
                const statusClass = fir.status.toLowerCase().replace('_', '-');
                const badgeClass = `badge badge-${statusClass}`;
                
                tr.innerHTML = `
                    <td style="font-family: monospace; font-size:0.8rem;">${fir.id.split('-')[0]}...</td>
                    <td>${new Date(fir.incident_time).toLocaleDateString()}</td>
                    <td>${fir.incident_type}</td>
                    <td>${fir.location}</td>
                    <td><span class="${badgeClass}">${fir.status.replace(/_/g, ' ')}</span></td>
                    <td>
                        ${fir.status === 'DRAFT' ? 
                          `<button class="btn btn-secondary" style="padding: 0.3rem 0.5rem; font-size: 0.8rem;" onclick="resumeDraft('${fir.id}')">Continue</button>` : 
                          `<button class="btn btn-secondary" style="padding: 0.3rem 0.5rem; font-size: 0.8rem;" onclick="viewFir('${fir.id}')">View Details</button>`
                        }
                    </td>
                `;
                tbody.appendChild(tr);
            });
            
        }).catch(err => {
            hideLoader('statusLoader');
            showError('statusError', 'Failed to load your FIRs.');
        });
    }
});
  
// Global functions for inline HTML event handlers
window.resumeDraft = function(firId) {
    sessionStorage.setItem('active_fir_id', firId);
    window.location.href = '/fir_edit.html';
};
  
window.viewFir = function(firId) {
    // For now we just alert, but typically you'd redirect to a read-only detailed viewer page
    // For the hackathon context, this is enough to show tracking works 
    api.getFir(firId).then(fir => {
        alert(
`--- FIR DETAILS ---
ID: ${fir.id}
Status: ${fir.status}
Officer Assigned: ${fir.assigned_officer_id ? "Yes (ID: "+fir.assigned_officer_id+")" : "Pending Assignment"}

Location: ${fir.location}
Date: ${new Date(fir.incident_time).toLocaleString()}

Narrative:
${fir.generated_narrative}
`
        );
    }).catch(e => alert("Could not fetch FIR details."));
};
