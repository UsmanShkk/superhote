// Base URL for API - Update this to match your backend server
const API_BASE_URL = 'http://localhost:8000/api/admin';
const CHATBOT_API_BASE_URL = 'http://localhost:8000/api/chatbot';

// ============= PROPERTY MANAGEMENT APIs =============

/**
 * GET /api/admin/properties/ - List all properties
 */
export const listProperties = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/properties/`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('Error listing properties:', error);
    throw error;
  }
};

/**
 * POST /api/admin/properties/create/ - Create new property
 * @param {Object} propertyData - { name, property_code, is_active }
 */
export const createProperty = async (propertyData) => {
  try {
    const response = await fetch(`${API_BASE_URL}/properties/create/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(propertyData),
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.errors || `HTTP error! status: ${response.status}`);
    }
    
    return data;
  } catch (error) {
    console.error('Error creating property:', error);
    throw error;
  }
};

/**
 * GET /api/admin/properties/{id}/ - Get specific property
 * @param {string} propertyId - UUID of the property
 */
export const getProperty = async (propertyId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/properties/${propertyId}/`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('Error getting property:', error);
    throw error;
  }
};

/**
 * PUT /api/admin/properties/{id}/update/ - Update property
 * @param {string} propertyId - UUID of the property
 * @param {Object} propertyData - { name, property_code, is_active }
 */
export const updateProperty = async (propertyId, propertyData) => {
  try {
    const response = await fetch(`${API_BASE_URL}/properties/${propertyId}/update/`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(propertyData),
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.errors || `HTTP error! status: ${response.status}`);
    }
    
    return data;
  } catch (error) {
    console.error('Error updating property:', error);
    throw error;
  }
};

/**
 * DELETE /api/admin/properties/{id}/delete/ - Delete property
 * @param {string} propertyId - UUID of the property
 */
export const deleteProperty = async (propertyId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/properties/${propertyId}/delete/`, {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    if (!response.ok && response.status !== 204) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    // 204 No Content won't have a response body
    if (response.status === 204) {
      return { success: true, message: 'Property deleted successfully' };
    }
    
    return await response.json();
  } catch (error) {
    console.error('Error deleting property:', error);
    throw error;
  }
};

// ============= PROPERTY KNOWLEDGE APIs =============

/**
 * POST /api/admin/knowledge/{property_id}/update/ - Update property knowledge using form data
 * @param {string} propertyId - UUID of the property
 * @param {Object} knowledgeData - Form data object with all knowledge fields
 */
export const updateKnowledgeForm = async (propertyId, knowledgeData) => {
  try {
    const response = await fetch(`${API_BASE_URL}/knowledge/${propertyId}/update/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(knowledgeData),
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.errors || `HTTP error! status: ${response.status}`);
    }
    
    return data;
  } catch (error) {
    console.error('Error updating knowledge:', error);
    throw error;
  }
};

/**
 * GET /api/admin/knowledge/{property_id}/ - Get property knowledge
 * @param {string} propertyId - UUID of the property
 */
export const getKnowledge = async (propertyId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/knowledge/${propertyId}/`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('Error getting knowledge:', error);
    throw error;
  }
};

/**
 * POST /api/admin/knowledge/upload-json/ - Upload JSON file or JSON payload
 * @param {Object} jsonData - JSON object or FormData with file
 * @param {boolean} isFile - Whether the data is a file upload
 */
export const uploadJsonKnowledge = async (jsonData, isFile = false) => {
  try {
    const headers = {};
    let body;
    
    if (isFile) {
      // When uploading a file, don't set Content-Type (browser will set it with boundary)
      const formData = new FormData();
      formData.append('file', jsonData);
      body = formData;
    } else {
      // When sending JSON directly
      headers['Content-Type'] = 'application/json';
      body = JSON.stringify(jsonData);
    }
    
    const response = await fetch(`${API_BASE_URL}/knowledge/upload-json/`, {
      method: 'POST',
      headers: headers,
      body: body,
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.errors || data.error || `HTTP error! status: ${response.status}`);
    }
    
    return data;
  } catch (error) {
    console.error('Error uploading JSON:', error);
    throw error;
  }
};

/**
 * GET /api/admin/knowledge/export/ - Export all knowledge as JSON
 */
export const exportAllKnowledge = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/knowledge/export/`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('Error exporting knowledge:', error);
    throw error;
  }
};

// ============= HELPER FUNCTIONS =============

/**
 * Download data as JSON file
 * @param {Object} data - Data to download
 * @param {string} filename - Name of the file
 */
export const downloadJSON = (data, filename = 'export.json') => {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
};

// ============= CHATBOT APIs =============

/**
 * GET /api/chatbot/properties/ - Get list of active properties for chatbot
 */
export const getChatbotProperties = async () => {
  try {
    const response = await fetch(`${CHATBOT_API_BASE_URL}/properties/`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('Error getting chatbot properties:', error);
    throw error;
  }
};

/**
 * POST /api/chatbot/query/ - Send a message to the chatbot
 * @param {string} propertyId - UUID of the property
 * @param {string} message - User's message
 */
export const sendChatbotMessage = async (propertyId, message) => {
  try {
    const response = await fetch(`${CHATBOT_API_BASE_URL}/query/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        property_id: propertyId,
        message: message,
      }),
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || `HTTP error! status: ${response.status}`);
    }
    
    return data;
  } catch (error) {
    console.error('Error sending chatbot message:', error);
    throw error;
  }
};

export default {
  // Properties
  listProperties,
  createProperty,
  getProperty,
  updateProperty,
  deleteProperty,
  
  // Knowledge
  updateKnowledgeForm,
  getKnowledge,
  uploadJsonKnowledge,
  exportAllKnowledge,
  
  // Chatbot
  getChatbotProperties,
  sendChatbotMessage,
  
  // Helpers
  downloadJSON,
};

