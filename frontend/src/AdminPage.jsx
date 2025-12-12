import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import './AdminPage.css';
import * as api from './api';

function AdminPage() {
  // State management
  const [properties, setProperties] = useState([]);
  const [selectedProperty, setSelectedProperty] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ text: '', type: '' });
  
  // Property form state
  const [propertyForm, setPropertyForm] = useState({
    name: '',
    property_code: '',
    is_active: true
  });
  const [isEditingProperty, setIsEditingProperty] = useState(false);
  
  // Knowledge form state
  const [knowledgeForm, setKnowledgeForm] = useState({
    check_in_instructions: '',
    check_in_time: '',
    door_code_info: '',
    check_out_instructions: '',
    check_out_time: '',
    wifi_ssid: '',
    wifi_password: '',
    wifi_troubleshooting: '',
    parking_instructions: '',
    house_rules: '',
    cleaning_schedule: '',
    extra_cleaning_request: '',
    trash_instructions: '',
    emergency_contacts: [],
    property_address: '',
    appliance_instructions: ''
  });
  
  // JSON upload state
  const [jsonInput, setJsonInput] = useState('');

  // Load properties on mount
  useEffect(() => {
    loadProperties();
  }, []);

  // API Calls
  const loadProperties = async () => {
    try {
      setLoading(true);
      const response = await api.listProperties();
      if (response.success) {
        setProperties(response.data);
      }
    } catch (error) {
      showMessage(`❌ Error loading properties: ${error.message}. Make sure the backend server is running on http://localhost:8000`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateProperty = async (e) => {
    e.preventDefault();
    try {
      setLoading(true);
      const response = await api.createProperty(propertyForm);
      if (response.success) {
        showMessage(`✅ Property "${propertyForm.name}" created successfully!`, 'success');
        setPropertyForm({ name: '', property_code: '', is_active: true });
        loadProperties();
      }
    } catch (error) {
      showMessage(`❌ Error creating property: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateProperty = async (e) => {
    e.preventDefault();
    try {
      setLoading(true);
      const response = await api.updateProperty(selectedProperty.id, propertyForm);
      if (response.success) {
        showMessage(`✅ Property "${propertyForm.name}" updated successfully!`, 'success');
        setIsEditingProperty(false);
        setSelectedProperty(null);
        setPropertyForm({ name: '', property_code: '', is_active: true });
        loadProperties();
      }
    } catch (error) {
      showMessage(`❌ Error updating property: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteProperty = async (propertyId) => {
    const propertyToDelete = properties.find(p => p.id === propertyId);
    const propertyName = propertyToDelete ? propertyToDelete.name : 'this property';
    
    if (!window.confirm(`Are you sure you want to delete "${propertyName}"? This will also delete all associated knowledge and cannot be undone.`)) {
      return;
    }
    
    try {
      setLoading(true);
      const response = await api.deleteProperty(propertyId);
      if (response.success) {
        showMessage(`✅ Property "${propertyName}" deleted successfully!`, 'success');
        loadProperties();
        if (selectedProperty?.id === propertyId) {
          setSelectedProperty(null);
        }
      }
    } catch (error) {
      showMessage(`❌ Error deleting property: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleLoadKnowledge = async (property) => {
    setSelectedProperty(property);
    
    // Also load property details into the form for editing
    setIsEditingProperty(true);
    setPropertyForm({
      name: property.name,
      property_code: property.property_code,
      is_active: property.is_active
    });
    
    try {
      setLoading(true);
      const response = await api.getKnowledge(property.id);
      if (response.success && response.data) {
        setKnowledgeForm({
          check_in_instructions: response.data.check_in_instructions || '',
          check_in_time: response.data.check_in_time || '',
          door_code_info: response.data.door_code_info || '',
          check_out_instructions: response.data.check_out_instructions || '',
          check_out_time: response.data.check_out_time || '',
          wifi_ssid: response.data.wifi_ssid || '',
          wifi_password: response.data.wifi_password || '',
          wifi_troubleshooting: response.data.wifi_troubleshooting || '',
          parking_instructions: response.data.parking_instructions || '',
          house_rules: response.data.house_rules || '',
          cleaning_schedule: response.data.cleaning_schedule || '',
          extra_cleaning_request: response.data.extra_cleaning_request || '',
          trash_instructions: response.data.trash_instructions || '',
          emergency_contacts: response.data.emergency_contacts || [],
          property_address: response.data.property_address || '',
          appliance_instructions: response.data.appliance_instructions || ''
        });
        showMessage(`📋 Loaded knowledge base for "${property.name}"`, 'success');
      } else {
        resetKnowledgeForm();
        showMessage(`📝 No existing knowledge found for "${property.name}". You can add new knowledge.`, 'success');
      }
    } catch (error) {
      showMessage(`❌ Error loading knowledge: ${error.message}`, 'error');
      resetKnowledgeForm();
    } finally {
      setLoading(false);
    }
  };

  const handleSaveKnowledge = async (e) => {
    if (e && e.preventDefault) {
      e.preventDefault();
    }
    
    if (!selectedProperty) {
      showMessage('❌ Please select a property first', 'error');
      return;
    }
    
    try {
      setLoading(true);
      const response = await api.updateKnowledgeForm(selectedProperty.id, knowledgeForm);
      if (response.success) {
        showMessage(`✅ Knowledge base saved successfully for "${selectedProperty.name}"`, 'success');
      }
    } catch (error) {
      showMessage(`❌ Error saving knowledge: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    } 
  };

  const handleUploadJson = async (e) => {
    e.preventDefault();
    
    try {
      setLoading(true);
      
      let jsonData;
      try {
        jsonData = JSON.parse(jsonInput);
      } catch (parseError) {
        showMessage(`❌ Invalid JSON syntax. Please check your JSON format.`, 'error');
        setLoading(false);
        return;
      }
      
      // Automatically add property_code
      if (!jsonData.property_code && !jsonData.property_id) {
        jsonData.property_code = selectedProperty.property_code;
      }
      
      const response = await api.uploadJsonKnowledge(jsonData, false);
      
      if (response.success) {
        showMessage(`✅ JSON uploaded successfully! Property: ${response.property_code}. ${response.qdrant_message}`, 'success');
        setJsonInput('');
        await handleLoadKnowledge(selectedProperty); // Reload to show updated data
      }
    } catch (error) {
      showMessage(`❌ Error uploading JSON: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  // Helper functions
  const showMessage = (text, type) => {
    setMessage({ text, type });
    setTimeout(() => setMessage({ text: '', type: '' }), 5000);
  };

  const generateJsonTemplate = () => {
    const template = {
      check_in: {
        time: "3:00 PM",
        instructions: "Enter through the main lobby...",
        door_code_info: "Code: 1234"
      },
      check_out: {
        time: "11:00 AM",
        instructions: "Leave keys on the table..."
      },
      wifi: {
        ssid: "Network-Name",
        password: "password123",
        troubleshooting: "Try restarting the router..."
      },
      parking: "Park in designated spot #5",
      house_rules: "No smoking, quiet hours 10PM-8AM",
      cleaning: {
        schedule: "Daily at 10AM",
        extra_request: "Contact front desk at +1-555-0100"
      },
      trash: "Bins are located in the garage",
      emergency: {
        address: "123 Main St, City, State 12345",
        contacts: [
          {
            name: "Property Manager",
            phone: "+1-555-0100",
            role: "Manager"
          }
        ]
      },
      appliances: "TV remote: press red button. AC: use wall panel"
    };
    
    setJsonInput(JSON.stringify(template, null, 2));
    showMessage('📋 Template generated! Edit the values and click Upload JSON', 'success');
  };

  const resetKnowledgeForm = () => {
    setKnowledgeForm({
      check_in_instructions: '',
      check_in_time: '',
      door_code_info: '',
      check_out_instructions: '',
      check_out_time: '',
      wifi_ssid: '',
      wifi_password: '',
      wifi_troubleshooting: '',
      parking_instructions: '',
      house_rules: '',
      cleaning_schedule: '',
      extra_cleaning_request: '',
      trash_instructions: '',
      emergency_contacts: [],
      property_address: '',
      appliance_instructions: ''
    });
  };

  const startEditProperty = (property) => {
    setIsEditingProperty(true);
    setSelectedProperty(property);
    setPropertyForm({
      name: property.name,
      property_code: property.property_code,
      is_active: property.is_active
    });
  };

  const cancelEdit = () => {
    setIsEditingProperty(false);
    setSelectedProperty(null);
    setPropertyForm({ name: '', property_code: '', is_active: true });
  };

  const addEmergencyContact = () => {
    setKnowledgeForm({
      ...knowledgeForm,
      emergency_contacts: [
        ...knowledgeForm.emergency_contacts,
        { name: '', phone: '', role: '' }
      ]
    });
  };

  const updateEmergencyContact = (index, field, value) => {
    const updated = [...knowledgeForm.emergency_contacts];
    updated[index][field] = value;
    setKnowledgeForm({ ...knowledgeForm, emergency_contacts: updated });
  };

  const removeEmergencyContact = (index) => {
    const updated = knowledgeForm.emergency_contacts.filter((_, i) => i !== index);
    setKnowledgeForm({ ...knowledgeForm, emergency_contacts: updated });
  };

  return (
    <div className="admin-container">
      <header className="admin-header">
        <div className="header-content">
          <div>
            <h1>🏨 SuperHote Admin Panel</h1>
            <p>Manage your Airbnb properties and knowledge base</p>
          </div>
        </div>
      </header>

      <div className="chatbot-button-container">
        <Link to="/chatbot" className="nav-link chatbot-button">
          💬 Guest Chatbot
        </Link>
      </div>

      {message.text && (
        <div className={`message ${message.type}`}>
          {message.text}
        </div>
      )}

      {loading && <div className="loading">Loading...</div>}

      {/* SINGLE PAGE LAYOUT */}
      <div className="single-page-layout">
        {/* LEFT SIDE - Properties Management */}
        <div className="properties-column">
          {/* Property Form */}
          <div className="form-section">
            <h2>{isEditingProperty ? 'Edit Property' : 'Create New Property'}</h2>
            <form onSubmit={isEditingProperty ? handleUpdateProperty : handleCreateProperty}>
              <div className="form-group">
                <label htmlFor="name">Property Name *</label>
                <input
                  type="text"
                  id="name"
                  value={propertyForm.name}
                  onChange={(e) => setPropertyForm({ ...propertyForm, name: e.target.value })}
                  placeholder="e.g., Ocean View Apartment #12"
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="property_code">Property Code *</label>
                <input
                  type="text"
                  id="property_code"
                  value={propertyForm.property_code}
                  onChange={(e) => setPropertyForm({ ...propertyForm, property_code: e.target.value })}
                  placeholder="e.g., OVA-12"
                  required
                />
              </div>

              <div className="form-group checkbox-group">
                <label>
                  <input
                    type="checkbox"
                    checked={propertyForm.is_active}
                    onChange={(e) => setPropertyForm({ ...propertyForm, is_active: e.target.checked })}
                  />
                  <span>Active Property</span>
                </label>
              </div>

              <div className="form-actions">
                <button type="submit" className="btn btn-primary" disabled={loading}>
                  {isEditingProperty ? 'Update Property' : 'Create Property'}
                </button>
                {isEditingProperty && (
                  <>
                    <button 
                      type="button" 
                      className="btn btn-secondary" 
                      onClick={() => {
                        setIsEditingProperty(false);
                        setSelectedProperty(null);
                        setPropertyForm({ name: '', property_code: '', is_active: true });
                        resetKnowledgeForm();
                      }}
                    >
                      Create New Property
                    </button>
                    <button type="button" className="btn btn-secondary" onClick={cancelEdit}>
                      Cancel
                    </button>
                  </>
                )}
              </div>
            </form>
          </div>

          {/* Properties List */}
          <div className="list-section">
            <h2>Properties ({properties.length})</h2>
            <div className="properties-list">
              {properties.length === 0 ? (
                <p className="empty-state">No properties yet. Create your first property!</p>
              ) : (
                properties.map(property => (
                  <div key={property.id} className={`property-card ${selectedProperty?.id === property.id ? 'selected' : ''}`}>
                    <div className="property-info">
                      <h3>{property.name}</h3>
                      <p className="property-code">Code: {property.property_code}</p>
                      <span className={`status-badge ${property.is_active ? 'active' : 'inactive'}`}>
                        {property.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </div>
                    <div className="property-actions">
                      <button 
                        className="btn btn-sm btn-primary"
                        onClick={() => handleLoadKnowledge(property)}
                        title="Edit Knowledge"
                      >
                        ✏️ Edit
                      </button>
                      <button 
                        className="btn btn-sm btn-danger"
                        onClick={() => handleDeleteProperty(property.id)}
                        title="Delete Property"
                      >
                        🗑️
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* RIGHT SIDE - Knowledge Management */}
        <div className="knowledge-column">
          {!selectedProperty ? (
            <div className="empty-knowledge-state">
              <h2>📋 Knowledge Base Editor</h2>
              <p>Select a property from the left to manage its knowledge base</p>
              <div className="empty-icon">⬅️</div>
            </div>
          ) : (
            <div className="knowledge-section">
              <div className="knowledge-header">
                <h2>Knowledge Base: {selectedProperty.name}</h2>
              </div>

              {/* JSON Paste Area */}
              <div className="form-section-card json-upload-section">
                <h3>📤 Quick Upload - Paste JSON</h3>
                <p className="helper-text">
                  Paste JSON data to quickly populate all fields (property_code will be auto-added)
                </p>
                
                <div className="json-paste-area">
                  <div className="json-paste-header">
                    <label className="helper-text">Paste JSON here:</label>
                    <button 
                      type="button"
                      className="btn btn-secondary btn-sm"
                      onClick={generateJsonTemplate}
                    >
                      📋 Generate Template
                    </button>
                  </div>
                  <textarea
                    value={jsonInput}
                    onChange={(e) => setJsonInput(e.target.value)}
                    placeholder={`{
  "check_in": {
    "time": "3:00 PM",
    "instructions": "...",
    "door_code_info": "Code: 1234"
  },
  ...
}`}
                    rows="8"
                    className="json-textarea-small"
                  />
                  <button 
                    type="button"
                    className="btn btn-primary btn-sm"
                    onClick={handleUploadJson}
                    disabled={loading || !jsonInput}
                  >
                    ⬆️ Upload JSON
                  </button>
                </div>
              </div>

              <div className="divider-text">
                <span>OR fill the form manually below</span>
              </div>

              {/* Manual Form */}
              <form onSubmit={handleSaveKnowledge} className="knowledge-form">
                
                {/* Check-in Section */}
                <div className="form-section-card">
                  <h3>🔑 Check-in Information</h3>
                  <div className="form-group">
                    <label htmlFor="check_in_time">Check-in Time</label>
                    <input
                      type="text"
                      id="check_in_time"
                      value={knowledgeForm.check_in_time}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, check_in_time: e.target.value })}
                      placeholder="e.g., 3:00 PM"
                    />
                  </div>
                  <div className="form-group">
                    <label htmlFor="check_in_instructions">Check-in Instructions</label>
                    <textarea
                      id="check_in_instructions"
                      value={knowledgeForm.check_in_instructions}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, check_in_instructions: e.target.value })}
                      placeholder="Step-by-step check-in instructions..."
                      rows="4"
                    />
                  </div>
                  <div className="form-group">
                    <label htmlFor="door_code_info">Door Code / Key Info</label>
                    <textarea
                      id="door_code_info"
                      value={knowledgeForm.door_code_info}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, door_code_info: e.target.value })}
                      placeholder="Door code or key pickup instructions..."
                      rows="3"
                    />
                  </div>
                  <button 
                    type="button" 
                    className="btn btn-primary btn-sm section-save-btn"
                    onClick={handleSaveKnowledge}
                    disabled={loading}
                  >
                    💾 Save
                  </button>
                </div>

                {/* Check-out Section */}
                <div className="form-section-card">
                  <h3>🚪 Check-out Information</h3>
                  <div className="form-group">
                    <label htmlFor="check_out_time">Check-out Time</label>
                    <input
                      type="text"
                      id="check_out_time"
                      value={knowledgeForm.check_out_time}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, check_out_time: e.target.value })}
                      placeholder="e.g., 11:00 AM"
                    />
                  </div>
                  <div className="form-group">
                    <label htmlFor="check_out_instructions">Check-out Instructions</label>
                    <textarea
                      id="check_out_instructions"
                      value={knowledgeForm.check_out_instructions}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, check_out_instructions: e.target.value })}
                      placeholder="Check-out instructions..."
                      rows="4"
                    />
                  </div>
                  <button 
                    type="button" 
                    className="btn btn-primary btn-sm section-save-btn"
                    onClick={handleSaveKnowledge}
                    disabled={loading}
                  >
                    💾 Save
                  </button>
                </div>

                {/* WiFi Section */}
                <div className="form-section-card">
                  <h3>📶 WiFi Information</h3>
                  <div className="form-row">
                    <div className="form-group">
                      <label htmlFor="wifi_ssid">WiFi SSID</label>
                      <input
                        type="text"
                        id="wifi_ssid"
                        value={knowledgeForm.wifi_ssid}
                        onChange={(e) => setKnowledgeForm({ ...knowledgeForm, wifi_ssid: e.target.value })}
                        placeholder="Network name"
                      />
                    </div>
                    <div className="form-group">
                      <label htmlFor="wifi_password">WiFi Password</label>
                      <input
                        type="text"
                        id="wifi_password"
                        value={knowledgeForm.wifi_password}
                        onChange={(e) => setKnowledgeForm({ ...knowledgeForm, wifi_password: e.target.value })}
                        placeholder="Password"
                      />
                    </div>
                  </div>
                  <div className="form-group">
                    <label htmlFor="wifi_troubleshooting">WiFi Troubleshooting</label>
                    <textarea
                      id="wifi_troubleshooting"
                      value={knowledgeForm.wifi_troubleshooting}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, wifi_troubleshooting: e.target.value })}
                      placeholder="WiFi troubleshooting steps..."
                      rows="3"
                    />
                  </div>
                  <button 
                    type="button" 
                    className="btn btn-primary btn-sm section-save-btn"
                    onClick={handleSaveKnowledge}
                    disabled={loading}
                  >
                    💾 Save
                  </button>
                </div>

                {/* Parking Section */}
                <div className="form-section-card">
                  <h3>🚗 Parking Information</h3>
                  <div className="form-group">
                    <label htmlFor="parking_instructions">Parking Instructions</label>
                    <textarea
                      id="parking_instructions"
                      value={knowledgeForm.parking_instructions}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, parking_instructions: e.target.value })}
                      placeholder="Parking location and instructions..."
                      rows="3"
                    />
                  </div>
                  <button 
                    type="button" 
                    className="btn btn-primary btn-sm section-save-btn"
                    onClick={handleSaveKnowledge}
                    disabled={loading}
                  >
                    💾 Save
                  </button>
                </div>

                {/* House Rules Section */}
                <div className="form-section-card">
                  <h3>📜 House Rules</h3>
                  <div className="form-group">
                    <label htmlFor="house_rules">House Rules</label>
                    <textarea
                      id="house_rules"
                      value={knowledgeForm.house_rules}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, house_rules: e.target.value })}
                      placeholder="Quiet hours, pets, smoking policies, etc..."
                      rows="4"
                    />
                  </div>
                  <button 
                    type="button" 
                    className="btn btn-primary btn-sm section-save-btn"
                    onClick={handleSaveKnowledge}
                    disabled={loading}
                  >
                    💾 Save
                  </button>
                </div>

                {/* Cleaning Section */}
                <div className="form-section-card">
                  <h3>🧹 Cleaning Information</h3>
                  <div className="form-group">
                    <label htmlFor="cleaning_schedule">Cleaning Schedule</label>
                    <textarea
                      id="cleaning_schedule"
                      value={knowledgeForm.cleaning_schedule}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, cleaning_schedule: e.target.value })}
                      placeholder="Regular cleaning schedule..."
                      rows="3"
                    />
                  </div>
                  <div className="form-group">
                    <label htmlFor="extra_cleaning_request">Extra Cleaning Request</label>
                    <textarea
                      id="extra_cleaning_request"
                      value={knowledgeForm.extra_cleaning_request}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, extra_cleaning_request: e.target.value })}
                      placeholder="How to request extra cleaning..."
                      rows="3"
                    />
                  </div>
                  <button 
                    type="button" 
                    className="btn btn-primary btn-sm section-save-btn"
                    onClick={handleSaveKnowledge}
                    disabled={loading}
                  >
                    💾 Save
                  </button>
                </div>

                {/* Trash Section */}
                <div className="form-section-card">
                  <h3>🗑️ Trash & Recycling</h3>
                  <div className="form-group">
                    <label htmlFor="trash_instructions">Trash Instructions</label>
                    <textarea
                      id="trash_instructions"
                      value={knowledgeForm.trash_instructions}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, trash_instructions: e.target.value })}
                      placeholder="Trash and recycling instructions..."
                      rows="3"
                    />
                  </div>
                  <button 
                    type="button" 
                    className="btn btn-primary btn-sm section-save-btn"
                    onClick={handleSaveKnowledge}
                    disabled={loading}
                  >
                    💾 Save
                  </button>
                </div>

                {/* Emergency Section */}
                <div className="form-section-card">
                  <h3>🚨 Emergency Information</h3>
                  <div className="form-group">
                    <label htmlFor="property_address">Property Address</label>
                    <textarea
                      id="property_address"
                      value={knowledgeForm.property_address}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, property_address: e.target.value })}
                      placeholder="Full property address for emergencies..."
                      rows="2"
                    />
                  </div>
                  
                  <div className="form-group">
                    <label>Emergency Contacts</label>
                    {knowledgeForm.emergency_contacts.map((contact, index) => (
                      <div key={index} className="emergency-contact-group">
                        <input
                          type="text"
                          value={contact.name}
                          onChange={(e) => updateEmergencyContact(index, 'name', e.target.value)}
                          placeholder="Name"
                        />
                        <input
                          type="text"
                          value={contact.phone}
                          onChange={(e) => updateEmergencyContact(index, 'phone', e.target.value)}
                          placeholder="Phone"
                        />
                        <input
                          type="text"
                          value={contact.role}
                          onChange={(e) => updateEmergencyContact(index, 'role', e.target.value)}
                          placeholder="Role (e.g., Property Manager)"
                        />
                        <button 
                          type="button" 
                          className="btn btn-sm btn-danger"
                          onClick={() => removeEmergencyContact(index)}
                        >
                          ✕
                        </button>
                      </div>
                    ))}
                    <button 
                      type="button" 
                      className="btn btn-secondary btn-sm"
                      onClick={addEmergencyContact}
                    >
                      + Add Contact
                    </button>
                  </div>
                  <button 
                    type="button" 
                    className="btn btn-primary btn-sm section-save-btn"
                    onClick={handleSaveKnowledge}
                    disabled={loading}
                  >
                    💾 Save
                  </button>
                </div>

                {/* Appliances Section */}
                <div className="form-section-card">
                  <h3>🔧 Appliances & Instructions</h3>
                  <div className="form-group">
                    <label htmlFor="appliance_instructions">Appliance Instructions</label>
                    <textarea
                      id="appliance_instructions"
                      value={knowledgeForm.appliance_instructions}
                      onChange={(e) => setKnowledgeForm({ ...knowledgeForm, appliance_instructions: e.target.value })}
                      placeholder="How to use appliances (TV, AC, heating, etc)..."
                      rows="4"
                    />
                  </div>
                  <button 
                    type="button" 
                    className="btn btn-primary btn-sm section-save-btn"
                    onClick={handleSaveKnowledge}
                    disabled={loading}
                  >
                    💾 Save
                  </button>
                </div>
              </form>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default AdminPage;

