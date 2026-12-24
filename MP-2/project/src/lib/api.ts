
import { Plant, UserPreferences } from '../utils/recommendationEngine';

const API_BASE_URL = '/api';

export const api = {
  // Fetch admin user sessions
  async getAdminUserSessions() {
    const res = await this.fetchAuth(`${API_BASE_URL}/admin/user-sessions`, { cache: 'no-store' });
    if (!res.ok) throw new Error("Failed to fetch user sessions");
    return await res.json();
  },
  // Helper for authenticated requests
  async fetchAuth(url: string, options: RequestInit = {}) {
    const token = localStorage.getItem('auth_token');
    const headers = new Headers(options.headers);

    if (token) {
      headers.set('Authorization', `Bearer ${token}`);
    }

    if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json');
    }

    const response = await fetch(url, { ...options, headers });
    if (response.status === 401) {
      localStorage.removeItem('auth_token');
    }
    return response;
  },

  async login(email: string, password: string) {
    const res = await fetch(`${API_BASE_URL}/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
    let data;
    const contentType = res.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      data = await res.json();
    } else {
      data = {};
    }
    if (!res.ok) {
      throw new Error(data.message || 'Login failed');
    }
    if (data.token) localStorage.setItem('auth_token', data.token);
    return data;
  },

  async register(email: string, username: string, password: string) {
    const res = await fetch(`${API_BASE_URL}/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, username, password }),
    });
    
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.message || 'Registration failed');
    }
    
    return data;
  },

  async checkHealth() {
    try {
      const response = await fetch(`${API_BASE_URL}/health-check`);
      return response.ok;
    } catch {
      return false;
    }
  },

  async analyzePlantHealth(imageFile: File, plantType?: string) {
    const formData = new FormData();
    formData.append('image', imageFile);
    if (plantType) {
      formData.append('plant_type', plantType);
    }

    try {
      const response = await this.fetchAuth(`${API_BASE_URL}/analyze-plant`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Analysis failed');
      }

      return await response.json();
    } catch (error) {
      console.error('Error analyzing plant:', error);
      throw error;
    }
  },

  async getRecommendations(preferences: UserPreferences, plants: Plant[] = []) {
    try {
      const response = await this.fetchAuth(`${API_BASE_URL}/recommend`, {
        method: 'POST',
        body: JSON.stringify({ preferences, plants }),
      });

      if (!response.ok) {
        throw new Error('Failed to get recommendations');
      }

      return await response.json();
    } catch (error) {
      console.error('Error getting recommendations:', error);
      throw error;
    }
  },

  async savePlant(plantId: string | number) {
    const res = await this.fetchAuth(`${API_BASE_URL}/save-plant`, {
      method: 'POST',
      body: JSON.stringify({ plantId })
    });
    if (!res.ok) throw new Error("Failed to save plant");
    return await res.json();
  },

  async unsavePlant(plantId: string | number) {
    const res = await this.fetchAuth(`${API_BASE_URL}/save-plant/${plantId}`, {
      method: 'DELETE',
    });
    if (!res.ok) throw new Error('Failed to unsave plant');
    return await res.json();
  },

  async getSavedPlants() {
    const res = await this.fetchAuth(`${API_BASE_URL}/saved-plants`, { cache: 'no-store' });
    if (!res.ok) throw new Error('Failed to fetch saved plants');
    return await res.json();
  },

  async saveSpaceAnalysis(data: {
    imageUrl: string;
    spaceType: string;
    estimatedSize: string;
    lightingCondition: string;
    analysisNotes: string;
  }) {
    const res = await this.fetchAuth(`${API_BASE_URL}/user/space-analyses`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to save space analysis');
    return await res.json();
  },

  async getSpaceAnalyses() {
    const res = await this.fetchAuth(`${API_BASE_URL}/user/space-analyses`, { cache: 'no-store' });
    if (!res.ok) throw new Error('Failed to load space analyses');
    return await res.json();
  },

  async saveAnalysisRecord(data: Record<string, unknown>) {
    const res = await this.fetchAuth(`${API_BASE_URL}/user/analysis-records`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to save analysis record');
    return await res.json();
  },

  async getAnalysisRecords() {
    const res = await this.fetchAuth(`${API_BASE_URL}/user/analysis-records`, { cache: 'no-store' });
    if (!res.ok) throw new Error('Failed to load analysis records');
    return await res.json();
  },

  async deleteAnalysisRecord(recordType: 'health' | 'growth', recordId: string | number) {
    const res = await this.fetchAuth(`${API_BASE_URL}/user/analysis-records/${recordType}/${recordId}`, {
      method: 'DELETE',
    });
    if (!res.ok) throw new Error('Failed to delete analysis record');
    return await res.json();
  },

  // Admin / CRUD for Plants
  async getPlants() {
    const res = await fetch(`${API_BASE_URL}/plants`, { cache: 'no-store' });
    if (!res.ok) throw new Error("Failed to fetch plants");
    return await res.json();
  },

  async getAdminUsers() {
    const res = await this.fetchAuth(`${API_BASE_URL}/admin/users`, { cache: 'no-store' });
    if (!res.ok) throw new Error("Failed to fetch users");
    return await res.json();
  },

  async addPlant(plant: Partial<Plant>) {
    const res = await this.fetchAuth(`${API_BASE_URL}/plants`, {
      method: "POST",
      body: JSON.stringify(plant)
    });
    if (!res.ok) throw new Error("Failed to add plant");
    return await res.json();
  },

  async updatePlant(id: string | number, plant: Partial<Plant>) {
    const res = await this.fetchAuth(`${API_BASE_URL}/plants/${id}`, {
      method: "PUT",
      body: JSON.stringify(plant)
    });
    if (!res.ok) throw new Error("Failed to update plant");
    return await res.json();
  },

  async deletePlant(id: string | number) {
    const res = await this.fetchAuth(`${API_BASE_URL}/plants/${id}`, {
      method: "DELETE"
    });
    if (!res.ok) throw new Error("Failed to delete plant");
    return await res.json();
  },

  // ---- AI Modules API ----
  async getCareAdvice(data: {
    experience: string;
    timeAvailability: string;
    spaceType: string;
    budget: string;
  }) {
    const res = await this.fetchAuth(`${API_BASE_URL}/ai/care-advice`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to get care advice');
    return await res.json();
  },

  async diagnoseSymptoms(symptoms: string[]) {
    const res = await this.fetchAuth(`${API_BASE_URL}/ai/diagnose-symptoms`, {
      method: 'POST',
      body: JSON.stringify({ symptoms }),
    });
    if (!res.ok) throw new Error('Failed to diagnose symptoms');
    return await res.json();
  },

  async getSimilarPlants(plant: Plant, allPlants: Plant[], k: number = 5) {
    const res = await this.fetchAuth(`${API_BASE_URL}/ai/similar-plants`, {
      method: 'POST',
      body: JSON.stringify({ plant, allPlants, k }),
    });
    if (!res.ok) throw new Error('Failed to fetch similar plants');
    return await res.json();
  },

  async analyzeSpace(data: {
    width: number;
    length: number;
    sunlight: number;
    verticalPotential: number;
    drainageQuality: number;
  }) {
    const res = await this.fetchAuth(`${API_BASE_URL}/ai/analyze-space`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to analyze space');
    return await res.json();
  },

  async validateSpaceImage(formData: FormData) {
    const res = await this.fetchAuth(`${API_BASE_URL}/ai/validate-space-image`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) throw new Error('Space image validation failed');
    return await res.json();
  },

  async predictLettuceGrowth(data: {
    location: string;
    plantType: string;
    sunlightHours: number;
    currentAgeDays: number;
    plantingMonth: number;
    temperature?: number | null;
    humidity?: number | null;
    ph?: number | null;
    tds?: number | null;
    soilType?: string;
    waterType?: string;
    plantedDate?: string;
  }) {
    const res = await this.fetchAuth(`${API_BASE_URL}/ai/lettuce-growth`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (!res.ok) {
      const payload = await res.json().catch(() => ({}));
      throw new Error(payload.error || 'Failed to predict lettuce growth');
    }
    return await res.json();
  },

  async getModelInfo() {
    const res = await fetch(`${API_BASE_URL}/ai/model-info`);
    if (!res.ok) throw new Error('Failed to fetch model info');
    return await res.json();
  },

  async getSymptomsList() {
    const res = await fetch(`${API_BASE_URL}/ai/symptoms-list`);
    if (!res.ok) throw new Error('Failed to fetch symptoms list');
    return await res.json();
  },
  
  async getPreferences() {
    const res = await this.fetchAuth(`${API_BASE_URL}/user/preferences`);
    if (!res.ok) throw new Error('Failed to fetch preferences');
    return await res.json();
  },

  async savePreferences(preferences: UserPreferences) {
    const res = await this.fetchAuth(`${API_BASE_URL}/user/preferences`, {
      method: 'POST',
      body: JSON.stringify(preferences),
    });
    if (!res.ok) throw new Error('Failed to save preferences');
    return await res.json();
  }
};
